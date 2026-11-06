"""E0 analysis: position curves with query-bootstrap intervals and the preregistered E0 decision.

    uv run python scripts/10_fit.py --runs data/derived/runs/pilot-api --out results/E0_fit.json
    uv run python scripts/10_fit.py --runs data/derived/runs/dryrun          # mock dry run

Reads `<runs>/E0_<model>.parsed.jsonl` (from 06_parse.py) for the preregistered E0 models and writes
per model and K: outcome counts, per-cell and shuffled-list accuracy, beta with 95% intervals (B =
2,000 query resamples, seeds fixed per model and K), spread with its interval, flatness; then the
decision (proceed / stop_branch / author_decides / incomplete), all by `clickmodels.analysis`.
Output defaults to `<runs>/E0_fit.json`; a dry run (mock or synthetic model versions) may not be
written into results/.
"""

import argparse
import json
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from clickmodels import analysis  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--runs", required=True, help="directory with E0_<model>.parsed.jsonl")
    ap.add_argument("--models", nargs="+", default=list(analysis.E0_MODELS))
    ap.add_argument("--B", type=int, default=analysis.B_DEFAULT)
    ap.add_argument("--jobs", type=int, default=3)
    ap.add_argument("--out")
    ap.add_argument("--label-check", default=str(ROOT / "data" / "label_check.json"),
                    help="the second-model check's result; its excluded queries are dropped")
    ap.add_argument("--no-label-check", action="store_true",
                    help="dry runs only: keep every query (refused for a real run)")
    args = ap.parse_args()

    t0 = time.time()
    exclude, ex_note = (set(), None) if args.no_label_check else analysis.load_exclusions(args.label_check)
    frames, notes = analysis.load_parsed(args.runs, "E0", args.models, exclude)
    dry = analysis.is_dry_run(notes)
    if args.no_label_check and not dry:
        sys.exit("the label check's exclusions are preregistered: --no-label-check is for dry runs only")
    out = Path(args.out) if args.out else Path(args.runs) / "E0_fit.json"
    if dry and "results" in out.parts:
        sys.exit("a dry run is not a result: write it outside results/")
    with ProcessPoolExecutor(max_workers=args.jobs) as ex:
        futures = {m: ex.submit(analysis.e0_model, df, m, args.B) for m, df in frames.items()}
        models = {m: f.result() for m, f in futures.items()}
    result = {
        "experiment": "E0", "dry_run": dry,
        "note": "DRY RUN on a mock agent: synthetic data, not a result" if dry else None,
        "commit": analysis.git_commit(), "B": args.B, "label_check": ex_note, "inputs": notes,
        "decision": analysis.e0_decision(models, expected=tuple(args.models)),
        "models": models, "seconds": round(time.time() - t0, 1),
    }
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(result, indent=1, default=str) + "\n", encoding="utf-8")
    print(json.dumps({"out": str(out), "decision": result["decision"]["decision"],
                      "proceed_models": result["decision"]["proceed_models"], "dry_run": dry,
                      "seconds": result["seconds"]}, indent=1))


if __name__ == "__main__":
    main()
