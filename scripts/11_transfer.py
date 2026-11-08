"""E1 analysis: H1 (does the position curve transfer across families?) and H1b (is it steeper at the
hard tier than at the 50% tier?), as preregistered. `12_h1b.py` in the README's plan is folded in here.

    uv run python scripts/11_transfer.py --runs data/derived/runs/<e1-gate> --out results/E1_h1.json
    uv run python scripts/11_transfer.py --runs data/derived/runs/dryrun --models haiku-5.5 qwen3.5-9b

Reads `<runs>/E1_<model>.parsed.jsonl` (from 06_parse.py with --trials trials_E1.jsonl). Families
default to E1's in data/splits.json. E1 runs on two-capable lists (PREREGISTRATION.md, Deviations,
2026-11-08). Per model, K and tier: accuracy per family, the two-direction transfer MAE of tool A's
share against the flat baseline's, the pooled-family curve with intervals and its likelihood-ratio
test, pass or fail; then H1 support per model, H1b's delta with a joint query-bootstrap interval, the
temperature-0 secondary analysis, the H1 and H1b verdicts and the author's stop rule
(`clickmodels.analysis.e1m2_model`, `e1m2_decision`). A dry run may not be written into results/.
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
    ap.add_argument("--runs", required=True, help="directory with E1_<model>.parsed.jsonl")
    ap.add_argument("--models", nargs="+", default=list(analysis.E1_MODELS))
    ap.add_argument("--families", nargs=2)
    ap.add_argument("--B", type=int, default=analysis.B_DEFAULT)
    ap.add_argument("--jobs", type=int, default=3)
    ap.add_argument("--out")
    ap.add_argument("--label-check", default=str(ROOT / "data" / "label_check.json"),
                    help="the second-model check's result; its excluded queries are dropped")
    ap.add_argument("--no-label-check", action="store_true",
                    help="dry runs only: keep every query (refused for a real run)")
    args = ap.parse_args()

    t0 = time.time()
    families = tuple(args.families or json.loads((ROOT / "data/splits.json").read_text())["families"]["E1"])
    exclude, ex_note = (set(), None) if args.no_label_check else analysis.load_exclusions(args.label_check)
    frames, notes = analysis.load_parsed(args.runs, "E1", args.models, exclude)
    dry = analysis.is_dry_run(notes)
    if args.no_label_check and not dry:
        sys.exit("the label check's exclusions are preregistered: --no-label-check is for dry runs only")
    out = Path(args.out) if args.out else Path(args.runs) / "E1_h1.json"
    if dry and "results" in out.parts:
        sys.exit("a dry run is not a result: write it outside results/")
    with ProcessPoolExecutor(max_workers=args.jobs) as ex:
        futures = {m: ex.submit(analysis.e1m2_model, df, m, families, args.B) for m, df in frames.items()}
        models = {m: f.result() for m, f in futures.items()}
    result = {
        "experiment": "E1", "dry_run": dry,
        "note": "DRY RUN on a mock agent: synthetic data, not a result" if dry else None,
        "commit": analysis.git_commit(), "B": args.B, "label_check": ex_note, "families": families, "inputs": notes,
        "decision": analysis.e1m2_decision(models, expected=tuple(args.models)),
        "models": models, "seconds": round(time.time() - t0, 1),
    }
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(result, indent=1, default=str) + "\n", encoding="utf-8")
    d = result["decision"]
    print(json.dumps({"out": str(out), "H1": d["H1"], "H1_supporting": d["H1_supporting"], "H1b": d["H1b"],
                      "stop_rule": d["stop_rule"],
                      "H1b_supporting": d["H1b_supporting"], "dry_run": dry, "seconds": result["seconds"]}, indent=1))


if __name__ == "__main__":
    main()
