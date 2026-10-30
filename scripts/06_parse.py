"""Parse a call log into trial outcomes and summarise them per K and cell.

    uv run python scripts/06_parse.py --log data/derived/runs/dryrun/E0_haiku-5.5.jsonl

Writes <log>.parsed.jsonl (one outcome per trial, `clickmodels.parse`) and prints outcome counts,
per-cell accuracy, shuffled-list accuracy and the point estimate of the position curve per K. The
bootstrap intervals and the E0 decision are `10_fit.py`'s job, on real runs only.
"""

import argparse
import json
import sys
from collections import Counter
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from clickmodels import choice  # noqa: E402
from clickmodels.lists import load_catalog, write_jsonl  # noqa: E402
from clickmodels.parse import OUTCOMES, correct, parse_call  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--log", required=True)
    ap.add_argument("--trials", default="data/derived/trials_E0.jsonl")
    ap.add_argument("--catalog", default="data/derived/catalog_empty_norm.json")
    args = ap.parse_args()

    catalog = load_catalog(args.catalog)
    with open(args.trials, encoding="utf-8") as f:
        trials = {t["trial_id"]: t for t in map(json.loads, f) if t}
    with open(args.log, encoding="utf-8") as f:
        records = [json.loads(line) for line in f if line.strip()]

    rows = []
    for rec in records:
        t = trials[rec["trial_id"]]
        p = parse_call(rec, t, [catalog.tools[i].name for i in t["tools"]])
        p.update({"query_id": t["query_id"], "K": t["K"], "cell": t["cell"],
                  "capable_positions": t["capable_positions"], "correct": correct(p, t)})
        rows.append(p)
    sha = write_jsonl(rows, Path(args.log).with_suffix(".parsed.jsonl"))
    df = pd.DataFrame(rows)

    summary = {"log": args.log, "parsed_sha256": sha, "trials": len(df),
               "outcomes": {o: int(Counter(df["outcome"])[o]) for o in OUTCOMES},
               "model_versions": sorted(map(str, df["model_version"].dropna().unique())), "by_K": {}}
    for K, d in df[df["outcome"] != "missing"].groupby("K"):
        acc = d.groupby("cell")["correct"].mean()
        labels = [choice.cell_label(c) for c in range(choice.n_cells(K))]
        cells = {c: float(acc[lab]) for c, lab in enumerate(labels) if lab in acc}
        chosen = d[d["outcome"] == "chosen"].assign(group=f"K{K}")
        fit = choice.fit(choice.ChoiceData.from_frame(chosen))
        summary["by_K"][int(K)] = {
            "cell_accuracy": {labels[c]: round(a, 4) for c, a in cells.items()},
            "shuffled_accuracy": (round(choice.shuffled_accuracy(cells, K), 4)
                                  if len(cells) == len(labels) else None),
            "beta": {k: round(v, 4) for k, v in fit.beta_series().items()},
            "u": round(fit.u[f"K{K}"], 4), "spread_1_5": round(choice.spread(fit.beta), 4),
        }
    print(json.dumps(summary, indent=1))


if __name__ == "__main__":
    main()
