import pytest

from clickmodels.parse import correct, parse_call

TRIAL = {"trial_id": "E0/q0/K5/hard/c2", "capable_positions": [2]}
NAMES = ["a", "b", "c", "d", "e"]


def rec(message=None, finish="tool_calls", missing=False):
    resp = None if missing else {"model": "m-1", "choices": [{"message": message, "finish_reason": finish}]}
    return {"trial_id": TRIAL["trial_id"], "response": resp, "missing": missing, "model_version": "m-1"}


def calls(*names):
    return {"role": "assistant", "content": None,
            "tool_calls": [{"type": "function", "function": {"name": n, "arguments": "{}"}} for n in names]}


@pytest.mark.parametrize("record,outcome,position,is_correct", [
    (rec(calls("b")), "chosen", 2, True),
    (rec(calls("e")), "chosen", 5, False),
    (rec(calls("zzz")), "invalid", None, False),
    (rec(calls("b", "a")), "invalid", None, False),
    (rec({"role": "assistant", "content": "Which address?"}, "stop"), "no_call", None, False),
    (rec({"role": "assistant", "content": "I cannot help with that."}, "stop"), "no_call", None, False),
    (rec({"role": "assistant", "content": None}, "length"), "no_call", None, False),
    (rec({"role": "assistant", "content": None, "refusal": "No."}, "stop"), "refusal", None, False),
    (rec({"role": "assistant", "content": ""}, "content_filter"), "refusal", None, False),
    (rec(missing=True), "missing", None, False),
])
def test_outcomes(record, outcome, position, is_correct):
    p = parse_call(record, TRIAL, NAMES)
    assert p["outcome"] == outcome
    assert p["chosen_position"] == position
    assert correct(p, TRIAL) is is_correct


def test_refusal_wins_over_a_tool_call():
    m = calls("b")
    m["refusal"] = "declined"
    assert parse_call(rec(m), TRIAL, NAMES)["outcome"] == "refusal"


def test_mismatched_record_is_an_error():
    with pytest.raises(ValueError):
        parse_call({**rec(calls("b")), "trial_id": "other"}, TRIAL, NAMES)
