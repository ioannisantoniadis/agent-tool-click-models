"""Parse a logged call into a trial outcome (PREREGISTRATION.md, "Outcome of a trial").

Outcomes, decided only from the structured response, in this order:
  missing   every attempt failed (no response after retries); excluded and counted
  refusal   the provider marks a refusal: a non-empty `message.refusal`, or finish_reason
            "content_filter"
  invalid   more than one tool call (the first is not taken), or a called name not in the list
  chosen    exactly one tool call naming a listed tool; `chosen_position` is its 1-based position
  no_call   anything else: no tool call (text only, or an empty reply)
Text is never read for meaning: a text reply that declines in words is *no_call*, and the text is kept
in the parsed record so any reading of it is exploratory and labelled as such.
"""

from __future__ import annotations

OUTCOMES = ("chosen", "no_call", "refusal", "invalid", "missing")


def parse_call(record: dict, trial: dict, names: list[str]) -> dict:
    """`names` are the function names of `trial["tools"]`, in list order."""
    if record["trial_id"] != trial["trial_id"]:
        raise ValueError("record and trial differ")
    out = {"trial_id": trial["trial_id"], "outcome": None, "chosen_position": None,
           "called_names": [], "text": None, "finish_reason": None,
           "model_version": record.get("model_version")}
    resp = record.get("response")
    if record.get("missing") or not resp:
        out["outcome"] = "missing"
        return out
    choice = (resp.get("choices") or [{}])[0]
    msg = choice.get("message") or {}
    out["finish_reason"] = choice.get("finish_reason")
    out["text"] = msg.get("content")
    calls = msg.get("tool_calls") or []
    out["called_names"] = [(c.get("function") or {}).get("name") for c in calls]
    if msg.get("refusal") or out["finish_reason"] == "content_filter":
        out["outcome"] = "refusal"
    elif len(calls) > 1:
        out["outcome"] = "invalid"
    elif len(calls) == 1:
        name = out["called_names"][0]
        if name in names:
            out["outcome"] = "chosen"
            out["chosen_position"] = names.index(name) + 1
        else:
            out["outcome"] = "invalid"
    else:
        out["outcome"] = "no_call"
    return out


def correct(parsed: dict, trial: dict) -> bool:
    """Correct = the chosen tool is capable; every other outcome is not correct."""
    return parsed["outcome"] == "chosen" and parsed["chosen_position"] in trial["capable_positions"]
