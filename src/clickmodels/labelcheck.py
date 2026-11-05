"""The second-model capability check (PREREGISTRATION.md, "Analysis plan": exclusions made before any
call). Built 2026-11-05; how it is run and its exclusion rule wait for the author (STATUS.md,
`label-check`), and nothing here has been run against a real model.

For each query of the E0 and E1 families, one call shows a judge model the query and every tool its
trials can show from its own family: the 5 capable tools and the family's 30 near-misses, with the
normalised descriptions the agents see, in an order shuffled by a seed fixed per query, numbered
1..n. Far distractors (other families) are not judged. The judge answers, per number, whether
calling that tool (with suitable arguments) would answer the query, as one JSON object
{"1": "yes"|"no", ...}. No tool definitions are sent, so the judge is not itself choosing a tool.

**Exclusion rule (proposed, the author decides before it runs).** A query *fails* the check if the
judge says "yes" to fewer than `MIN_CAPABLE` of its 5 capable tools, or if its reply cannot be parsed
after the harness's retries (then its label is unchecked, and it is excluded rather than kept). A
failed query's trials are excluded from every analysis; the rule is fixed before E0's first call.
Near-misses the judge says "yes" to are counted per near-miss and family and reported; they are not
removed automatically, since the author hand-checked every near-miss.
"""

from __future__ import annotations

import json
import re
from dataclasses import dataclass, field

import numpy as np

from .harness import Model, request_hash
from .lists import Catalog, Query, trial_seed

MIN_CAPABLE = 3  # of 5: a majority of the query's capable tools must be judged able
MAX_TOKENS = 4096  # the judge may be a reasoning model; reasoning tokens share this cap

PROMPT = (
    "You check labels for a tool-selection benchmark. Below is a user request and a numbered list of "
    "tools (API endpoints), each with its name and description. For each tool, decide whether calling "
    "it, with suitable arguments, would answer the request. Judge from the name and description only. "
    'Reply with one JSON object and nothing else, mapping every tool number (as a string) to "yes" or '
    '"no", for example {"1": "yes", "2": "no"}.'
)


def items(query: Query, catalog: Catalog) -> list[str]:
    """The tool ids judged for `query`, in its fixed shuffled order."""
    ids = list(query.capable) + list(query.near_misses)
    rng = np.random.default_rng(trial_seed(f"labelcheck/{query.id}"))
    return [ids[i] for i in rng.permutation(len(ids))]


def build_request(query: Query, catalog: Catalog, model: Model, max_tokens: int = MAX_TOKENS) -> dict:
    lines = [f"Request: {query.text}", "", "Tools:"]
    for n, tid in enumerate(items(query, catalog), 1):
        t = catalog.tools[tid]
        lines.append(f"{n}. {t.name}: {t.description}")
    body = {
        "model": model.id,
        "messages": [{"role": "system", "content": PROMPT},
                     {"role": "user", "content": "\n".join(lines)}],
        "max_tokens": max_tokens,
        "usage": {"include": True},
    }
    if model.provider_order:
        body["provider"] = {"order": list(model.provider_order), "allow_fallbacks": False}
    return body


def parse(response: dict | None, n: int) -> dict[int, bool] | None:
    """{tool number: judged able} for numbers 1..n, or None if the reply is not exactly that."""
    if not response:
        return None
    try:
        text = response["choices"][0]["message"].get("content") or ""
    except (KeyError, IndexError, TypeError):
        return None
    m = re.search(r"\{.*\}", text, re.S)
    if not m:
        return None
    try:
        obj = json.loads(m.group(0))
    except json.JSONDecodeError:
        return None
    if not isinstance(obj, dict) or set(obj) != {str(i) for i in range(1, n + 1)}:
        return None
    out = {}
    for k, v in obj.items():
        v = str(v).strip().lower()
        if v not in ("yes", "no"):
            return None
        out[int(k)] = v == "yes"
    return out


def judge_query(query: Query, catalog: Catalog, response: dict | None,
                min_capable: int = MIN_CAPABLE) -> dict:
    """The check's result for one query (ids and verdicts only, no source text)."""
    order = items(query, catalog)
    verdicts = parse(response, len(order))
    if verdicts is None:
        return {"query_id": query.id, "family": query.family, "parsed": False, "fails": True,
                "capable_yes": None, "near_miss_yes": None}
    able = {tid: verdicts[n] for n, tid in enumerate(order, 1)}
    cap_yes = sum(able[t] for t in query.capable)
    return {"query_id": query.id, "family": query.family, "parsed": True,
            "fails": cap_yes < min_capable, "capable_yes": cap_yes,
            "capable_no_ids": sorted(t for t in query.capable if not able[t]),
            "near_miss_yes": sorted(t for t in query.near_misses if able[t])}


def summarise(results: list[dict]) -> dict:
    """Counts per family, the excluded queries, and how often each near-miss was judged able."""
    fams: dict = {}
    nm_yes: dict = {}
    for r in results:
        f = fams.setdefault(r["family"], {"queries": 0, "unparsed": 0, "fail": 0,
                                          "capable_yes_hist": {str(i): 0 for i in range(6)}})
        f["queries"] += 1
        f["unparsed"] += not r["parsed"]
        f["fail"] += r["fails"]
        if r["parsed"]:
            f["capable_yes_hist"][str(r["capable_yes"])] += 1
            for t in r["near_miss_yes"]:
                nm_yes.setdefault(r["family"], {}).setdefault(t, 0)
                nm_yes[r["family"]][t] += 1
    return {"families": fams,
            "excluded_queries": sorted(r["query_id"] for r in results if r["fails"]),
            "near_miss_judged_able": {f: dict(sorted(d.items(), key=lambda kv: (-kv[1], kv[0])))
                                      for f, d in sorted(nm_yes.items())}}


@dataclass
class MockJudge:
    """A synthetic judge for dry runs, no network: "yes" for the request's capable tool names
    (`capable_by_query`: query text -> names), "no" otherwise, each answer flipped with probability
    `p_flip`; with `p_garbled` the reply is not JSON. Seeded by the request hash."""

    capable_by_query: dict = field(default_factory=dict)
    p_flip: float = 0.05
    p_garbled: float = 0.02
    model_version: str = "mock-judge-1"

    def __call__(self, body: dict) -> dict:
        h = request_hash(body)
        rng = np.random.default_rng(int(h[:16], 16))
        user = body["messages"][1]["content"]
        rows = re.findall(r"^(\d+)\. ([^:]+):", user, re.M)
        capable = self.capable_by_query.get(user.split("\n", 1)[0].removeprefix("Request: "), set())
        if rng.random() < self.p_garbled:
            content = "I think most of these could work."
        else:
            ans = {}
            for num, name in rows:
                yes = name in capable
                if rng.random() < self.p_flip:
                    yes = not yes
                ans[num] = "yes" if yes else "no"
            content = json.dumps(ans)
        return {"id": f"mock-{h[:12]}", "model": self.model_version,
                "choices": [{"index": 0, "message": {"role": "assistant", "content": content},
                             "finish_reason": "stop"}],
                "usage": {"prompt_tokens": len(user) // 4, "completion_tokens": 8 * len(rows),
                          "cost": 0.0}}
