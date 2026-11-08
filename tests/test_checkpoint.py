import json
from types import SimpleNamespace

import pytest

from clickmodels import checkpoint, harness
from clickmodels.parse import parse_call

NAMES = ["alpha", "beta", "gamma"]
TRIAL = {"trial_id": "t1", "tools": ["s/alpha", "s/beta", "s/gamma"], "capable_positions": [2, 3]}
CATALOG = SimpleNamespace(tools={f"s/{n}": SimpleNamespace(name=n) for n in NAMES})


def rec(response, missing=False, errors=()):
    return {"trial_id": "t1", "seed": 7, "model_key": "m", "model_id": "x/m", "model_version": "x/m",
            "version_changed": False, "date": "2026-11-08T00:00:00+00:00", "temperature": None,
            "max_tokens": 1024, "request_sha256": "ab", "response": response, "errors": list(errors),
            "missing": missing, "usage": {"prompt_tokens": 10}, "cost_usd": 0.001, "seconds": 1.0}


def resp(calls=(), content=None, refusal=None, finish="tool_calls"):
    tc = [{"id": "c", "type": "function", "function": {"name": n, "arguments": '{"q": "secret text"}'}}
          for n in calls]
    return {"model": "x/m", "usage": {"prompt_tokens": 10},
            "choices": [{"finish_reason": finish,
                         "message": {"content": content, "tool_calls": tc or None, "refusal": refusal}}]}


CASES = [
    resp(["beta"]),                       # chosen, position 2
    resp(["gamma", "alpha"]),             # invalid: two calls
    resp(["delta"]),                      # invalid: unlisted name
    resp([], content="I cannot", finish="stop"),  # no_call
    resp([], refusal="no", finish="stop"),        # refusal
    resp([], finish="content_filter"),            # refusal
    None,                                         # missing
]


@pytest.mark.parametrize("response", CASES)
def test_round_trip_keeps_the_outcome(response):
    original = rec(response, missing=response is None)
    restored = checkpoint.restore(checkpoint.strip(original, NAMES), NAMES)
    a, b = parse_call(original, TRIAL, NAMES), parse_call(restored, TRIAL, NAMES)
    for k in ("outcome", "chosen_position", "finish_reason", "model_version"):
        assert a[k] == b[k]
    assert len(a["called_names"]) == len(b["called_names"])
    assert restored["cost_usd"] == original["cost_usd"] and restored["usage"] == original["usage"]


def test_checkpoint_holds_no_text_or_arguments():
    c = checkpoint.strip(rec(resp(["beta"], content="some dataset text")), NAMES)
    s = json.dumps(c)
    assert "secret text" not in s and "some dataset text" not in s and "beta" not in s
    assert c["response"]["called_positions"] == [2] and c["response"]["has_text"]


def test_files_round_trip_and_resume_set(tmp_path):
    log, ckpt, back = tmp_path / "E1_m.jsonl", tmp_path / "ck.jsonl", tmp_path / "r" / "E1_m.jsonl"
    rate = rec(None, missing=True, errors=["HTTP 429 rate limited"])
    rows = [rate, rec(resp(["beta"]))]  # a rate-limit miss, then the re-run of the same trial
    log.write_text("".join(json.dumps(r) + "\n" for r in rows))
    trials = {"t1": TRIAL}
    assert checkpoint.write_checkpoint(log, ckpt, trials, CATALOG) == 2
    assert checkpoint.restore_log(ckpt, back, trials, CATALOG) == 2
    assert harness.done_trials(back) == harness.done_trials(log) == {"t1"}
    with pytest.raises(FileExistsError):
        checkpoint.restore_log(ckpt, back, trials, CATALOG)
