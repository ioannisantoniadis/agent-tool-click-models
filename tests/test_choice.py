import numpy as np
import pandas as pd
import pytest
from scipy.optimize import approx_fprime
from statsmodels.discrete.conditional_models import ConditionalLogit

from clickmodels import choice
from clickmodels.simulate import pilot_design, simulate

TRUE_BETA = np.array([0.0, -0.3, -0.6, -0.8, -0.9, -1.2, -1.4, -1.0])  # 1..5, 6-10, 11-15, 16-20
TRUE_U = {"K5": 1.5, "K20": 2.5}


@pytest.fixture(scope="module")
def pilot():
    df = simulate(TRUE_BETA, TRUE_U, pilot_design(400, seed=1), seed=2)
    return df, choice.ChoiceData.from_frame(df)


def test_cells():
    assert [choice.cell_of(p) for p in (1, 5, 6, 10, 11, 20)] == [0, 4, 5, 5, 6, 7]
    assert choice.n_cells(5) == 5 and choice.n_cells(10) == 6 and choice.n_cells(20) == 8
    assert choice.cell_label(5) == "6-10" and choice.cell_label(7) == "16-20"
    np.testing.assert_allclose(choice.cell_weights(20), [0.05] * 5 + [0.25] * 3)
    with pytest.raises(ValueError):
        choice.cell_of(0)


def test_gradient_matches_finite_differences(pilot):
    _, data = pilot
    theta = np.random.default_rng(0).normal(size=data.n_cells - 1 + len(data.groups))
    f = lambda t: choice._negll_and_grad(t, data, None, len(data.groups))[0]
    g = choice._negll_and_grad(theta, data, None, len(data.groups))[1]
    np.testing.assert_allclose(g, approx_fprime(theta, f, 1e-6), rtol=1e-4, atol=1e-3)


def test_recovers_parameters(pilot):
    _, data = pilot
    f = choice.fit(data)
    assert f.converged
    np.testing.assert_allclose(f.beta, TRUE_BETA, atol=0.25)
    assert f.u["K5"] == pytest.approx(1.5, abs=0.25)
    assert f.u["K20"] == pytest.approx(2.5, abs=0.25)


def test_matches_statsmodels_conditional_logit(pilot):
    df, data = pilot
    df = df.iloc[:1200]
    data = choice.ChoiceData.from_frame(df)
    ours = choice.fit(data)
    rows = []
    for t, (K, caps, g, ch) in enumerate(zip(df.K, df.capable_positions, df.group, df.chosen_position)):
        for p in range(1, K + 1):
            c = choice.cell_of(p)
            rows.append([t, int(p == ch), int(p in caps and g == "K5"), int(p in caps and g == "K20")]
                        + [int(c == k) for k in range(1, data.n_cells)])
    long = np.array(rows)
    sm = ConditionalLogit(long[:, 1], long[:, 2:].astype(float), groups=long[:, 0]).fit(disp=0)
    # same likelihood; ours is at least as high (statsmodels stops slightly early on the flat ridge)
    assert ours.loglik >= sm.llf - 1e-6
    assert ours.loglik == pytest.approx(sm.llf, abs=1e-3)
    np.testing.assert_allclose(sm.params[:2], [ours.u["K5"], ours.u["K20"]], atol=5e-3)
    np.testing.assert_allclose(sm.params[2:], ours.beta[1:], atol=5e-3)


def test_capable_share_sums_with_distractors():
    beta = TRUE_BETA
    total = 0.0
    for p in range(1, 21):
        v = np.array([beta[choice.cell_of(q)] for q in range(1, 21)])
        total += np.exp(v[p - 1]) / np.exp(v).sum()
    assert total == pytest.approx(1.0)
    # with u = 0, the capable tool's share is its position's share
    assert choice.capable_share(beta, 0.0, 5, 1) == pytest.approx(1 / np.exp(beta[:5]).sum())


def test_transfer_mae_small_for_same_curve_large_for_different():
    design = pilot_design(600, group_prefix="B", seed=3).query("K == 5")
    fit_a = choice.fit(choice.ChoiceData.from_frame(
        simulate(TRUE_BETA, {"AK5": 1.0}, pilot_design(600, "A", seed=4).query("K == 5"), seed=5)))
    for beta_b, small in [(TRUE_BETA, True), (np.array([0, 1.0, 1.5, 2.0, 2.5, 0, 0, 0]), False)]:
        df_b = simulate(beta_b, {"BK5": 0.5}, design, seed=6)
        observed = df_b.assign(hit=df_b.chosen_position == df_b.capable_positions.str[0]) \
            .groupby(df_b.capable_positions.str[0]).hit.mean().to_dict()
        mae = choice.transfer_mae(fit_a, choice.ChoiceData.from_frame(df_b), observed, K=5)
        assert (mae <= 0.05) == small, mae


def test_fixed_beta_only_fits_u(pilot):
    _, data = pilot
    f = choice.fit(data, fixed_beta=TRUE_BETA)
    np.testing.assert_array_equal(f.beta, TRUE_BETA)
    assert f.u["K5"] == pytest.approx(1.5, abs=0.2)


def test_spread_and_flatness():
    assert choice.spread(TRUE_BETA) == pytest.approx(0.9)
    lo = np.array([0, -0.5, -0.4, -0.3, -0.2])
    hi = np.array([0, 0.1, 0.2, 0.3, 0.4])
    assert not choice.non_flat(lo, hi)
    hi[3] = -0.01
    assert choice.non_flat(lo, hi)


def test_shuffled_accuracy():
    acc = {c: 0.5 for c in range(8)}
    acc[0] = 1.0
    assert choice.shuffled_accuracy(acc, 20) == pytest.approx(0.5 + 0.05 * 0.5)
    with pytest.raises(ValueError):
        choice.shuffled_accuracy({0: 1.0}, 5)


def test_bootstrap_interval_covers_truth(pilot):
    _, data = pilot
    est, lo, hi = choice.bootstrap(data, lambda f: f.beta, B=60, seed=7)
    assert np.all(lo <= est) and np.all(est <= hi)
    assert np.all(lo[1:5] - 0.15 <= TRUE_BETA[1:5]) and np.all(TRUE_BETA[1:5] <= hi[1:5] + 0.15)
    assert choice.non_flat(lo, hi)


def test_flat_agent_is_flat():
    df = simulate(np.zeros(8), {"K5": 1.0, "K20": 2.0}, pilot_design(150, seed=8), seed=9)
    est, lo, hi = choice.bootstrap(choice.ChoiceData.from_frame(df), lambda f: f.beta, B=60, seed=10)
    assert choice.spread(est) < 0.5


def test_rejects_bad_positions():
    df = pd.DataFrame({"query_id": ["q"], "K": [5], "capable_positions": [(6,)],
                       "chosen_position": [1], "group": ["g"]})
    with pytest.raises(ValueError):
        choice.ChoiceData.from_frame(df)
