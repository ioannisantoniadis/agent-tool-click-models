"""Power of the preregistered H1 transfer test at E1's size, on synthetic logit agents (no API calls).

    uv run python scripts/07_power_h1.py [--n-sims 300] [--out data/power_h1.json]

A design check, not a result: every number comes from simulated agents with known curves. For each
scenario it reports how often a perfectly transferring curve passes MAE <= 0.05 (should be high) and
how often a curve that does not transfer passes (should be low), at 100 queries per family (what
BiasBusters gives E1) and at 250 (what docs/paper.md planned). Scenario curves are fixed below before
running; u is set so the shuffled-list accuracy hits the target.
"""

import argparse
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
from scipy.optimize import brentq

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from clickmodels import power  # noqa: E402

# positions 1-5, then bins 6-10, 11-15, 16-20 (used only for K = 20)
CURVE = np.array([0.0, -0.3, -0.5, -0.6, -0.7, -0.8, -0.9, -1.0])  # spread 0.7 over 1-5
CURVES_B = {
    "same": CURVE,  # perfect transfer
    "steeper": CURVE * 2,  # family B's curve twice as steep: should fail
}
U_SHIFT_B = 0.3  # family B's capable tool is a little easier; transfer allows a different u
ACCURACIES = (0.5, 0.8)
N_QUERIES = (100, 250)
KS = (5, 20)


def u_for(acc: float, K: int) -> float:
    return brentq(lambda u: power.shuffled_accuracy_of(CURVE[: 5 if K == 5 else 8], u, K) - acc, -10, 20)


def scenario(args):
    n, K, acc, name, n_sims, seed = args
    beta_a = CURVE[: 5 if K == 5 else 8]
    beta_b = CURVES_B[name][: len(beta_a)]
    u_a = u_for(acc, K)
    r = power.pass_rate(n, K, beta_a, beta_b, u_a, u_a + U_SHIFT_B, n_sims=n_sims, seed=seed)
    r.update({"accuracy_A": acc, "u_A": round(u_a, 4), "curve_B": name})
    return r


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--n-sims", type=int, default=300)
    ap.add_argument("--seed", type=int, default=20261031)
    ap.add_argument("--out", default="data/power_h1.json")
    args = ap.parse_args()
    jobs = [(n, K, acc, name, args.n_sims, args.seed + i)
            for i, (n, K, acc, name) in enumerate((n, K, acc, name) for n in N_QUERIES for K in KS
                                                   for acc in ACCURACIES for name in CURVES_B)]
    with ProcessPoolExecutor() as ex:
        rows = list(ex.map(scenario, jobs))
    out = {"note": "SIMULATION on synthetic logit agents; a design check, not an experimental result",
           "curve_A": CURVE.tolist(), "curves_B": {k: v.tolist() for k, v in CURVES_B.items()},
           "u_shift_B": U_SHIFT_B, "threshold": power.MAE_THRESHOLD, "seed": args.seed, "scenarios": rows}
    Path(args.out).write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")
    for r in rows:
        print(f"n={r['n_queries']:>3} K={r['K']:>2} acc={r['accuracy_A']} B={r['curve_B']:<7} "
              f"pass={r['pass_rate']:.3f} MAE median={r['mae_median']:.4f} p90={r['mae_p90']:.4f}")


if __name__ == "__main__":
    main()
