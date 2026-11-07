"""Error rates of E0b's decision rule on synthetic agents (a design check; synthetic, not a result).

    uv run python scripts/14_e0b_decision_check.py --reps 200 --out data/e0b_decision_check.json

For each synthetic position curve, draws `--reps` E0b-sized data sets (100 queries, 13 cells, two
capable tools, every choice between the two capable tools, as in E0 where no model chose a
near-miss) and applies the per-K inputs of `analysis.e0b_classify`: the identification guard, the
likelihood-ratio test, the spread and the earlier-tool share's query-bootstrap interval (B = 200 here,
2,000 in the real analysis). Reports how often one model is classed position-found and stop-type
under the rule as coded in `analysis` and under alternative settings of the test level and the
equivalence band (evaluated on the same draws), and how often E0's spread point estimate is >= 0.2
at some K. Shapes run in parallel processes.
"""

import argparse
from concurrent.futures import ProcessPoolExecutor
import json
import sys
import time
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from clickmodels import analysis, choice  # noqa: E402
from clickmodels.simulate import m2_rows  # noqa: E402

SHAPES = {  # beta for cells 1, 2, 3, 4, 5, 6-10, 11-15, 16-20 (log-odds, beta_1 = 0)
    "flat": [0, 0, 0, 0, 0, 0, 0, 0],
    "mild_primacy": [0, -0.1, -0.15, -0.2, -0.25, -0.3, -0.35, -0.4],
    "moderate_primacy": [0, -0.25, -0.4, -0.5, -0.6, -0.7, -0.8, -0.9],
    "steep_primacy": [0, -0.5, -0.9, -1.2, -1.4, -1.6, -1.8, -2.0],
    "dip_2_to_4": [0, -0.4, -0.6, -0.4, 0, 0, 0, 0],
}


SETTINGS = [(0.025, (0.45, 0.55)), (0.025, (0.40, 0.60)), (0.05 / 6, (0.40, 0.60)),
            (0.05 / 6, (0.45, 0.55))]  # the first was drafted first; the third is the one adopted  # (test level per K and model, equivalence band)


def classify(ks, alpha, band):
    found = any(k["identified"] and k["p"] < alpha and k["spread"] >= analysis.SPREAD_MIN for k in ks)
    stop = all(k["identified"] and k["p"] >= alpha and band[0] <= k["lo"] and k["hi"] <= band[1] for k in ks)
    return found, stop


def one_shape(name, beta, reps, queries):
    raw = []
    for r in range(reps):
        df = m2_rows(np.array(beta, float), 30.0, queries, seed=1000 + r)
        ks, m = [], {"by_K": {}}
        for K in (5, 20):
            d = df[df["K"] == K]
            data = analysis.choice_data(d)
            f = choice.fit(data)
            k = {**analysis.identification(data), "spread": choice.spread(f.beta),
                 "position_lrt": analysis.position_lrt(data), "capable_split": analysis.capable_split(d, 200, r)}
            m["by_K"][K] = k
            ks.append({"identified": k["identified"], "spread": k["spread"], "p": k["position_lrt"]["p"],
                       "lo": k["capable_split"]["earlier_share_lo"], "hi": k["capable_split"]["earlier_share_hi"]})
        c = analysis.e0b_classify(m)
        raw.append((ks, bool(c["position_found_at_K"]), c["stop_type"]))
    res = {"beta": beta,
           "as_coded": {"position_found": sum(x[1] for x in raw) / reps, "stop_type": sum(x[2] for x in raw) / reps},
           "spread_ge_0.2_at_some_K": sum(any(k["spread"] >= analysis.SPREAD_MIN for k in x[0]) for x in raw) / reps,
           "settings": []}
    for alpha, band in SETTINGS:
        cls = [classify(x[0], alpha, band) for x in raw]
        res["settings"].append({"alpha": round(alpha, 5), "band": band,
                                "position_found": sum(c[0] for c in cls) / reps,
                                "stop_type": sum(c[1] for c in cls) / reps})
    return name, res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--reps", type=int, default=200)
    ap.add_argument("--queries", type=int, default=100)
    ap.add_argument("--jobs", type=int, default=4)
    ap.add_argument("--out", default="data/e0b_decision_check.json")
    args = ap.parse_args()
    t0 = time.time()
    out = {"note": "SYNTHETIC agents: a check of the decision rule, not a result",
           "reps": args.reps, "queries": args.queries, "u": 30.0, "bootstrap_B": 200, "shapes": {}}
    with ProcessPoolExecutor(max_workers=args.jobs) as ex:
        futs = [ex.submit(one_shape, n, b, args.reps, args.queries) for n, b in SHAPES.items()]
        for f in futs:
            name, res = f.result()
            out["shapes"][name] = res
            print(name, json.dumps(res), flush=True)
    out["seconds"] = round(time.time() - t0, 1)
    Path(args.out).write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
