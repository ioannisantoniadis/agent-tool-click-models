"""Committable checkpoints of a paid call log, so a run spread over several sessions never loses paid work.

The raw logs live in `data/derived/runs/` (not committed: their responses echo BiasBusters text, which
has no license; STATUS.md `data-source`). A container can be reclaimed at any time, so after each chunk
of a paid run the log is reduced to a checkpoint that holds only what the analysis and the budget need,
and no dataset text:

- trial id, seed, model key/id/version, date, temperature, max_tokens, request hash, usage, cost,
  seconds, errors and `missing`, as logged;
- of the response: finish_reason, whether a refusal was marked, whether text was present, and each
  tool call as the 1-based position of the called name in the trial's list (None for a name not in the
  list). Arguments and text are dropped.

`restore` turns a checkpoint record back into a raw-format record that `harness.done_trials` and
`parse.parse_call` treat exactly as the original (same outcome and chosen position); the text is None
and the record carries `restored_from_checkpoint: True`.
"""

from __future__ import annotations

import json
from pathlib import Path

UNLISTED = "__unlisted__"  # stands in for a called name that was not in the trial's list
KEEP = ("trial_id", "seed", "model_key", "model_id", "model_version", "version_changed", "date",
        "temperature", "max_tokens", "request_sha256", "errors", "missing", "usage", "cost_usd",
        "seconds")


def strip(record: dict, names: list[str]) -> dict:
    """`names` are the function names of the trial's tools, in list order."""
    out = {k: record.get(k) for k in KEEP}
    out["errors"] = [str(e)[:300] for e in (record.get("errors") or [])]
    resp = record.get("response")
    if not resp:
        out["response"] = None
        return out
    choice = (resp.get("choices") or [{}])[0]
    msg = choice.get("message") or {}
    calls = msg.get("tool_calls") or []
    called = [(c.get("function") or {}).get("name") for c in calls]
    out["response"] = {
        "model": resp.get("model"),
        "finish_reason": choice.get("finish_reason"),
        "refusal": bool(msg.get("refusal")),
        "has_text": bool(msg.get("content")),
        "called_positions": [names.index(n) + 1 if n in names else None for n in called],
    }
    return out


def restore(ckpt: dict, names: list[str]) -> dict:
    rec = {k: ckpt.get(k) for k in KEEP}
    rec["restored_from_checkpoint"] = True
    r = ckpt.get("response")
    if r is None:
        rec["response"] = None
        return rec
    calls = [{"type": "function",
              "function": {"name": names[p - 1] if p else UNLISTED, "arguments": None}}
             for p in r["called_positions"]]
    msg = {"role": "assistant", "content": None, "tool_calls": calls or None,
           "refusal": "[refusal; text not kept in the checkpoint]" if r["refusal"] else None}
    rec["response"] = {"model": r.get("model"), "usage": ckpt.get("usage"),
                       "choices": [{"finish_reason": r["finish_reason"], "message": msg}]}
    return rec


def _names(trial: dict, catalog) -> list[str]:
    return [catalog.tools[i].name for i in trial["tools"]]


def write_checkpoint(log_path, ckpt_path, trials: dict, catalog) -> int:
    """Checkpoint every record of the raw log (all records, in log order). Returns the count."""
    rows = []
    with open(log_path, encoding="utf-8") as f:
        for line in f:
            if line.strip():
                rec = json.loads(line)
                rows.append(strip(rec, _names(trials[rec["trial_id"]], catalog)))
    Path(ckpt_path).parent.mkdir(parents=True, exist_ok=True)
    tmp = Path(str(ckpt_path) + ".tmp")
    tmp.write_text("".join(json.dumps(r, sort_keys=True) + "\n" for r in rows), encoding="utf-8")
    tmp.replace(ckpt_path)
    return len(rows)


def restore_log(ckpt_path, log_path, trials: dict, catalog) -> int:
    """Rebuild a raw-format log from a checkpoint. Refuses to overwrite an existing log."""
    if Path(log_path).exists():
        raise FileExistsError(f"{log_path} exists; restore only into a fresh container")
    rows = []
    with open(ckpt_path, encoding="utf-8") as f:
        for line in f:
            if line.strip():
                c = json.loads(line)
                rows.append(restore(c, _names(trials[c["trial_id"]], catalog)))
    Path(log_path).parent.mkdir(parents=True, exist_ok=True)
    Path(log_path).write_text("".join(json.dumps(r, sort_keys=True) + "\n" for r in rows),
                              encoding="utf-8")
    return len(rows)
