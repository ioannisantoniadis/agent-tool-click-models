"""Conditional logit with position fixed effects, as preregistered (PREREGISTRATION.md, "Measures").

A trial shows K tools in order. Tool j at 1-based position p gets
    v_j = u_g * 1[j capable] + beta[cell(p)],    beta[cell(1)] = 0,
where cell(p) is p itself for p <= 5 and a bin of five positions beyond (6-10, 11-15, ...), and g is
the trial's utility group (model x family x K x tier). All distractors share utility 0. The chosen
tool is drawn with P(j) = exp(v_j) / sum_k exp(v_k). Trials without a choice of a listed tool (no
call, refusal, invalid, missing) are not passed in here; they are counted elsewhere.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd
from scipy.optimize import minimize
from scipy.special import logsumexp

N_FRONT = 5  # positions 1..5 get their own beta
BIN_WIDTH = 5  # positions beyond 5 are pooled in bins of this width


def cell_of(position: int) -> int:
    """0-based cell index of a 1-based position."""
    if position < 1:
        raise ValueError(f"position must be >= 1, got {position}")
    if position <= N_FRONT:
        return position - 1
    return N_FRONT + (position - N_FRONT - 1) // BIN_WIDTH


def n_cells(K: int) -> int:
    return cell_of(K) + 1


def cell_label(cell: int) -> str:
    if cell < N_FRONT:
        return str(cell + 1)
    lo = N_FRONT + (cell - N_FRONT) * BIN_WIDTH + 1
    return f"{lo}-{lo + BIN_WIDTH - 1}"


def cell_weights(K: int) -> np.ndarray:
    """Share of the K positions each cell covers (for position-weighted shuffled-list accuracy)."""
    w = np.zeros(n_cells(K))
    for p in range(1, K + 1):
        w[cell_of(p)] += 1
    return w / K


@dataclass
class ChoiceData:
    """Trials as padded arrays. Build with `from_frame`."""

    cells: np.ndarray  # (n, Kmax) int, cell of each slot; -1 for padding
    capable: np.ndarray  # (n, Kmax) bool
    chosen: np.ndarray  # (n,) int, 0-based slot of the chosen tool
    group: np.ndarray  # (n,) int, utility group index
    groups: list  # group labels, index -> label
    query: np.ndarray  # (n,) query ids, for clustered bootstrap
    n_cells: int

    @classmethod
    def from_frame(cls, df: pd.DataFrame, group_col: str = "group") -> "ChoiceData":
        """`df` needs columns K, capable_positions (iterable of 1-based positions), chosen_position
        (1-based), query_id, and `group_col`."""
        K = df["K"].to_numpy(int)
        kmax = int(K.max())
        n = len(df)
        cells = np.full((n, kmax), -1, dtype=int)
        capable = np.zeros((n, kmax), dtype=bool)
        for i, (k, caps) in enumerate(zip(K, df["capable_positions"])):
            cells[i, :k] = [cell_of(p) for p in range(1, k + 1)]
            for p in caps:
                if not 1 <= p <= k:
                    raise ValueError(f"capable position {p} outside list of {k}")
                capable[i, p - 1] = True
        chosen = df["chosen_position"].to_numpy(int) - 1
        if np.any(chosen < 0) or np.any(chosen >= K):
            raise ValueError("chosen_position outside the list")
        labels = list(pd.unique(df[group_col]))
        index = {g: j for j, g in enumerate(labels)}
        group = np.array([index[g] for g in df[group_col]])
        return cls(cells, capable, chosen, group, labels, df["query_id"].to_numpy(), n_cells(kmax))

    def subset(self, rows: np.ndarray) -> "ChoiceData":
        return ChoiceData(
            self.cells[rows], self.capable[rows], self.chosen[rows], self.group[rows],
            self.groups, self.query[rows], self.n_cells,
        )


@dataclass
class Fit:
    beta: np.ndarray  # (n_cells,), beta[0] == 0
    u: dict  # group label -> capable-tool utility
    loglik: float
    n: int
    converged: bool

    def beta_series(self) -> pd.Series:
        return pd.Series(self.beta, index=[cell_label(c) for c in range(len(self.beta))])


def _utilities(data: ChoiceData, beta: np.ndarray, u: np.ndarray) -> np.ndarray:
    pad = data.cells < 0
    v = beta[np.where(pad, 0, data.cells)] + data.capable * u[data.group][:, None]
    return np.where(pad, -np.inf, v)


def loglik(data: ChoiceData, beta: np.ndarray, u: np.ndarray) -> float:
    v = _utilities(data, beta, u)
    rows = np.arange(len(data.chosen))
    return float(np.sum(v[rows, data.chosen] - logsumexp(v, axis=1)))


def _negll_and_grad(theta, data: ChoiceData, fixed_beta, n_groups):
    if fixed_beta is None:
        beta = np.concatenate([[0.0], theta[: data.n_cells - 1]])
        u = theta[data.n_cells - 1 :]
    else:
        beta = fixed_beta
        u = theta
    v = _utilities(data, beta, u)
    lse = logsumexp(v, axis=1)
    p = np.exp(v - lse[:, None])  # (n, Kmax); 0 on padding
    rows = np.arange(len(data.chosen))
    ll = np.sum(v[rows, data.chosen] - lse)
    # d ll / d v_j = 1[j chosen] - p_j
    resid = -p
    resid[rows, data.chosen] += 1.0
    cells = np.where(data.cells < 0, 0, data.cells)
    g_beta = np.bincount(cells.ravel(), weights=resid.ravel(), minlength=data.n_cells)
    g_u = np.bincount(data.group, weights=(resid * data.capable).sum(axis=1), minlength=n_groups)
    grad = g_u if fixed_beta is not None else np.concatenate([g_beta[1:], g_u])
    return -ll, -grad


def fit(data: ChoiceData, fixed_beta: np.ndarray | None = None, ridge: float = 0.0) -> Fit:
    """Maximum-likelihood fit. With `fixed_beta`, only the group utilities are estimated (the H1
    transfer step). `ridge` adds an L2 penalty (0 by default, the preregistered estimator); it exists
    only to keep bootstrap resamples with a never-chosen cell finite and is reported if used."""
    n_groups = len(data.groups)
    if fixed_beta is not None:
        fixed_beta = np.asarray(fixed_beta, float)
        if len(fixed_beta) < data.n_cells:
            raise ValueError("fixed_beta has fewer cells than the data")
        fixed_beta = fixed_beta[: data.n_cells]
        x0 = np.zeros(n_groups)
    else:
        x0 = np.zeros(data.n_cells - 1 + n_groups)

    def objective(theta):
        f, g = _negll_and_grad(theta, data, fixed_beta, n_groups)
        return f + ridge * theta @ theta, g + 2 * ridge * theta

    res = minimize(objective, x0, jac=True, method="L-BFGS-B", options={"maxiter": 5000, "ftol": 1e-12, "gtol": 1e-8})
    if fixed_beta is None:
        beta = np.concatenate([[0.0], res.x[: data.n_cells - 1]])
        u = res.x[data.n_cells - 1 :]
    else:
        beta, u = fixed_beta, res.x
    return Fit(beta, dict(zip(data.groups, u)), loglik(data, beta, u), len(data.chosen), bool(res.success))


def capable_share(beta: np.ndarray, u: float, K: int, position: int) -> float:
    """Predicted probability that the single capable tool at `position` is chosen in a list of K."""
    v = np.array([beta[cell_of(p)] for p in range(1, K + 1)])
    v[position - 1] += u
    return float(np.exp(v[position - 1] - logsumexp(v)))


def spread(beta: np.ndarray) -> float:
    """max - min of beta over positions 1..5."""
    front = beta[:N_FRONT]
    return float(front.max() - front.min())


def shuffled_accuracy(cell_accuracy: dict, K: int) -> float:
    """Position-weighted mean of per-cell accuracy = accuracy under uniform random placement.
    `cell_accuracy` maps 0-based cell index to observed accuracy; every cell of K must be present."""
    w = cell_weights(K)
    missing = [c for c in range(len(w)) if c not in cell_accuracy]
    if missing:
        raise ValueError(f"no accuracy for cells {missing}")
    return float(sum(w[c] * cell_accuracy[c] for c in range(len(w))))


def bootstrap(data: ChoiceData, stat, B: int = 2000, seed: int = 0, ridge: float = 0.0):
    """Query-clustered percentile bootstrap. `stat(fit) -> array-like`. Returns (estimate, lo, hi)
    with 95% percentile bounds."""
    est = np.asarray(stat(fit(data, ridge=ridge)), float)
    rng = np.random.default_rng(seed)
    queries, inverse = np.unique(data.query, return_inverse=True)
    rows_of = [np.flatnonzero(inverse == q) for q in range(len(queries))]
    draws = []
    for _ in range(B):
        pick = rng.integers(0, len(queries), len(queries))
        rows = np.concatenate([rows_of[q] for q in pick])
        draws.append(np.asarray(stat(fit(data.subset(rows), ridge=ridge)), float))
    draws = np.array(draws)
    return est, np.percentile(draws, 2.5, axis=0), np.percentile(draws, 97.5, axis=0)


def non_flat(lo: np.ndarray, hi: np.ndarray) -> bool:
    """Preregistered flatness rule: non-flat if any of beta_2..beta_5 has an interval excluding 0.
    `lo`, `hi` are bootstrap bounds for the full beta vector (beta_1 first)."""
    lo, hi = np.asarray(lo)[1:N_FRONT], np.asarray(hi)[1:N_FRONT]
    return bool(np.any((lo > 0) | (hi < 0)))


def transfer_mae(fit_a: Fit, data_b: ChoiceData, observed_b: dict, K: int) -> float:
    """H1 step 1, one direction: fix beta from family A, fit u on family B's trials of one K and
    tier (data_b must hold exactly one group), and return the MAE between predicted and observed
    capable-tool shares at positions 1..5. `observed_b` maps 1-based position -> observed share."""
    if len(data_b.groups) != 1:
        raise ValueError("data_b must hold one utility group")
    fb = fit(data_b, fixed_beta=fit_a.beta)
    u_b = next(iter(fb.u.values()))
    errors = [abs(capable_share(fit_a.beta, u_b, K, p) - observed_b[p]) for p in range(1, N_FRONT + 1)]
    return float(np.mean(errors))
