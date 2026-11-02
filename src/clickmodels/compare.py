"""Comparison models and the held-out log-likelihood comparison (PREREGISTRATION.md, "Choice model":
"relevance-only (all beta = 0), PBM (examination theta_k x relevance), cascade; compared by held-out
log-likelihood on a seeded 20% query hold-out").

Every model here is a distribution over the K listed tools of a trial, so their log-likelihoods on
the same chosen-outcome trials are comparable. Made exact (before E0's first call):

- **position logit** (the main model, `choice.fit`): P(j) proportional to exp(u_g 1[j capable] +
  beta_cell(j)).
- **relevance-only**: the same with every beta = 0.
- **PBM**: each tool is examined independently with probability theta_cell(j) and, if examined,
  chosen with probability alpha (alpha_cap_g for capable tools, alpha_dis_g for distractors, per
  utility group g). The agent makes exactly one choice, so the PBM is conditioned on exactly one
  click: with q_j = theta_cell(j) alpha_j, P(j) proportional to q_j / (1 - q_j). (A PBM simply
  renormalised over the list, P(j) proportional to theta alpha, *is* the position logit with beta =
  log theta, so it is not a separate comparison.) theta and alpha are in (0, 1); only their product
  is identified up to scale, so theta is reported relative to theta at position 1.
- **cascade**: the agent reads top-down and takes tool j with probability alpha_j (alpha_cap_g or
  alpha_dis_g), else moves on; no position parameters. Conditioned on choosing a listed tool:
  P(j) = alpha_j prod_{i<j} (1 - alpha_i) / (1 - prod_i (1 - alpha_i)).

Hold-out: queries are ranked by SHA-256(master seed, "holdout", query id) and the first
round(0.2 n) are held out; every model is fitted on the other queries' trials and scored on the
held-out ones. Higher held-out log-likelihood wins.
"""

from __future__ import annotations

import hashlib

import numpy as np
from scipy.optimize import minimize
from scipy.special import expit, log_expit, logsumexp

from . import choice
from .lists import MASTER_SEED

HOLDOUT_FRACTION = 0.2
MODELS = ("relevance_only", "position_logit", "pbm", "cascade")
_EPS = 1e-12


def holdout_queries(query_ids, fraction: float = HOLDOUT_FRACTION, master_seed: int = MASTER_SEED) -> set:
    """The seeded hold-out: the round(fraction * n) unique queries with the smallest hash."""
    qs = sorted(set(map(str, query_ids)))
    key = lambda q: hashlib.sha256(f"{master_seed}/holdout/{q}".encode()).hexdigest()  # noqa: E731
    return set(sorted(qs, key=key)[: int(round(fraction * len(qs)))])


def split(data: choice.ChoiceData, fraction: float = HOLDOUT_FRACTION, master_seed: int = MASTER_SEED):
    """(train, test) ChoiceData split by query."""
    held = holdout_queries(data.query, fraction, master_seed)
    test = np.array([str(q) in held for q in data.query])
    return data.subset(np.flatnonzero(~test)), data.subset(np.flatnonzero(test))


# ---------------------------------------------------------------- per-trial log-probabilities


def _mask(data):
    return data.cells < 0


def _alpha_logits(data, a_cap, a_dis):
    """(n, Kmax) logit of each slot's alpha."""
    return np.where(data.capable, a_cap[data.group][:, None], a_dis[data.group][:, None])


def pbm_logp(data: choice.ChoiceData, t: np.ndarray, a_cap: np.ndarray, a_dis: np.ndarray) -> np.ndarray:
    """Per-trial log P(chosen) under the one-click PBM. `t` holds logit(theta) per cell; `a_*` hold
    logit(alpha) per group."""
    pad = _mask(data)
    cells = np.where(pad, 0, data.cells)
    log_q = log_expit(t[cells]) + log_expit(_alpha_logits(data, a_cap, a_dis))
    log_q = np.minimum(log_q, np.log1p(-_EPS))
    v = log_q - np.log1p(-np.exp(log_q))  # log odds
    v = np.where(pad, -np.inf, v)
    rows = np.arange(len(data.chosen))
    return v[rows, data.chosen] - logsumexp(v, axis=1)


def cascade_logp(data: choice.ChoiceData, a_cap: np.ndarray, a_dis: np.ndarray) -> np.ndarray:
    """Per-trial log P(chosen) under the cascade conditioned on a choice in the list."""
    pad = _mask(data)
    x = _alpha_logits(data, a_cap, a_dis)
    log_a = log_expit(x)
    log_1ma = np.where(pad, 0.0, log_expit(-x))  # log(1 - alpha); padding contributes nothing
    before = np.cumsum(log_1ma, axis=1) - log_1ma  # sum over i < j
    rows = np.arange(len(data.chosen))
    total = np.minimum(log_1ma.sum(axis=1), np.log1p(-_EPS))
    return log_a[rows, data.chosen] + before[rows, data.chosen] - np.log1p(-np.exp(total))


def logit_logp(data: choice.ChoiceData, beta: np.ndarray, u: dict) -> np.ndarray:
    uu = np.array([u[g] for g in data.groups])
    v = choice._utilities(data, beta, uu)
    rows = np.arange(len(data.chosen))
    return v[rows, data.chosen] - logsumexp(v, axis=1)


# ---------------------------------------------------------------- fitting


def _minimise(f, x0):
    res = minimize(f, x0, method="L-BFGS-B", options={"maxiter": 5000, "ftol": 1e-12, "gtol": 1e-7})
    return res.x, bool(res.success)


def fit_pbm(data: choice.ChoiceData, x0: np.ndarray | None = None) -> dict:
    nc, ng = data.n_cells, len(data.groups)
    unpack = lambda x: (x[:nc], x[nc:nc + ng], x[nc + ng:])  # noqa: E731
    if x0 is None:  # theta = 0.9 everywhere, alpha_cap = 0.5, alpha_dis = 0.1
        x0 = np.concatenate([np.full(nc, 2.2), np.zeros(ng), np.full(ng, -2.2)])
    x, ok = _minimise(lambda x: -pbm_logp(data, *unpack(x)).sum(), x0)
    t, ac, ad = unpack(x)
    theta = expit(t)
    return {"params": x, "converged": ok, "loglik": float(pbm_logp(data, t, ac, ad).sum()),
            "theta_rel": (theta / theta[0]).tolist(),
            "alpha_cap": dict(zip(data.groups, expit(ac).tolist())),
            "alpha_dis": dict(zip(data.groups, expit(ad).tolist()))}


def fit_cascade(data: choice.ChoiceData) -> dict:
    ng = len(data.groups)
    unpack = lambda x: (x[:ng], x[ng:])  # noqa: E731
    x0 = np.concatenate([np.zeros(ng), np.full(ng, -2.2)])
    x, ok = _minimise(lambda x: -cascade_logp(data, *unpack(x)).sum(), x0)
    ac, ad = unpack(x)
    return {"params": x, "converged": ok, "loglik": float(cascade_logp(data, ac, ad).sum()),
            "alpha_cap": dict(zip(data.groups, expit(ac).tolist())),
            "alpha_dis": dict(zip(data.groups, expit(ad).tolist()))}


def _check_groups(train, test):
    unseen = set(test.groups[g] for g in np.unique(test.group)) - set(
        train.groups[g] for g in np.unique(train.group))
    if unseen:
        raise ValueError(f"held-out trials in groups absent from training: {sorted(unseen)}")


def _regroup(test: choice.ChoiceData, train: choice.ChoiceData) -> choice.ChoiceData:
    """`test` with its group indices mapped to `train`'s group order."""
    index = {g: i for i, g in enumerate(train.groups)}
    group = np.array([index[test.groups[g]] for g in test.group], dtype=int)
    return choice.ChoiceData(test.cells, test.capable, test.chosen, group, train.groups, test.query,
                             max(test.n_cells, train.n_cells))


def heldout_comparison(data: choice.ChoiceData, fraction: float = HOLDOUT_FRACTION,
                       master_seed: int = MASTER_SEED) -> dict:
    """Fit all four models on the training queries and score them on the held-out ones."""
    train, test = split(data, fraction, master_seed)
    if len(test.chosen) == 0 or len(train.chosen) == 0:
        raise ValueError("hold-out leaves an empty train or test set")
    _check_groups(train, test)
    test = _regroup(test, train)
    if test.n_cells > train.n_cells:
        raise ValueError("held-out trials have positions beyond the training lists")
    out = {"n_train": int(len(train.chosen)), "n_test": int(len(test.chosen)),
           "n_test_queries": int(len(np.unique(test.query))), "models": {}}

    rel = choice.fit(train, fixed_beta=np.zeros(train.n_cells))
    pos = choice.fit(train)
    pbm = fit_pbm(train)
    cas = fit_cascade(train)
    ng = len(train.groups)
    nc = train.n_cells
    scores = {
        "relevance_only": (rel.loglik, logit_logp(test, rel.beta, rel.u), rel.converged, {}),
        "position_logit": (pos.loglik, logit_logp(test, pos.beta, pos.u), pos.converged,
                           {"beta": pos.beta.round(4).tolist()}),
        "pbm": (pbm["loglik"], pbm_logp(test, pbm["params"][:nc], pbm["params"][nc:nc + ng],
                                        pbm["params"][nc + ng:]), pbm["converged"],
                {"theta_rel": np.round(pbm["theta_rel"], 4).tolist()}),
        "cascade": (cas["loglik"], cascade_logp(test, cas["params"][:ng], cas["params"][ng:]),
                    cas["converged"], {}),
    }
    for name, (train_ll, lp, ok, extra) in scores.items():
        out["models"][name] = {"train_loglik": round(float(train_ll), 4),
                               "heldout_loglik": round(float(lp.sum()), 4),
                               "heldout_loglik_per_trial": round(float(lp.mean()), 5),
                               "converged": ok, **extra}
    ll = {k: v["heldout_loglik"] for k, v in out["models"].items()}
    out["best"] = max(ll, key=ll.get)
    out["position_beats_relevance"] = bool(ll["position_logit"] > ll["relevance_only"])
    return out
