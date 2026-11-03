"""Robustness fit: the conditional logit with query random intercepts on u (PREREGISTRATION.md,
"Choice model": "Robustness: query random intercepts on u").

Same model as `choice.py`, except that the capable tool's utility varies by query:
    v_j = (u_g + sigma * z_q) * 1[j capable] + beta[cell(p)],   z_q ~ N(0, 1), one z per query,
shared by all of a query's trials (whatever their group), so some queries are easier than others.
The likelihood integrates z_q out per query by Gauss-Hermite quadrature (`n_nodes` nodes of the
probabilists' rule, so the nodes are N(0, 1) points). sigma is fitted on the log scale, so it is
positive; sigma -> 0 recovers the fixed-utility logit.

Why it matters: the fixed-utility logit treats a query's trials as independent given u. If queries
differ in difficulty, that misstates how much the capable tool's share should move with position.
The robustness check asks whether beta (and so the spread) moves when that heterogeneity is modelled.
It decides nothing; it is reported beside the main fit. Only the point estimates are reported (a
query bootstrap of this fit is not preregistered and would cost B quadrature fits).
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
from numpy.polynomial.hermite_e import hermegauss
from scipy.optimize import minimize
from scipy.special import logsumexp

from . import choice

N_NODES = 20
LOG_SIGMA_START = np.log(0.5)
LOG_SIGMA_FLOOR = np.log(1e-4)  # sigma below this is reported as 0 in effect


@dataclass
class MixedFit:
    beta: np.ndarray  # (n_cells,), beta[0] == 0
    u: dict  # group label -> mean capable-tool utility
    sigma: float  # sd of the query intercept on u
    loglik: float  # marginal log-likelihood
    n: int
    n_queries: int
    converged: bool


def _unpack(theta, n_cells):
    beta = np.concatenate([[0.0], theta[: n_cells - 1]])
    u = theta[n_cells - 1 : -1]
    return beta, u, float(theta[-1])


def _negll_and_grad(theta, data: choice.ChoiceData, q_index: np.ndarray, n_q: int,
                    nodes: np.ndarray, logw: np.ndarray):
    n_cells, n_groups = data.n_cells, len(data.groups)
    beta, u, log_sigma = _unpack(theta, n_cells)
    sigma = np.exp(log_sigma)
    pad = data.cells < 0
    cells = np.where(pad, 0, data.cells)
    base = np.where(pad, -np.inf, beta[cells])  # (n, K)
    rows = np.arange(len(data.chosen))
    cap = data.capable.astype(float)
    # utilities at each node: (nodes, n, K)
    shift = u[data.group][None, :] + sigma * nodes[:, None]  # (nodes, n)
    v = base[None] + cap[None] * shift[:, :, None]
    lse = logsumexp(v, axis=2)  # (nodes, n)
    ll_t = v[:, rows, data.chosen] - lse  # (nodes, n), per-trial log-likelihood at each node
    # per query and node: sum of its trials' log-likelihoods
    ll_qk = np.zeros((len(nodes), n_q))
    for k in range(len(nodes)):
        ll_qk[k] = np.bincount(q_index, weights=ll_t[k], minlength=n_q)
    a = logw[:, None] + ll_qk  # (nodes, n_q)
    ll_q = logsumexp(a, axis=0)  # marginal log-likelihood per query
    post = np.exp(a - ll_q[None])  # posterior weight of each node for each query
    w_t = post[:, q_index]  # (nodes, n): each trial's weight on each node
    # d ll_t / d v_j = 1[j chosen] - p_j
    p = np.exp(v - lse[:, :, None])
    resid = -p
    resid[:, rows, data.chosen] += 1.0
    resid *= w_t[:, :, None]
    g_beta = np.bincount(np.broadcast_to(cells, resid.shape).ravel(), weights=resid.ravel(),
                         minlength=n_cells)
    r_cap = (resid * cap[None]).sum(axis=2)  # (nodes, n)
    g_u = np.bincount(data.group, weights=r_cap.sum(axis=0), minlength=n_groups)
    g_ls = float((r_cap * nodes[:, None]).sum()) * sigma
    grad = np.concatenate([g_beta[1:], g_u, [g_ls]])
    return -float(ll_q.sum()), -grad


def fit_random_intercept(data: choice.ChoiceData, n_nodes: int = N_NODES) -> MixedFit:
    """Maximum marginal likelihood fit of the random-intercept logit on chosen-outcome trials."""
    nodes, weights = hermegauss(n_nodes)
    logw = np.log(weights / weights.sum())
    queries, q_index = np.unique(data.query, return_inverse=True)
    n_groups = len(data.groups)
    # start from the fixed-utility fit, which is the sigma -> 0 limit
    f0 = choice.fit(data)
    x0 = np.concatenate([f0.beta[1:], [f0.u[g] for g in data.groups], [LOG_SIGMA_START]])
    bounds = [(None, None)] * (data.n_cells - 1 + n_groups) + [(LOG_SIGMA_FLOOR, np.log(20.0))]
    res = minimize(_negll_and_grad, x0, args=(data, q_index, len(queries), nodes, logw), jac=True,
                   method="L-BFGS-B", bounds=bounds,
                   options={"maxiter": 5000, "ftol": 1e-12, "gtol": 1e-7})
    beta, u, log_sigma = _unpack(res.x, data.n_cells)
    return MixedFit(beta, dict(zip(data.groups, u)), float(np.exp(log_sigma)), -float(res.fun),
                    len(data.chosen), len(queries), bool(res.success))


def robustness(data: choice.ChoiceData, n_nodes: int = N_NODES) -> dict:
    """The fixed-utility and random-intercept fits side by side, for the results files."""
    fixed = choice.fit(data)
    mixed = fit_random_intercept(data, n_nodes)
    labels = [choice.cell_label(c) for c in range(data.n_cells)]
    r = lambda x: round(float(x), 4)  # noqa: E731
    return {
        "beta_fixed": dict(zip(labels, map(r, fixed.beta))),
        "beta_random_intercept": dict(zip(labels, map(r, mixed.beta))),
        "spread_fixed": r(choice.spread(fixed.beta)),
        "spread_random_intercept": r(choice.spread(mixed.beta)),
        "u_fixed": {str(g): r(v) for g, v in fixed.u.items()},
        "u_random_intercept": {str(g): r(v) for g, v in mixed.u.items()},
        "sigma": r(mixed.sigma),
        "loglik_fixed": r(fixed.loglik), "loglik_random_intercept": r(mixed.loglik),
        "n_chosen": mixed.n, "n_queries": mixed.n_queries, "n_nodes": n_nodes,
        "converged": bool(fixed.converged and mixed.converged),
    }
