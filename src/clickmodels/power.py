"""Power of the preregistered H1 transfer test for a given E1 size, on synthetic logit agents.

No API calls. A design check, not a result: it asks how often a curve that transfers *perfectly*
(both families share beta) passes MAE <= 0.05, and how often a curve that does not transfer fails it,
when each family has `n_queries` queries and each query shows its capable tool once in each of
positions 1-5 (the E1 placement design for one K and tier). The MAE is computed as preregistered
(PREREGISTRATION.md, "H1", step 1): fit beta and u on family A; on B fix beta and fit only u_B; MAE
between predicted and observed capable-tool shares at positions 1-5; the mean of both directions.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

from .choice import N_FRONT, ChoiceData, capable_share, fit, n_cells
from .simulate import simulate

MAE_THRESHOLD = 0.05


def _family(n_queries: int, K: int, beta, u: float, seed: int) -> tuple[ChoiceData, dict]:
    design = pd.DataFrame([(f"q{q}", K, (p,), "g") for q in range(n_queries) for p in range(1, N_FRONT + 1)],
                          columns=["query_id", "K", "capable_positions", "group"])
    df = simulate(beta, {"g": u}, design, seed=seed)
    df["hit"] = [c == caps[0] for c, caps in zip(df["chosen_position"], df["capable_positions"])]
    observed = df.groupby(df["capable_positions"].str[0])["hit"].mean().to_dict()
    return ChoiceData.from_frame(df), observed


def _one_way(data_a: ChoiceData, data_b: ChoiceData, observed_b: dict, K: int) -> float:
    beta_a = fit(data_a).beta
    beta_full = np.concatenate([beta_a, np.zeros(max(0, n_cells(K) - len(beta_a)))])
    u_b = fit(data_b, fixed_beta=beta_full).u["g"]
    return float(np.mean([abs(capable_share(beta_full, u_b, K, p) - observed_b[p])
                          for p in range(1, N_FRONT + 1)]))


def transfer_mae(n_queries: int, K: int, beta_a, beta_b, u_a: float, u_b: float, seed: int) -> float:
    """One simulated E1 (one model, K, tier): the two-direction H1 MAE."""
    rng = np.random.default_rng(seed)
    sa, sb = (int(x) for x in rng.integers(0, 2**63 - 1, 2))
    data_a, obs_a = _family(n_queries, K, beta_a, u_a, sa)
    data_b, obs_b = _family(n_queries, K, beta_b, u_b, sb)
    return 0.5 * (_one_way(data_a, data_b, obs_b, K) + _one_way(data_b, data_a, obs_a, K))


def pass_rate(n_queries: int, K: int, beta_a, beta_b, u_a: float, u_b: float, n_sims: int = 500,
              seed: int = 0) -> dict:
    """Share of simulated experiments with MAE <= 0.05, and the MAE's median and 90th percentile."""
    seeds = np.random.default_rng(seed).integers(0, 2**63 - 1, n_sims)
    maes = np.array([transfer_mae(n_queries, K, beta_a, beta_b, u_a, u_b, int(s)) for s in seeds])
    return {"n_queries": n_queries, "K": K, "pass_rate": float(np.mean(maes <= MAE_THRESHOLD)),
            "mae_median": float(np.median(maes)), "mae_p90": float(np.percentile(maes, 90)),
            "n_sims": n_sims}


def shuffled_accuracy_of(beta, u: float, K: int) -> float:
    """Expected accuracy under uniform placement, for choosing a scenario's u."""
    full = np.concatenate([np.asarray(beta, float), np.zeros(max(0, n_cells(K) - len(beta)))])
    return float(np.mean([capable_share(full, u, K, p) for p in range(1, K + 1)]))
