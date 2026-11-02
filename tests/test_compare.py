import numpy as np
import pandas as pd
import pytest

from clickmodels import choice, compare
from clickmodels.simulate import pilot_design


def design(n=300, seed=0):
    d = pilot_design(n, seed=seed)[["query_id", "K", "capable_positions"]]
    return d.assign(chosen_position=1, group="g")


def slot_probs(data, logp_fn):
    """(n, Kmax) probabilities of each slot under `logp_fn(data) -> per-trial log P(chosen)`."""
    kmax = data.cells.shape[1]
    out = np.zeros((len(data.chosen), kmax))
    for j in range(kmax):
        ok = data.cells[:, j] >= 0
        d = data.subset(np.flatnonzero(ok))
        d.chosen = np.full(len(d.chosen), j)
        out[ok, j] = np.exp(logp_fn(d))
    return out


def sample(df, logp_fn, seed):
    data = choice.ChoiceData.from_frame(df)
    p = slot_probs(data, logp_fn)
    rng = np.random.default_rng(seed)
    chosen = [rng.choice(len(r), p=r / r.sum()) + 1 for r in p]
    return choice.ChoiceData.from_frame(df.assign(chosen_position=chosen))


PBM_T = np.log(np.array([0.95, 0.6, 0.45, 0.35, 0.3, 0.25, 0.2, 0.15]) / (1 - np.array([0.95, 0.6, 0.45, 0.35, 0.3, 0.25, 0.2, 0.15])))
CAS = (np.array([0.0]), np.array([-1.5]))  # alpha_cap = 0.5, alpha_dis ~ 0.18
BETA = np.array([0.0, -0.6, -1.0, -1.3, -1.5, -1.8, -2.0, -2.2])


@pytest.mark.parametrize("which", ["pbm", "cascade", "logit"])
def test_each_model_is_a_distribution_over_the_list(which):
    data = choice.ChoiceData.from_frame(design(20))
    fn = {"pbm": lambda d: compare.pbm_logp(d, PBM_T, np.array([1.0]), np.array([-2.0])),
          "cascade": lambda d: compare.cascade_logp(d, *CAS),
          "logit": lambda d: compare.logit_logp(d, BETA, {"g": 1.0})}[which]
    p = slot_probs(data, fn)
    np.testing.assert_allclose(p.sum(axis=1), 1.0, atol=1e-9)
    assert np.all(p[data.cells < 0] == 0)


def test_cascade_matches_hand_computation():
    df = pd.DataFrame({"query_id": ["q"], "K": [5], "capable_positions": [(3,)], "chosen_position": [3],
                       "group": ["g"]})
    data = choice.ChoiceData.from_frame(df)
    a, b = 0.6, 0.2  # alpha_cap, alpha_dis
    lp = compare.cascade_logp(data, np.array([np.log(a / (1 - a))]), np.array([np.log(b / (1 - b))]))
    stop_none = (1 - b) ** 4 * (1 - a)
    assert lp[0] == pytest.approx(np.log((1 - b) ** 2 * a / (1 - stop_none)))


def test_pbm_one_click_matches_hand_computation():
    df = pd.DataFrame({"query_id": ["q"], "K": [5], "capable_positions": [(2,)], "chosen_position": [2],
                       "group": ["g"]})
    data = choice.ChoiceData.from_frame(df)
    theta = np.array([0.9, 0.7, 0.5, 0.4, 0.3])
    a, b = 0.8, 0.1
    q = theta * np.array([b, a, b, b, b])
    odds = q / (1 - q)
    lp = compare.pbm_logp(data, np.log(theta / (1 - theta)), np.array([np.log(a / (1 - a))]),
                          np.array([np.log(b / (1 - b))]))
    assert lp[0] == pytest.approx(np.log(odds[1] / odds.sum()))


def test_holdout_is_seeded_twenty_percent_by_query():
    qs = [f"q{i}" for i in range(100)]
    held = compare.holdout_queries(qs)
    assert len(held) == 20 and held == compare.holdout_queries(list(reversed(qs)))
    assert held != compare.holdout_queries(qs, master_seed=1)
    data = choice.ChoiceData.from_frame(design(50))
    train, test = compare.split(data)
    assert not set(train.query) & set(test.query)
    assert len(set(test.query)) == 10 and len(train.chosen) + len(test.chosen) == len(data.chosen)


@pytest.mark.parametrize("truth,expected", [("logit", "position_logit"), ("cascade", "cascade"),
                                            ("flat", "relevance_only"), ("pbm", "pbm")])
def test_heldout_comparison_prefers_the_generating_model(truth, expected):
    df = design(400, seed=1)
    fn = {"logit": lambda d: compare.logit_logp(d, BETA * 1.5, {"g": 2.0}),
          "cascade": lambda d: compare.cascade_logp(d, *CAS),
          "pbm": lambda d: compare.pbm_logp(d, PBM_T, np.array([1.5]), np.array([-1.0])),
          "flat": lambda d: compare.logit_logp(d, np.zeros(8), {"g": 2.0})}[truth]
    data = sample(df, fn, seed=2)
    out = compare.heldout_comparison(data)
    ll = {k: v["heldout_loglik"] for k, v in out["models"].items()}
    assert out["n_test"] == round(0.2 * 400) * 13
    if truth == "flat":
        # nested models: relevance-only should not lose by more than noise to the richer ones
        assert ll["relevance_only"] >= ll["position_logit"] - 5
    else:
        # the one-click PBM nests the position logit in the limit theta * alpha -> 0, so it may tie it
        assert out["best"] == expected or (expected == "position_logit" and out["best"] == "pbm")
        assert ll[expected] > ll["relevance_only"] + 10
        rival = "cascade" if expected in ("position_logit", "pbm") else "position_logit"
        assert ll[expected] > ll[rival] + 5
    if truth == "logit":
        assert out["position_beats_relevance"]


def test_pbm_recovers_a_decreasing_examination_curve():
    df = design(400, seed=3)
    data = sample(df, lambda d: compare.pbm_logp(d, PBM_T, np.array([1.5]), np.array([-1.0])), seed=4)
    f = compare.fit_pbm(data)
    th = np.array(f["theta_rel"])
    assert th[0] == 1.0 and th[1] < 0.9 and th[4] < th[1]


def test_heldout_refuses_unseen_groups():
    df = design(30).copy()
    held = compare.holdout_queries(df["query_id"])
    df.loc[df["query_id"].astype(str).isin(held), "group"] = "only_test"
    with pytest.raises(ValueError, match="absent from training"):
        compare.heldout_comparison(choice.ChoiceData.from_frame(df))
