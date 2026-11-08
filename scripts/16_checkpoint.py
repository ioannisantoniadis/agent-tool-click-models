"""Save or restore committable checkpoints of paid call logs (`clickmodels.checkpoint`).

    uv run python scripts/16_checkpoint.py save --gate e1        # data/derived/runs/e1/*.jsonl -> data/runs/e1/
    uv run python scripts/16_checkpoint.py restore --gate e1     # fresh container: the reverse

`save` also checks, for every checkpoint, that the restored log parses to the same outcomes and
chosen positions as the raw log, and that its logged spend is the same.
"""

import argparse
import json
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from clickmodels import checkpoint  # noqa: E402
from clickmodels.lists import load_catalog  # noqa: E402
from clickmodels.parse import parse_call  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]


def outcomes(log_path, trials, catalog):
    out = {}
    with open(log_path, encoding="utf-8") as f:
        for line in f:
            if line.strip():
                r = json.loads(line)
                t = trials[r["trial_id"]]
                p = parse_call(r, t, [catalog.tools[i].name for i in t["tools"]])
                out[r["trial_id"]] = (p["outcome"], p["chosen_position"], round(r["cost_usd"], 12))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("action", choices=["save", "restore"])
    ap.add_argument("--gate", required=True)
    ap.add_argument("--trials", default="data/derived/trials_E1.jsonl")
    ap.add_argument("--catalog", default="data/derived/catalog_empty_norm.json")
    ap.add_argument("--runs", default="data/derived/runs")
    ap.add_argument("--checkpoints", default="data/runs")
    args = ap.parse_args()
    catalog = load_catalog(args.catalog)
    with open(args.trials, encoding="utf-8") as f:
        trials = {t["trial_id"]: t for t in map(json.loads, f)}
    run_dir, ck_dir = Path(args.runs) / args.gate, Path(args.checkpoints) / args.gate
    report = {}
    if args.action == "save":
        for log in sorted(run_dir.glob("*.jsonl")):
            if log.name.endswith(".parsed.jsonl"):
                continue
            ck = ck_dir / log.name
            with tempfile.TemporaryDirectory() as d:
                # a run may still be appending: work on a snapshot of its complete lines
                data = log.read_bytes()
                snap = Path(d) / "snapshot.jsonl"
                snap.write_bytes(data[: data.rfind(b"\n") + 1])
                n = checkpoint.write_checkpoint(snap, ck, trials, catalog)
                back = Path(d) / log.name
                checkpoint.restore_log(ck, back, trials, catalog)
                same = outcomes(snap, trials, catalog) == outcomes(back, trials, catalog)
            if not same:
                sys.exit(f"checkpoint of {log} does not reproduce its outcomes")
            report[log.name] = {"records": n, "checkpoint": str(ck), "verified": same}
    else:
        for ck in sorted(ck_dir.glob("*.jsonl")):
            log = run_dir / ck.name
            if log.exists():
                report[ck.name] = {"skipped": f"{log} exists"}
                continue
            report[ck.name] = {"records": checkpoint.restore_log(ck, log, trials, catalog),
                               "log": str(log)}
    print(json.dumps(report, indent=1))


if __name__ == "__main__":
    main()
