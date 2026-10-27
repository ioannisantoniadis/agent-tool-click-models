"""Synthetic logit agents, for tests and dry runs. No API calls."""

from __future__ import annotations

import numpy as np
import pandas as pd

from .choice import cell_of


def simulate(beta, u: dict, design: pd.DataFrame, seed: int = 0) -> pd.DataFrame:
    """Draw a choice for each design row from the conditional logit.

    `design` has columns query_id, K, capable_positions, group; `u` maps group -> utility.
    Returns a copy with chosen_position added."""
    beta = np.asarray(beta, float)
    rng = np.random.default_rng(seed)
    chosen = []
    for K, caps, g in zip(design["K"], design["capable_positions"], design["group"]):
        v = np.array([beta[cell_of(p)] for p in range(1, K + 1)])
        for p in caps:
            v[p - 1] += u[g]
        prob = np.exp(v - v.max())
        prob /= prob.sum()
        chosen.append(int(rng.choice(K, p=prob)) + 1)
    out = design.copy()
    out["chosen_position"] = chosen
    return out


def pilot_design(n_queries: int, group_prefix: str = "", seed: int = 0) -> pd.DataFrame:
    """The E0 placement design: each query with its single capable tool at positions 1-5 for K = 5,
    and at positions 1-5 plus one random position in each bin 6-10, 11-15, 16-20 for K = 20."""
    rng = np.random.default_rng(seed)
    rows = []
    for q in range(n_queries):
        for p in range(1, 6):
            rows.append((f"q{q}", 5, (p,), f"{group_prefix}K5"))
        for p in list(range(1, 6)) + [int(rng.integers(lo, lo + 5)) for lo in (6, 11, 16)]:
            rows.append((f"q{q}", 20, (p,), f"{group_prefix}K20"))
    return pd.DataFrame(rows, columns=["query_id", "K", "capable_positions", "group"])
