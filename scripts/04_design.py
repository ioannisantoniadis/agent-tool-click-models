"""Write an experiment's trials as seeded JSONL (E0 only so far; E1's swap and IIA trials come later).

    uv run python scripts/04_design.py [--experiment E0] [--catalog data/derived/catalog_empty_norm.json]

E0 (PREREGISTRATION.md, "Decision thresholds"): every query of the E0 family, K = 5 and K = 20, hard
tier, the capable tool in each of positions 1-5 and bins 6-10, 11-15, 16-20: 13 trials per query.
Trials hold query text, so the file goes to data/derived/ (not committed); its SHA-256 is printed for
the run log.
"""

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from clickmodels.lists import load_catalog, pilot_trials, write_jsonl  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--experiment", default="E0", choices=["E0"])
    ap.add_argument("--catalog", default="data/derived/catalog_empty_norm.json")
    ap.add_argument("--splits", default="data/splits.json")
    ap.add_argument("--out", default=None)
    args = ap.parse_args()

    catalog = load_catalog(args.catalog)
    with open(args.splits, encoding="utf-8") as f:
        query_ids = json.load(f)["queries"][args.experiment]
    trials = pilot_trials(catalog, query_ids, Ks=(5, 20), tier="hard", experiment=args.experiment)
    out = Path(args.out or f"data/derived/trials_{args.experiment}.jsonl")
    sha = write_jsonl(trials, out)
    print(json.dumps({"experiment": args.experiment, "queries": len(query_ids),
                      "trials": len(trials), "catalog": args.catalog, "out": str(out),
                      "sha256": sha}, indent=1))


if __name__ == "__main__":
    main()
