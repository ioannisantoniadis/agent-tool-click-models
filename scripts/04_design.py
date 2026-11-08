"""Write an experiment's trials as seeded JSONL.

    uv run python scripts/04_design.py [--experiment E0|E1] [--catalog data/derived/catalog_empty_norm.json]

E0 (PREREGISTRATION.md, "Decision thresholds"): every query of the E0 family, K = 5 and K = 20, hard
tier, the capable tool in each of positions 1-5 and bins 6-10, 11-15, 16-20: 13 trials per query.
E1 (docs/paper.md, "The minimal experiment"; PREREGISTRATION.md, "E1 size"; `lists.minimal_trials`):
the same 13 placements twice at the hard tier (fresh draws; e1-power, option c) and once at the 50%
tier, plus one two-capable swap pair (both orders) per query for K = 5 and K = 20 at the hard tier:
43 trials per query (now `--experiment E1-m1`, superseded). E1 since 2026-11-08 (PREREGISTRATION.md,
Deviations; `lists.e1_m2_trials`): E0b's two-capable trial in every cell, twice at the hard tier and
once at the 50% tier, plus temperature-0 repeats of a seeded 20%: 46.8 trials per query. E0b, E0's harder variant (PREREGISTRATION.md, Deviations, 2026-11-07;
`lists.adjacent_trials`): E0's queries and cells, with two capable tools per list (A in the design
cell, B at a random other position): 13 trials per query. The IIA repeats belong to E2 and are not written here.
Trials hold query text, so the file goes to data/derived/ (not committed); its SHA-256 is printed for
the run log.
"""

import argparse
from collections import Counter
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from clickmodels.lists import (adjacent_trials, e1_m2_trials, load_catalog, minimal_trials,  # noqa: E402
                               pilot_trials, write_jsonl)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--experiment", default="E0", choices=["E0", "E0b", "E1", "E1-m1"],
                    help="E1 = the m = 2 design (Deviations, 2026-11-08); E1-m1 = the superseded single-capable design")
    ap.add_argument("--catalog", default="data/derived/catalog_empty_norm.json")
    ap.add_argument("--splits", default="data/splits.json")
    ap.add_argument("--out", default=None)
    args = ap.parse_args()

    catalog = load_catalog(args.catalog)
    with open(args.splits, encoding="utf-8") as f:
        # E0b, E0's harder variant, uses E0's queries
        query_ids = json.load(f)["queries"][{"E0b": "E0", "E1-m1": "E1"}.get(args.experiment, args.experiment)]
    if args.experiment == "E0":
        trials = pilot_trials(catalog, query_ids, Ks=(5, 20), tier="hard", experiment="E0")
    elif args.experiment == "E0b":
        trials = adjacent_trials(catalog, query_ids, Ks=(5, 20), tier="hard", experiment="E0b")
    elif args.experiment == "E1":
        trials = e1_m2_trials(catalog, query_ids, experiment="E1")
    else:
        trials = minimal_trials(catalog, query_ids, experiment="E1")
    out = Path(args.out or f"data/derived/trials_{args.experiment}.jsonl")
    sha = write_jsonl(trials, out)
    print(json.dumps({"experiment": args.experiment, "queries": len(query_ids),
                      "trials": len(trials),
                      "by_kind": dict(Counter(("swap" if "pair_id" in t else "m2" if t.get("m") == 2 else "single")
                                              + ("/t0" if t.get("temperature") == 0 else "") + f"/K{t['K']}/{t['tier']}"
                                              for t in trials)),
                      "catalog": args.catalog, "out": str(out),
                      "sha256": sha}, indent=1))


if __name__ == "__main__":
    main()
