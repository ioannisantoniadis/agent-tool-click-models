import importlib.util
import json
from pathlib import Path

import pytest

from clickmodels import harness
from clickmodels.lists import pilot_trials

from test_lists import make_catalog

MODEL = harness.Model("test", "vendor/test-model", in_price=1.0, out_price=10.0,
                      tokenizer_factor=1.3, provider_order=("vendor",))
NO_SLEEP = lambda s: None  # noqa: E731


@pytest.fixture
def setup():
    cat = make_catalog()
    return cat, pilot_trials(cat, ["q0", "q1"])


class Scripted:
    """A transport that returns a fixed reply, failing the first `fail` calls per request."""

    def __init__(self, fail=0, version="v1", versions=None):
        self.fail, self.version, self.versions, self.seen, self.n = fail, version, versions, {}, 0

    def __call__(self, body):
        h = harness.request_hash(body)
        self.seen[h] = self.seen.get(h, 0) + 1
        if self.seen[h] <= self.fail:
            raise harness.TransportError("boom")
        version = self.versions[self.n] if self.versions else self.version
        self.n += 1
        name = body["tools"][0]["function"]["name"]
        return {"model": version, "usage": {"prompt_tokens": 100, "completion_tokens": 10},
                "choices": [{"message": {"tool_calls": [{"function": {"name": name}}]},
                             "finish_reason": "tool_calls"}]}


def test_request_lists_tools_in_trial_order_with_defaults(setup):
    cat, trials = setup
    t = trials[7]
    body = harness.build_request(t, cat, MODEL)
    assert [f["function"]["name"] for f in body["tools"]] == [cat.tools[i].name for i in t["tools"]]
    assert body["messages"] == [{"role": "system", "content": harness.SYSTEM_PROMPT},
                                {"role": "user", "content": t["query"]}]
    assert "temperature" not in body and "reasoning" not in body  # provider defaults
    assert body["tool_choice"] == "auto" and body["max_tokens"] == harness.MAX_TOKENS
    assert body["provider"] == {"order": ["vendor"], "allow_fallbacks": False}
    assert harness.request_hash(body) == harness.request_hash(json.loads(json.dumps(body)))


def test_worst_case_bounds_the_reported_cost(setup):
    cat, trials = setup
    body = harness.build_request(trials[0], cat, MODEL)
    worst = harness.worst_case_cost(body, MODEL)
    n_in = harness.estimate_input_tokens(body, MODEL)
    assert worst == pytest.approx((n_in * 1.0 + harness.MAX_TOKENS * 10.0) / 1e6 * (1 + harness.CREDIT_FEE))
    reply = {"usage": {"prompt_tokens": n_in, "completion_tokens": harness.MAX_TOKENS}}
    assert harness.actual_cost(reply, MODEL) == pytest.approx(worst)
    assert harness.actual_cost({"usage": {"cost": 0.01}}, MODEL) == pytest.approx(0.01 * 1.055)


def test_preflight_refuses_a_run_over_the_limit(setup, tmp_path):
    cat, trials = setup
    with pytest.raises(harness.LimitReached):
        harness.run(trials, cat, MODEL, Scripted(), harness.Budget(limit=0.01), tmp_path / "log.jsonl")
    assert not (tmp_path / "log.jsonl").exists() or (tmp_path / "log.jsonl").read_text() == ""


def test_run_stops_before_the_call_that_would_cross_the_limit(setup, tmp_path):
    cat, trials = setup
    bodies = [harness.build_request(t, cat, MODEL) for t in trials]
    total = sum(harness.worst_case_cost(b, MODEL) for b in bodies)
    budget_tight = harness.Budget(limit=total + 1e-9)

    class Expensive(Scripted):  # each call actually costs its full worst case
        def __call__(self, body):
            r = super().__call__(body)
            r["usage"] = {"cost": harness.worst_case_cost(body, MODEL) / (1 + harness.CREDIT_FEE)}
            return r

    # preflight passes; then spend from elsewhere eats into the limit mid-run
    log = tmp_path / "log.jsonl"
    seen = []

    def eat(rec):
        seen.append(rec)
        if len(seen) == 3:
            budget_tight.add(total / 2)

    out = harness.run(trials, cat, MODEL, Expensive(), budget_tight, log, sleep=NO_SLEEP, on_record=eat)
    assert out["stopped"] and 3 <= len(seen) < len(trials)
    assert budget_tight.spent <= budget_tight.limit


def test_retries_then_missing(setup, tmp_path):
    cat, trials = setup
    log = tmp_path / "log.jsonl"
    out = harness.run(trials[:2], cat, MODEL, Scripted(fail=harness.MAX_RETRIES), harness.Budget(1e9),
                      log, sleep=NO_SLEEP)
    recs = [json.loads(line) for line in log.read_text().splitlines()]
    assert out["missing"] == 0 and all(len(r["errors"]) == harness.MAX_RETRIES for r in recs)
    log2 = tmp_path / "log2.jsonl"
    out = harness.run(trials[:2], cat, MODEL, Scripted(fail=harness.MAX_RETRIES + 1),
                      harness.Budget(1e9), log2, sleep=NO_SLEEP)
    recs = [json.loads(line) for line in log2.read_text().splitlines()]
    assert out["missing"] == 2 and all(r["missing"] and r["response"] is None for r in recs)
    assert all(r["cost_usd"] == 0 for r in recs)


def test_resume_skips_logged_trials(setup, tmp_path):
    cat, trials = setup
    log = tmp_path / "log.jsonl"
    harness.run(trials[:5], cat, MODEL, Scripted(), harness.Budget(1e9), log, sleep=NO_SLEEP)
    t = Scripted()
    out = harness.run(trials, cat, MODEL, t, harness.Budget(1e9), log, sleep=NO_SLEEP)
    assert out["trials"] == len(trials) - 5 and t.n == len(trials) - 5
    ids = [json.loads(line)["trial_id"] for line in log.read_text().splitlines()]
    assert sorted(ids) == sorted(x["trial_id"] for x in trials)


def test_a_changed_version_string_is_flagged(setup, tmp_path):
    cat, trials = setup
    log = tmp_path / "log.jsonl"
    harness.run(trials[:3], cat, MODEL, Scripted(versions=["v1", "v1", "v2"]), harness.Budget(1e9),
                log, sleep=NO_SLEEP)
    flags = [json.loads(line)["version_changed"] for line in log.read_text().splitlines()]
    assert flags == [False, False, True]


def test_record_has_the_preregistered_fields(setup, tmp_path):
    cat, trials = setup
    log = tmp_path / "log.jsonl"
    harness.run(trials[:1], cat, MODEL, Scripted(), harness.Budget(1e9), log, sleep=NO_SLEEP)
    rec = json.loads(log.read_text())
    for k in ("trial_id", "seed", "model_version", "date", "temperature", "request_sha256",
              "response", "usage", "cost_usd"):
        assert k in rec
    assert rec["temperature"] is None and rec["seed"] == trials[0]["seed"]


def test_mock_agent_is_reproducible_and_position_biased(setup):
    cat, trials = setup
    names = frozenset(cat.tools[t].name for t in cat.queries["q0"].capable)
    body = harness.build_request(trials[0], cat, MODEL)
    a = harness.MockTransport(capable_names=names, p_error=0)
    b = harness.MockTransport(capable_names=names, p_error=0)
    assert a(body) == b(body)


def _load_script(name):
    path = Path(__file__).resolve().parents[1] / "scripts" / name
    spec = importlib.util.spec_from_file_location(name.replace(".py", ""), path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_gate_must_be_approved(tmp_path):
    run = _load_script("05_run.py")
    status = tmp_path / "STATUS.md"
    status.write_text(
        "---\nstage: x\nneeds:\n  - id: pilot-api\n    recommended_limit: $30\napproved:\n"
        "  - {id: data-source, limit: $0, date: 2026-10-28}\n"
        "  - {id: pilot-api, limit: $25, date: 2026-11-01}\n---\n# body mentions id: other, limit: $99\n")
    assert run.approved_limit("pilot-api", status) == 25.0
    assert run.approved_limit("data-source", status) == 0.0
    assert run.approved_limit("other", status) is None
    status.write_text("---\nneeds:\n  - {id: pilot-api, limit: $30}\napproved:\n---\n")
    assert run.approved_limit("pilot-api", status) is None


def test_every_preregistered_model_is_in_the_harness():
    from clickmodels import analysis

    for key in set(analysis.E0_MODELS) | set(analysis.E1_MODELS):
        assert harness.MODELS[key].key == key


@pytest.mark.parametrize("exc", [
    __import__("http.client").client.IncompleteRead(b"partial"),
    ConnectionResetError("reset by peer"),
    TimeoutError("timed out"),
])
def test_openrouter_transport_turns_cut_off_or_reset_responses_into_retryable_errors(monkeypatch, exc):
    class Resp:
        def __enter__(self):
            return self

        def __exit__(self, *a):
            return False

        def read(self):
            raise exc

    monkeypatch.setattr(harness.urllib.request, "urlopen", lambda req, timeout: Resp())
    transport = harness.OpenRouterTransport()
    with pytest.raises(harness.TransportError):
        transport({"model": "x", "messages": []})
    response, errors = harness.call_with_retries(transport, {"model": "x"}, sleep=lambda s: None)
    assert response is None and len(errors) == harness.MAX_RETRIES + 1


def test_logged_spend_sums_call_logs_and_skips_parsed_files(tmp_path):
    run = _load_script("05_run.py")
    (tmp_path / "E0_a.jsonl").write_text(json.dumps({"cost_usd": 0.5}) + "\n" + json.dumps({"cost_usd": 0.25}) + "\n")
    (tmp_path / "smoke_b.jsonl").write_text(json.dumps({"cost_usd": 0.125}) + "\n")
    (tmp_path / "E0_a.parsed.jsonl").write_text(json.dumps({"outcome": "chosen"}) + "\n")
    assert run.logged_spend(tmp_path) == 0.875


def _flaky(errors):
    seq = list(errors)

    def transport(body):
        if seq:
            raise harness.TransportError(seq.pop(0))
        return {"ok": True}
    return transport


RL = 'HTTP 429: {"error":{"metadata":{"headers":{"X-RateLimit-Reset":"1000000"}}}}'


def test_rate_limits_are_waited_out_without_using_retries():
    slept = []
    resp, errors = harness.call_with_retries(_flaky([RL] * 10 + ["HTTP 500"] * 3), {}, sleep=slept.append)
    assert resp == {"ok": True} and len(errors) == 13
    resp, errors = harness.call_with_retries(_flaky(["HTTP 500"] * 4), {}, sleep=slept.append)
    assert resp is None and len(errors) == 4


def test_rate_limit_waits_are_capped_and_follow_the_reset_time():
    resp, errors = harness.call_with_retries(_flaky([RL] * 100), {}, sleep=lambda s: None, max_rate_waits=5)
    assert resp is None and len(errors) == 5 + harness.MAX_RETRIES + 1
    assert harness.rate_wait_seconds(RL, now=990.0) == pytest.approx(11.0)
    assert harness.rate_wait_seconds("HTTP 429: no headers") == harness.RATE_WAIT_DEFAULT
    assert harness.rate_wait_seconds(RL, now=2000.0) == 1.0


def test_done_trials_reruns_rate_limited_misses_only(tmp_path):
    log = tmp_path / "E0_m.jsonl"
    recs = [{"trial_id": "a", "missing": True, "errors": [RL] * 4},
            {"trial_id": "b", "missing": True, "errors": [RL, "HTTP 500", "HTTP 500", "HTTP 500"]},
            {"trial_id": "c", "missing": False, "errors": []},
            {"trial_id": "d", "missing": True, "errors": [RL] * 4},
            {"trial_id": "d", "missing": False, "errors": []}]
    log.write_text("".join(json.dumps(r) + "\n" for r in recs))
    assert harness.done_trials(log) == {"b", "c", "d"}


def test_workers_log_every_trial_once_like_a_sequential_run(setup, tmp_path):
    cat, trials = setup
    seq, par = tmp_path / "seq.jsonl", tmp_path / "par.jsonl"
    harness.run(trials, cat, MODEL, Scripted(), harness.Budget(1e9), seq, sleep=NO_SLEEP)
    out = harness.run(trials, cat, MODEL, Scripted(), harness.Budget(1e9), par, sleep=NO_SLEEP, workers=4)
    load = lambda p: {r["trial_id"]: r for r in map(json.loads, p.read_text().splitlines())}  # noqa: E731
    a, b = load(seq), load(par)
    assert len(par.read_text().splitlines()) == len(trials) and set(a) == set(b)
    keep = ("request_sha256", "response", "cost_usd", "missing")
    assert all({k: a[t][k] for k in keep} == {k: b[t][k] for k in keep} for t in a)
    assert out["missing"] == 0 and out["stopped"] is None


def test_workers_reserve_worst_cases_so_calls_in_flight_fit_the_limit(setup, tmp_path):
    import threading
    import time as _time
    cat, trials = setup
    bodies = [harness.build_request(t, cat, MODEL) for t in trials]
    worst = [harness.worst_case_cost(b, MODEL) for b in bodies]
    # room for the run's worst case, but the budget's check is also asked per call with what is in
    # flight: record the largest amount ever committed (spent + reserved) and compare to the limit
    budget = harness.Budget(limit=sum(worst))
    peak, checks, lock = [0.0], [], threading.Lock()
    orig = budget.check

    def check(w):
        with lock:
            checks.append(w)
            peak[0] = max(peak[0], budget.spent + w)
        orig(w)
    budget.check = check

    class Slow(Scripted):
        def __call__(self, body):
            _time.sleep(0.01)
            return super().__call__(body)

    out = harness.run(trials, cat, MODEL, Slow(), budget, tmp_path / "x.jsonl", sleep=NO_SLEEP, workers=8)
    assert out["stopped"] is None and len(checks) == len(trials)
    assert max(checks) > max(worst)  # in-flight reservations were counted
    assert peak[0] <= budget.limit + 1e-12
