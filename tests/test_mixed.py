import numpy as np
import pandas as pd
import pytest
from numpy.polynomial.hermite_e import hermegauss
from scipy.optimize import approx_fprime
from scipy.special import logsumexp

from clickmodels import choice, mixed
from clickmodels.simulate import pilot_design

TRUE_BETA = np.array([0.0, -0.4, -0.7, -0.9, -1.0, -1.3, -1.5, -1.2])
TRUE_U = {"K5": 1.2, "K20": 2.2}


def simulate_ri(beta, u, sigma, design, seed):
    """Choices from the logit with a N(0, sigma^2) intercept on u shared by each query's trials."""
    rng = np.random.default_rng(seed)
    z = {q: rng.normal() for q in design["query_id"].unique()}
    chosen = []
    for q, K, caps, g in zip(design["query_id"], design["K"], design["capable_positions"], design["group"]):
        v = np.array([beta[choice.cell_of(p)] for p in range(1, K + 1)])
        for p in caps:
            v[p - 1] += u[g] + sigma * z[q]
        prob = np.exp(v - logsumexp(v))
        chosen.append(int(rng.choice(K, p=prob)) + 1)
    return design.assign(chosen_position=chosen)


@pytest.fixture(scope="module")
def hetero():
    df = simulate_ri(TRUE_BETA, TRUE_U, 1.5, pilot_design(400, seed=3), seed=4)
    return choice.ChoiceData.from_frame(df)


@pytest.fixture(scope="module")
def homo():
    df = simulate_ri(TRUE_BETA, TRUE_U, 0.0, pilot_design(400, seed=5), seed=6)
    return choice.ChoiceData.from_frame(df)


def _args(data, n_nodes=8):
    nodes, w = hermegauss(n_nodes)
    q, qi = np.unique(data.query, return_inverse=True)
    return data, qi, len(q), nodes, np.log(w / w.sum())


def test_gradient_matches_finite_differences(hetero):
    data = hetero.subset(np.arange(600))
    args = _args(data)
    theta = np.random.default_rng(0).normal(scale=0.5, size=data.n_cells - 1 + len(data.groups) + 1)
    f = lambda t: mixed._negll_and_grad(t, *args)[0]
    g = mixed._negll_and_grad(theta, *args)[1]
    np.testing.assert_allclose(g, approx_fprime(theta, f, 1e-6), rtol=1e-4, atol=1e-3)


def test_matches_brute_force_integral():
    """Marginal likelihood of one query equals numerical integration over z on a fine grid."""
    df = simulate_ri(TRUE_BETA, TRUE_U, 1.0, pilot_design(1, seed=0), seed=1)
    data = choice.ChoiceData.from_frame(df)
    beta, u, sigma = TRUE_BETA[: data.n_cells], np.array([TRUE_U[g] for g in data.groups]), 1.0
    theta = np.concatenate([beta[1:], u, [np.log(sigma)]])
    nll, _ = mixed._negll_and_grad(theta, *_args(data, n_nodes=40))
    z = np.linspace(-8, 8, 4001)
    dens = np.exp(-z ** 2 / 2) / np.sqrt(2 * np.pi)
    lik = []
    for zz in z:
        lik.append(np.exp(choice.loglik(data, beta, u + sigma * zz)))
    integral = np.trapezoid(np.array(lik) * dens, z)
    assert -nll == pytest.approx(np.log(integral), abs=1e-6)


def test_recovers_sigma_and_beta(hetero):
    f = mixed.fit_random_intercept(hetero)
    assert f.converged
    assert f.sigma == pytest.approx(1.5, abs=0.3)
    np.testing.assert_allclose(f.beta[:5], TRUE_BETA[:5], atol=0.2)
    assert f.u["K5"] == pytest.approx(1.2, abs=0.3) and f.u["K20"] == pytest.approx(2.2, abs=0.3)


def test_beats_fixed_fit_under_heterogeneity(hetero):
    """With real query heterogeneity the marginal likelihood is clearly above the fixed fit's."""
    fixed = choice.fit(hetero)
    rand = mixed.fit_random_intercept(hetero)
    assert rand.loglik > fixed.loglik + 5


def test_no_heterogeneity_reduces_to_fixed_fit(homo):
    fixed = choice.fit(homo)
    rand = mixed.fit_random_intercept(homo)
    assert rand.sigma < 0.4
    np.testing.assert_allclose(rand.beta, fixed.beta, atol=0.05)
    assert rand.loglik >= fixed.loglik - 1e-6


def test_robustness_report(homo):
    r = mixed.robustness(homo, n_nodes=10)
    assert set(r["beta_fixed"]) == set(r["beta_random_intercept"]) == {
        choice.cell_label(c) for c in range(homo.n_cells)}
    assert r["beta_fixed"]["1"] == 0.0 and r["n_queries"] == 400 and r["converged"]
