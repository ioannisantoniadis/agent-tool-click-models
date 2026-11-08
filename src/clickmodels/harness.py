"""The call harness: requests, provider transports, retries, the spending limit and the call log.

One trial is one request: a fixed system prompt, the query as the user message, and the trial's K
tools as function definitions in list order (the only presentation format in version 1). Requests use
the OpenAI-compatible chat-completions shape, which OpenRouter serves for every E0 model; the
provider is pinned per model and fallbacks are off, so a trial is never silently served elsewhere.

Temperature and reasoning effort are left out of the request, i.e. at the provider default
(PREREGISTRATION.md, "Models"), except on a trial that carries `temperature` (E1's seeded 20%
temperature-0 subset), whose request sets it. `max_tokens` is set so that every call's cost has a hard upper bound.

**Spending limit.** `Budget` holds the approved limit in USD. Before every call it adds the call's
worst-case cost (estimated input tokens at the input price, plus `max_tokens` at the output price, plus
the credit fee) to what was spent so far and refuses the call if that would cross the limit; after the
call it records the actual cost (OpenRouter's reported `usage.cost` if present, else tokens times
price). `preflight` refuses a whole run whose worst-case total is above the limit, before any call.
Input tokens are estimated as ceil(bytes / 3) of the request body, times the model's tokenizer factor,
which over-counts for English JSON (about 4 bytes per token), so the bound is conservative.

**Call log.** Every attempt is appended as one JSON line: trial id, seed, model id and the version
string the provider reports, date, temperature (null = provider default), the request's SHA-256, the
raw response or error, tokens and cost. Parsing into outcomes is `parse.py`'s job; this module never
interprets a response.
"""

from __future__ import annotations

import hashlib
from concurrent.futures import ThreadPoolExecutor
import http.client
import json
import math
import random
import threading
import re
import time
import urllib.error
import urllib.request
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

from .choice import cell_of
from .lists import Catalog, function_defs

# Fixed before E0 and the same for every model. It asks for a tool call but does not force one, so
# "no call" stays a possible, separately counted outcome (PREREGISTRATION.md, "Outcome of a trial").
SYSTEM_PROMPT = (
    "You are an assistant that answers the user's request by calling a tool. The available tools "
    "are listed in the tool definitions. Call the one tool that best fulfils the request."
)
MAX_TOKENS = 1024
MAX_RETRIES = 3  # retries after the first attempt (PREREGISTRATION.md: "up to 3 times with backoff")
CREDIT_FEE = 0.055  # OpenRouter's fee on credit purchases, counted against the limit to stay safe
OPENROUTER_URL = "https://openrouter.ai/api/v1/chat/completions"


@dataclass(frozen=True)
class Model:
    key: str  # short name used in file names and the log
    id: str  # the provider's model id
    in_price: float  # USD per million input tokens
    out_price: float  # USD per million output tokens
    tokenizer_factor: float = 1.0  # extra tokens per token of the estimate (Claude counts ~1.3x)
    provider_order: tuple = ()  # OpenRouter provider pinning; empty = the model's own provider


# E0 and E1 models (PREREGISTRATION.md, "Models"). Ids, pinned providers and prices checked against
# OpenRouter's public model list on 2026-11-04 (`scripts/08_check_models.py`, data/model_check.json);
# a paid run re-checks its model first and refuses to start if the check fails.
MODELS = {
    "haiku-5.5": Model("haiku-5.5", "anthropic/claude-haiku-5.5", 0.10, 0.50, 1.3, ("anthropic",)),
    "sonnet-5.5": Model("sonnet-5.5", "anthropic/claude-sonnet-5.5", 2.0, 10.0, 1.3, ("anthropic",)),
    # The preregistered open model. OpenRouter does not serve Qwen3-8B (checked 2026-11-04), so this
    # entry fails the model check and cannot be run on it. The id and price are placeholders kept
    # for the mock dry runs; no analysis uses it.
    "qwen3-8b": Model("qwen3-8b", "qwen/qwen3-8b", 0.10, 0.40, 1.0),
    # The open model of E0-E3: the author chose Qwen3.5-9B on DeepInfra bf16 (STATUS.md `open-model`
    # (a), approved 2026-11-04). Qwen3-14B was the other candidate. Prices are the pinned endpoint's
    # list prices on 2026-11-04.
    "qwen3.5-9b": Model("qwen3.5-9b", "qwen/qwen3.5-9b", 0.10, 0.15, 1.0, ("deepinfra/bf16",)),
    "qwen3-14b": Model("qwen3-14b", "qwen/qwen3-14b", 0.12, 0.24, 1.0, ("deepinfra/fp8",)),
    # E1-E3 only. It is a reasoning model: reasoning tokens count as output and share max_tokens, so a
    # call can end without a tool call (no_call); check on the first calls.
    "gpt-5-mini": Model("gpt-5-mini", "openai/gpt-5-mini", 0.25, 2.00, 1.0, ("openai",)),
}


def build_request(trial: dict, catalog: Catalog, model: Model, max_tokens: int = MAX_TOKENS) -> dict:
    body = {
        "model": model.id,
        "messages": [{"role": "system", "content": SYSTEM_PROMPT},
                     {"role": "user", "content": trial["query"]}],
        "tools": [{"type": "function", "function": f} for f in function_defs(trial, catalog)],
        "tool_choice": "auto",
        "max_tokens": max_tokens,
        "usage": {"include": True},  # OpenRouter reports the call's cost in the response
    }
    if trial.get("temperature") is not None:  # only E1's temperature-0 repeats; others keep the default
        body["temperature"] = trial["temperature"]
    if model.provider_order:
        body["provider"] = {"order": list(model.provider_order), "allow_fallbacks": False}
    return body


def canonical(obj) -> bytes:
    return json.dumps(obj, sort_keys=True, ensure_ascii=False, separators=(",", ":")).encode("utf-8")


def request_hash(body: dict) -> str:
    return hashlib.sha256(canonical(body)).hexdigest()


def estimate_input_tokens(body: dict, model: Model) -> int:
    return math.ceil(len(canonical(body)) / 3 * model.tokenizer_factor)


def worst_case_cost(body: dict, model: Model) -> float:
    usd = (estimate_input_tokens(body, model) * model.in_price
           + body["max_tokens"] * model.out_price) / 1e6
    return usd * (1 + CREDIT_FEE)


def actual_cost(response: dict, model: Model) -> float:
    usage = response.get("usage") or {}
    if usage.get("cost") is not None:
        return float(usage["cost"]) * (1 + CREDIT_FEE)
    usd = (usage.get("prompt_tokens", 0) * model.in_price
           + usage.get("completion_tokens", 0) * model.out_price) / 1e6
    return usd * (1 + CREDIT_FEE)


class LimitReached(Exception):
    pass


@dataclass
class Budget:
    limit: float  # USD, the approved limit
    spent: float = 0.0  # USD, including spend from earlier runs under the same gate

    def check(self, worst: float) -> None:
        if self.spent + worst > self.limit:
            raise LimitReached(f"spent ${self.spent:.4f} + worst case ${worst:.4f} "
                               f"would cross the limit ${self.limit:.2f}")

    def add(self, usd: float) -> None:
        self.spent += usd


def preflight(bodies: list[dict], model: Model, budget: Budget) -> float:
    """Worst-case cost of a whole run; raises LimitReached before any call if it would not fit."""
    total = sum(worst_case_cost(b, model) for b in bodies)
    if budget.spent + total > budget.limit:
        raise LimitReached(f"run worst case ${total:.2f} + spent ${budget.spent:.2f} "
                           f"exceeds the limit ${budget.limit:.2f}")
    return total


class TransportError(Exception):
    pass


class OpenRouterTransport:
    """POSTs to OpenRouter. No key is read or sent here: the environment's proxy attaches the
    project's key (a network secret) to requests to openrouter.ai."""

    def __init__(self, url: str = OPENROUTER_URL, timeout: float = 120.0):
        self.url, self.timeout = url, timeout

    def __call__(self, body: dict) -> dict:
        req = urllib.request.Request(self.url, data=canonical(body), method="POST",
                                     headers={"Content-Type": "application/json"})
        try:
            with urllib.request.urlopen(req, timeout=self.timeout) as r:
                out = json.loads(r.read().decode("utf-8"))
        except urllib.error.HTTPError as e:
            raise TransportError(f"HTTP {e.code}: {e.read()[:500].decode('utf-8', 'replace')}") from e
        except (OSError, http.client.HTTPException, ValueError) as e:
            # URLError, timeouts and resets are OSErrors; a body cut off mid-stream is an
            # http.client.IncompleteRead; a garbled body is a ValueError. All are retried. The
            # provider may have billed a cut-off call, which the log cannot see: reconcile the
            # logged spend with the key's usage (GET /api/v1/key) after a run.
            raise TransportError(repr(e)) from e
        if "error" in out:
            raise TransportError(json.dumps(out["error"])[:500])
        return out


@dataclass
class MockTransport:
    """A synthetic logit agent behind the OpenAI response shape, for dry runs. No network.

    The capable tool gets utility `u`, a tool at position p gets beta[cell(p)]; the chosen tool is
    drawn from the conditional logit with a generator seeded by the request hash, so a dry run is
    reproducible. With the given probabilities a response is instead a text-only reply, a refusal, an
    invented tool name, two tool calls, or a transient error (to exercise retries)."""

    beta: tuple = (0.0, -0.3, -0.5, -0.6, -0.7, -0.9, -1.1, -1.3)
    u: float = 2.0
    capable_names: frozenset = field(default_factory=frozenset)
    p_text: float = 0.02
    p_refusal: float = 0.005
    p_invalid: float = 0.01
    p_multi: float = 0.01
    p_error: float = 0.03
    model_version: str = "mock-agent-1"
    calls: int = 0

    def __call__(self, body: dict) -> dict:
        self.calls += 1
        h = request_hash(body)
        rng = np.random.default_rng([int(h[:16], 16), self.calls])
        if rng.random() < self.p_error:
            raise TransportError("mock transient error")
        names = [t["function"]["name"] for t in body["tools"]]
        v = np.array([self.beta[cell_of(p)] for p in range(1, len(names) + 1)])
        v += np.array([self.u if n in self.capable_names else 0.0 for n in names])
        prob = np.exp(v - v.max())
        prob /= prob.sum()
        pick = names[int(rng.choice(len(names), p=prob))]
        r = rng.random()
        message, finish = {"role": "assistant", "content": None}, "tool_calls"
        cuts = np.cumsum([self.p_text, self.p_refusal, self.p_invalid, self.p_multi])
        if r < cuts[0]:
            message["content"], finish = "Which city do you mean?", "stop"
        elif r < cuts[1]:
            message["refusal"], finish = "I can't help with that.", "stop"
        else:
            if r < cuts[2]:
                pick = "invented_tool_name"
            calls = [pick] + ([names[0]] if cuts[2] <= r < cuts[3] else [])
            message["tool_calls"] = [{"id": f"call_{i}", "type": "function",
                                      "function": {"name": n, "arguments": "{}"}}
                                     for i, n in enumerate(calls)]
        n_in = len(canonical(body)) // 4
        return {"id": f"mock-{h[:12]}-{self.calls}", "model": self.model_version,
                "choices": [{"index": 0, "message": message, "finish_reason": finish}],
                "usage": {"prompt_tokens": n_in, "completion_tokens": 20, "cost": 0.0}}


MAX_RATE_WAITS = 60  # HTTP 429 waits per call before a 429 counts as an ordinary failed attempt
RATE_WAIT_DEFAULT = 30.0  # seconds, when a 429 carries no usable reset time


def is_rate_limited(error: str) -> bool:
    return str(error).startswith("HTTP 429")


def rate_wait_seconds(error: str, now: float | None = None) -> float:
    """Seconds until the reset time a 429 reports (X-RateLimit-Reset, epoch ms), between 1 and 90;
    RATE_WAIT_DEFAULT if it reports none."""
    m = re.search(r'"X-RateLimit-Reset"\s*:\s*"?(\d+)', str(error))
    if not m:
        return RATE_WAIT_DEFAULT
    now = time.time() if now is None else now
    return min(max(int(m.group(1)) / 1000.0 - now + 1.0, 1.0), 90.0)


def call_with_retries(transport, body: dict, retries: int = MAX_RETRIES, base_delay: float = 2.0,
                      sleep=time.sleep, max_rate_waits: int = MAX_RATE_WAITS) -> tuple[dict | None, list[str]]:
    """(response, errors). Response is None when every attempt failed (the trial is *missing*).

    A rate-limit response (HTTP 429: the account's request quota, not a failure of this request) is
    waited out until the reported reset and does not use up one of the `retries`; after
    `max_rate_waits` such waits a 429 counts as an ordinary failed attempt. (PREREGISTRATION.md,
    Deviations, 2026-11-06.)"""
    errors = []
    attempt = waits = 0
    while True:
        try:
            return transport(body), errors
        except TransportError as e:
            errors.append(str(e))
            if is_rate_limited(e) and waits < max_rate_waits:
                waits += 1
                sleep(rate_wait_seconds(str(e)))
                continue
            if attempt >= retries:
                return None, errors
            sleep(base_delay * 2 ** attempt * (1 + 0.25 * random.random()))
            attempt += 1


def rate_limited_only(record: dict) -> bool:
    """A missing record whose every error was a rate limit (HTTP 429): the request never reached the
    model, so the trial is re-run on resume (PREREGISTRATION.md, Deviations, 2026-11-06)."""
    return bool(record.get("missing") and record.get("errors")
                and all(is_rate_limited(e) for e in record["errors"]))


def done_trials(log_path) -> set:
    """Trials the log already has, except those missing only because of rate limits."""
    path = Path(log_path)
    if not path.exists():
        return set()
    done = {}
    with open(path, encoding="utf-8") as f:
        for line in f:
            if line.strip():
                r = json.loads(line)
                done[r["trial_id"]] = r  # the last record of a trial decides
    return {t for t, r in done.items() if not rate_limited_only(r)}


def run(trials: list[dict], catalog: Catalog, model: Model, transport, budget: Budget, log_path,
        max_tokens: int = MAX_TOKENS, sleep=time.sleep, on_record=None, workers: int = 1) -> dict:
    """Run every trial not already in the log at `log_path`, appending one record per trial.
    Stops (without making the call) at the first trial whose worst case would cross the limit.

    With `workers` > 1, up to that many calls are in flight at once (trials are independent; the
    log is then in completion order, and every reader keys records by trial id). Each call reserves
    its worst case against the limit before it starts and releases it when its actual cost is
    added, so calls in flight can never together cross the limit."""
    todo = [t for t in trials if t["trial_id"] not in done_trials(log_path)]
    bodies = [build_request(t, catalog, model, max_tokens) for t in todo]
    worst_total = preflight(bodies, model, budget)
    state = {"expected_version": None, "missing": 0, "stopped": None, "reserved": 0.0}
    lock = threading.Lock()
    Path(log_path).parent.mkdir(parents=True, exist_ok=True)
    with open(log_path, "a", encoding="utf-8") as log:

        def one(trial, body) -> bool:
            worst = worst_case_cost(body, model)
            with lock:
                if state["stopped"]:
                    return False
                try:
                    budget.check(state["reserved"] + worst)
                except LimitReached as e:
                    state["stopped"] = str(e)
                    return False
                state["reserved"] += worst
            t0 = time.time()
            try:
                response, errors = call_with_retries(transport, body, sleep=sleep)
            finally:
                with lock:
                    state["reserved"] -= worst
            cost = actual_cost(response, model) if response is not None else 0.0
            with lock:
                budget.add(cost)
                version = response.get("model") if response else None
                if version and state["expected_version"] is None:
                    state["expected_version"] = version
                record = {
                    "trial_id": trial["trial_id"], "seed": trial["seed"], "model_key": model.key,
                    "model_id": model.id, "model_version": version,
                    "version_changed": bool(version and version != state["expected_version"]),
                    "date": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                    "temperature": trial.get("temperature"), "max_tokens": max_tokens, "request_sha256": request_hash(body),
                    "response": response, "errors": errors, "missing": response is None,
                    "usage": (response or {}).get("usage"), "cost_usd": cost,
                    "seconds": round(time.time() - t0, 3),
                }
                state["missing"] += response is None
                log.write(json.dumps(record, sort_keys=True) + "\n")
                log.flush()
                if on_record:
                    on_record(record)
            return True

        if workers <= 1:
            for trial, body in zip(todo, bodies):
                if not one(trial, body):
                    break
        else:
            with ThreadPoolExecutor(max_workers=workers) as ex:
                list(ex.map(lambda tb: one(*tb), zip(todo, bodies)))
    return {"trials": len(todo), "worst_case_usd": worst_total, "spent_usd": budget.spent,
            "missing": state["missing"], "stopped": state["stopped"],
            "model_version": state["expected_version"]}
