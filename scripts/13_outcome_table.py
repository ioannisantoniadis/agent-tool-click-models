"""Descriptive outcome table of an experiment's parsed logs (EXPLORATORY: not a preregistered measure).

    uv run python scripts/13_outcome_table.py --runs data/derived/runs/pilot-api --experiment E0 \
        --out results/E0_outcomes.json

Per model and K: trials, chosen, chosen-and-wrong (a non-capable tool picked: the only outcome the
position model learns from), no_call / refusal / invalid / missing, and no_call per cell; the
number of distinct queries with a no_call; and which wrong tools were picked, by position. Applies the
label check's exclusions like the preregistered analyses. Written to show *why* a preregistered fit
looks as it does (e.g. a curve fitted to data with no wrong choices), never to replace it.
"""

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from clickmodels import analysis  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]


def table(df) -> dict:
    out = {}
    for K, d in df.groupby("K"):
        ch = d[d["outcome"] == "chosen"]
        wrong = ch[~ch["correct"].astype(bool)]
        nc = d[d["outcome"] == "no_call"]
        out[str(K)] = {
            "trials": int(len(d)),
            "outcomes": {k: int(v) for k, v in d["outcome"].value_counts().sort_index().items()},
            "chosen_wrong": int(len(wrong)),
            "chosen_wrong_by_position": {str(int(k)): int(v) for k, v in
                                         wrong["chosen_position"].value_counts().sort_index().items()},
            "no_call_by_cell": {str(k): int(v) for k, v in nc.groupby("cell").size().items()},
            "no_call_queries": int(nc["query_id"].nunique()),
        }
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--runs", required=True)
    ap.add_argument("--experiment", default="E0")
    ap.add_argument("--models", nargs="+", default=list(analysis.E0_MODELS))
    ap.add_argument("--label-check", default=str(ROOT / "data" / "label_check.json"))
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    exclude, ex_note = analysis.load_exclusions(args.label_check)
    frames, notes = analysis.load_parsed(args.runs, args.experiment, args.models, exclude)
    dry = analysis.is_dry_run(notes)
    if dry and "results" in Path(args.out).parts:
        sys.exit("a dry run is not a result: write it outside results/")
    result = {"experiment": args.experiment, "exploratory": True, "dry_run": dry,
              "commit": analysis.git_commit(), "label_check": ex_note, "inputs": notes,
              "models": {m: table(df) for m, df in frames.items()}}
    Path(args.out).write_text(json.dumps(result, indent=1) + "\n", encoding="utf-8")
    print(json.dumps({m: {K: {k: v[k] for k in ("outcomes", "chosen_wrong", "no_call_queries")}
                          for K, v in t.items()} for m, t in result["models"].items()}, indent=1))


if __name__ == "__main__":
    main()
