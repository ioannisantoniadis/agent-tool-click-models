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


def parsed_rows(beta, u: float, design: pd.DataFrame, family: str = "f", tier: str = "hard",
                p_no_call: float = 0.0, seed: int = 0) -> pd.DataFrame:
    """Synthetic parsed trial records in the shape `scripts/06_parse.py` writes, for testing the
    analyses. `design` has query_id, K, capable_positions (one position each); a share `p_no_call`
    of trials becomes no_call; the rest choose from the conditional logit."""
    from .choice import cell_label

    d = design.assign(group="g")
    sim = simulate(beta, {"g": u}, d, seed=seed)
    rng = np.random.default_rng([seed, 1])
    no_call = rng.random(len(sim)) < p_no_call
    rows = []
    for i, (q, K, caps, ch) in enumerate(zip(sim["query_id"], sim["K"], sim["capable_positions"],
                                             sim["chosen_position"])):
        chosen = not no_call[i]
        rows.append({"trial_id": f"{family}/{q}/K{K}/{tier}/{i}", "query_id": f"{family}/{q}",
                     "family": family, "K": int(K), "tier": tier, "cell": cell_label(cell_of(caps[0])),
                     "kind": "single", "capable_positions": list(caps),
                     "outcome": "chosen" if chosen else "no_call",
                     "chosen_position": int(ch) if chosen else None,
                     "correct": bool(chosen and ch in caps), "model_version": "synthetic"})
    return pd.DataFrame(rows)


def m2_rows(beta, u: float, n_queries: int, seed: int = 0, family: str = "c4") -> pd.DataFrame:
    """Synthetic parsed records in E0b's shape (two capable tools): tool A at positions 1-5 for
    K = 5, and 1-5 plus one random position per bin for K = 20; tool B at a random other position."""
    from .choice import cell_label

    rng = np.random.default_rng([seed, 2])
    design = pilot_design(n_queries, seed=seed)
    caps, pa = [], []
    for K, (a,) in zip(design["K"], design["capable_positions"]):
        b = int(rng.choice([p for p in range(1, K + 1) if p != a]))
        caps.append((a, b))
        pa.append(a)
    design = design.assign(capable_positions=caps)[["query_id", "K", "capable_positions"]]
    df = parsed_rows(beta, u, design, family=family, seed=seed)
    return df.assign(kind="m2", position_a=pa, cell=[cell_label(cell_of(p)) for p in pa],
                     capable_positions=df["capable_positions"].map(lambda c: tuple(sorted(c))))


def e1m2_rows(beta, u: float, n_queries: int, family: str, tier: str = "hard", reps: int = 1,
              seed: int = 0, Ks=(5, 20)) -> pd.DataFrame:
    """Synthetic parsed records in the shape of E1's two-capable design (PREREGISTRATION.md,
    Deviations, 2026-11-08): per query, K and cell, `reps` trials with tool A in the cell (a random
    position within a bin) and tool B at a random other position; default temperature."""
    from .choice import cell_label, n_cells
    from .lists import cell_positions

    rng = np.random.default_rng([seed, 3])
    rows = []
    for q in range(n_queries):
        for K in Ks:
            for c in range(n_cells(K)):
                for _ in range(reps):
                    choices = [p for p in cell_positions(c) if p <= K]
                    a = int(rng.choice(choices))
                    b = int(rng.choice([p for p in range(1, K + 1) if p != a]))
                    rows.append((f"q{q}", K, (a, b), a))
    design = pd.DataFrame(rows, columns=["query_id", "K", "capable_positions", "position_a"])
    df = parsed_rows(beta, u, design[["query_id", "K", "capable_positions"]], family=family, tier=tier, seed=seed)
    pa = design["position_a"].to_numpy()
    return df.assign(kind="m2", position_a=pa, cell=[cell_label(cell_of(p)) for p in pa],
                     capable_positions=df["capable_positions"].map(lambda c: tuple(sorted(c))),
                     temperature=None, t0_of=None)
