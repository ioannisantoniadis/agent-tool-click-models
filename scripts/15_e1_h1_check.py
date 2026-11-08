"""Error rates of the restated H1 rule for E1 on two-capable lists, on synthetic agents (a design
check; synthetic, not a result).

    uv run python scripts/15_e1_h1_check.py --reps 200 --out data/e1_h1_check.json

For each synthetic agent (a position curve per family), draws `--reps` data sets of E1's size and
shape (100 queries per family, two families, both K; the hard tier twice per cell, the 50% tier once,
at 0.3 times the hard tier's curve; every choice between the two capable tools, as in E0 and E0b
where no model chose a near-miss) and applies `analysis.h1m2_core` and `h1m2_support` at several test
levels (evaluated on the same draws; the level in `analysis.H1_ALPHA` is the adopted one). Reports how
often one model supports H1, how often its hard-tier K = 5 and K = 20 cells pass, and how often it
meets the stop rule's `beats_flat` in any cell. No bootstrap enters the decision, so none is run.
"""

import argparse
from concurrent.futures import ProcessPoolExecutor
import json
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from clickmodels import analysis  # noqa: E402
from clickmodels.simulate import e1m2_rows  # noqa: E402

FLAT = [0, 0, 0, 0, 0, 0, 0, 0]
MILD = [0, -0.1, -0.15, -0.2, -0.25, -0.3, -0.35, -0.4]
MODERATE = [0, -0.25, -0.4, -0.5, -0.6, -0.7, -0.8, -0.9]
STEEP = [0, -0.5, -0.9, -1.2, -1.4, -1.6, -1.8, -2.0]
AGENTS = {  # (curve in family c3, curve in family c10), beta for cells 1-5, 6-10, 11-15, 16-20
    "flat": (FLAT, FLAT),
    "mild_same": (MILD, MILD),
    "moderate_same": (MODERATE, MODERATE),
    "steep_same": (STEEP, STEEP),
    "moderate_vs_flat": (MODERATE, FLAT),
    "primacy_vs_recency": (MODERATE, [-x for x in MODERATE]),
}
LEVELS = [0.05 / 4, 0.05 / 8]  # per model and K (2 models x 2 K); per model, K and tier (x 2 tiers)


def one_agent(name, curves, reps, queries, fifty_scale):
    raw = []
    for r in range(reps):
        parts = []
        for fam, beta, s in (("c3", curves[0], 1), ("c10", curves[1], 2)):
            beta = np.array(beta, float)
            parts.append(e1m2_rows(beta, 30.0, queries, fam, "hard", reps=2, seed=10_000 * s + r))
            parts.append(e1m2_rows(beta * fifty_scale, 30.0, queries, fam, "50", reps=1, seed=10_000 * s + 5_000 + r))
        df = pd.concat(parts, ignore_index=True)
        cells = {}
        for (K, tier), d in analysis.e1_primary(df).groupby(["K", "tier"]):
            c = analysis.h1m2_core(d, ("c3", "c10"), int(K))
            cells[(int(K), str(tier))] = {"p": c["position_lrt"]["p"], "identified": c["identified"],
                                          "mae": c["mae"], "mae_flat": c["mae_flat"]}
        raw.append(cells)
    res = {"curves": curves, "levels": []}
    for alpha in LEVELS:
        sup, hard_pass, beats = 0, {5: 0, 20: 0}, 0
        for cells in raw:
            dec = {}
            for key, c in cells.items():
                pos = c["identified"] and c["p"] < alpha
                dec[key] = {"positional": pos, "passes": pos and c["mae"] <= analysis.MAE_MAX and c["mae"] < c["mae_flat"],
                            "beats_flat": pos and c["mae"] < c["mae_flat"]}
            sup += analysis.h1m2_support(dec)["supports"]
            for K in (5, 20):
                hard_pass[K] += dec[(K, "hard")]["passes"]
            beats += any(v["beats_flat"] for v in dec.values())
        res["levels"].append({"alpha": round(alpha, 6), "supports_H1": sup / reps,
                              "hard_K5_passes": hard_pass[5] / reps, "hard_K20_passes": hard_pass[20] / reps,
                              "beats_flat_somewhere": beats / reps})
    maes = np.array([c[(K, "hard")]["mae"] for c in raw for K in (5, 20)])
    res["hard_mae_median"] = round(float(np.median(maes)), 4)
    return name, res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--reps", type=int, default=200)
    ap.add_argument("--queries", type=int, default=100)
    ap.add_argument("--fifty-scale", type=float, default=0.3)
    ap.add_argument("--jobs", type=int, default=4)
    ap.add_argument("--out", default="data/e1_h1_check.json")
    args = ap.parse_args()
    t0 = time.time()
    out = {"note": "SYNTHETIC agents: a check of the restated H1 rule, not a result", "reps": args.reps,
           "queries_per_family": args.queries, "u": 30.0, "fifty_tier_curve_scale": args.fifty_scale,
           "adopted_alpha": analysis.H1_ALPHA, "agents": {}}
    with ProcessPoolExecutor(max_workers=args.jobs) as ex:
        futs = [ex.submit(one_agent, n, c, args.reps, args.queries, args.fifty_scale) for n, c in AGENTS.items()]
        for f in futs:
            name, res = f.result()
            out["agents"][name] = res
            print(name, json.dumps(res["levels"]), res["hard_mae_median"], flush=True)
    out["seconds"] = round(time.time() - t0, 1)
    Path(args.out).write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
