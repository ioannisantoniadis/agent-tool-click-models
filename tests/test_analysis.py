import numpy as np
import pandas as pd
import pytest

from clickmodels import analysis, choice, compare
from clickmodels.simulate import m2_rows, parsed_rows, pilot_design

STEEP = np.array([0.0, -0.5, -0.9, -1.2, -1.4, -1.6, -1.8, -2.0])
FLAT = np.zeros(8)
B = 40  # small for speed; the real analyses use B = 2000


def e0_frame(beta, u, n=100, seed=0, p_no_call=0.03, u20_extra=1.5):
    """E0-shaped synthetic records; the capable tool gets `u` at K = 5 and `u + u20_extra` at K = 20
    (a longer list needs a stronger tool for similar accuracy)."""
    design = pilot_design(n, seed=seed)[["query_id", "K", "capable_positions"]]
    return pd.concat([parsed_rows(beta, u + (K == 20) * u20_extra, design[design["K"] == K], family="c4",
                                  p_no_call=p_no_call, seed=seed + K) for K in (5, 20)], ignore_index=True)


def test_cell_and_shuffled_accuracy_count_no_calls_as_wrong():
    design = pd.DataFrame({"query_id": [f"q{i}" for i in range(5)], "K": 5,
                           "capable_positions": [(p,) for p in range(1, 6)]})
    df = parsed_rows(FLAT, 50.0, design)  # always picks the capable tool
    df.loc[0, ["outcome", "chosen_position", "correct"]] = ["no_call", None, False]
    cells = analysis.cell_accuracy(analysis.single_trials(df), 5)
    assert cells == {0: 0.0, 1: 1.0, 2: 1.0, 3: 1.0, 4: 1.0}
    assert analysis.shuffled_accuracy(df, 5) == pytest.approx(0.8)
    # missing trials leave the denominator
    df.loc[0, "outcome"] = "missing"
    assert 0 not in analysis.cell_accuracy(analysis.single_trials(df), 5)


def test_observed_shares_use_chosen_trials_only():
    design = pd.DataFrame({"query_id": ["q0", "q1", "q2"], "K": 5, "capable_positions": [(1,), (1,), (2,)]})
    df = parsed_rows(FLAT, 50.0, design)
    df.loc[1, ["outcome", "chosen_position", "correct"]] = ["no_call", None, False]
    assert analysis.observed_shares(df) == {1: 1.0, 2: 1.0}


def test_seed_is_fixed_and_distinct():
    assert analysis.analysis_seed("E0", "m", 5) == analysis.analysis_seed("E0", "m", 5)
    assert analysis.analysis_seed("E0", "m", 5) != analysis.analysis_seed("E0", "m", 20)


def test_joint_bootstrap_single_matches_choice_bootstrap_shape():
    df = e0_frame(STEEP, 2.0, n=60)
    data = analysis.choice_data(df[df["K"] == 5])
    est, lo, hi, nc = analysis.joint_bootstrap([data], lambda f: f[0].beta, B, seed=3)
    assert est.shape == lo.shape == (5,) and np.all(lo <= hi) and nc == 0
    np.testing.assert_allclose(est, choice.fit(data).beta)


def test_e0_proceed_for_a_positional_model_in_the_window():
    m = analysis.e0_model(e0_frame(STEEP, 1.5), "a", B=B)
    for K in (5, 20):
        assert analysis.in_window(m["by_K"][K]["shuffled_accuracy"])
        assert m["by_K"][K]["non_flat"]
    assert set(m["by_K"][20]["cell_accuracy"]) == {"1", "2", "3", "4", "5", "6-10", "11-15", "16-20"}
    ceiling = analysis.e0_model(e0_frame(STEEP, 9.0, seed=5, p_no_call=0.0), "b", B=B)
    res = analysis.e0_decision({"a": m, "b": ceiling, "c": ceiling}, expected=("a", "b", "c"))
    assert res["decision"] == "proceed" and res["proceed_models"] == ["a"]


def test_e0_stop_branch_when_all_at_ceiling_or_flat():
    ceiling = analysis.e0_model(e0_frame(STEEP, 9.0, p_no_call=0.0), "a", B=B)
    assert analysis.e0_classify(ceiling)["ceiling_all_cells"]
    flat = analysis.e0_model(e0_frame(FLAT, 1.5, n=300, seed=6, p_no_call=0.0), "b", B=B)
    c = analysis.e0_classify(flat)
    assert c["stop_type"] and not c["proceed_at_K"]
    res = analysis.e0_decision({"a": ceiling, "b": flat, "c": ceiling}, expected=("a", "b", "c"))
    assert res["decision"] == "stop_branch"


def test_e0_author_decides_at_floor_and_incomplete_without_a_model():
    floor = analysis.e0_model(e0_frame(STEEP, -4.0), "a", B=B)
    assert all(not k["in_window"] for k in floor["by_K"].values())
    res = analysis.e0_decision({"a": floor, "b": floor, "c": floor}, expected=("a", "b", "c"))
    assert res["decision"] in ("author_decides", "stop_branch")
    # a steep curve at the floor is not flat, so it is not a stop-type model
    if not analysis.e0_classify(floor)["stop_type"]:
        assert res["decision"] == "author_decides"
    assert analysis.e0_decision({"a": floor}, expected=("a", "b"))["decision"] == "incomplete"


def e1_frame(beta_a, beta_b, u, n=100, seed=0, tiers=(("hard", 0.0), ("50", 1.0))):
    rows = []
    for fam, beta, s in (("c3", beta_a, seed), ("c10", beta_b, seed + 10)):
        for tier, du in tiers:
            b = beta if tier == "hard" else beta * 0.2  # flatter curve at the 50% tier
            for K, positions in ((5, range(1, 6)), (20, [1, 2, 3, 4, 5, 8, 13, 18])):
                design = pd.DataFrame([(f"q{q}", K, (p,)) for q in range(n) for p in positions],
                                      columns=["query_id", "K", "capable_positions"])
                rows.append(parsed_rows(b, u + du + (K == 20) * 1.5, design, family=fam, tier=tier,
                                        seed=s + len(rows)))
    return pd.concat(rows, ignore_index=True)


def test_e1_transferring_curve_supports_h1_and_h1b():
    m = analysis.e1_model(e1_frame(STEEP, STEEP, 1.0, n=250), "m", ("c3", "c10"), B=B)
    cell = m["h1_cells"]["K5/hard"]
    assert cell["mae"] <= analysis.MAE_MAX and cell["pooled"]["non_flat"]
    assert set(cell["mae_by_direction"]) == {"c3->c10", "c10->c3"}
    assert m["h1"]["tier_used"] == "hard"
    assert m["h1b"]["delta"] > 0 and m["h1b"]["supports"]


def test_e1_non_transferring_curve_fails_h1():
    flipped = np.array([0.0, 0.6, 1.0, 1.3, 1.5, -1.0, -1.0, -1.0])
    m = analysis.e1_model(e1_frame(STEEP, flipped, 1.0, n=150), "m", ("c3", "c10"), B=B)
    window = [k for k, c in m["h1_cells"].items() if c["in_window_both"] and k.endswith("hard")]
    assert window and all(m["h1_cells"][k]["mae"] > analysis.MAE_MAX for k in window)
    assert not m["h1"]["supports"]


def test_h1_support_rules():
    cell = lambda w, p: {"in_window_both": w, "passes": p}  # noqa: E731
    assert analysis.h1_support({(5, "hard"): cell(True, True), (20, "hard"): cell(False, False)})["supports"]
    assert not analysis.h1_support({(5, "hard"): cell(True, True), (20, "hard"): cell(True, False)})["supports"]
    falls_back = analysis.h1_support({(5, "hard"): cell(False, False), (5, "50"): cell(True, True)})
    assert falls_back["tier_used"] == "50" and falls_back["supports"]
    untestable = analysis.h1_support({(5, "hard"): cell(False, False), (5, "50"): cell(False, True)})
    assert not untestable["testable"] and not untestable["supports"]


def test_e1_decision_counts():
    m = lambda h1, h1b: {"h1": {"supports": h1}, "h1b": {"supports": h1b}}  # noqa: E731
    exp = ("a", "b", "c")
    r = analysis.e1_decision({"a": m(True, True), "b": m(True, False), "c": m(False, False)}, exp)
    assert r["H1"] == "holds" and r["H1b"] == "refuted"
    r = analysis.e1_decision({"a": m(True, True), "b": m(False, True), "c": m(False, False)}, exp)
    assert r["H1"] == "refuted" and r["H1b"] == "holds"
    assert analysis.e1_decision({"a": m(True, True), "b": m(False, True), "c": m(False, False), "d": m(True, False)},
                                ("a", "b", "c", "d"))["H1"] == "holds"
    assert analysis.e1_decision({"a": m(True, True)}, exp)["H1"] == "incomplete"


def test_e0_reports_the_heldout_model_comparison():
    m = analysis.e0_model(e0_frame(STEEP, 1.5), "a", B=10)
    for K in (5, 20):
        mc = m["by_K"][K]["model_comparison"]
        assert set(mc["models"]) == set(compare.MODELS) and mc["position_beats_relevance"]
    assert "error" in analysis.model_comparison(analysis.choice_data(e0_frame(STEEP, 1.5, n=2)))


def test_e0_reports_the_random_intercept_robustness_fit():
    m = analysis.e0_model(e0_frame(STEEP, 1.5), "a", B=10)
    for K in (5, 20):
        ri = m["by_K"][K]["random_intercept"]
        assert ri["converged"] and ri["sigma"] >= 0
        assert ri["beta_random_intercept"]["1"] == 0.0
        assert ri["spread_fixed"] == pytest.approx(m["by_K"][K]["spread"], abs=1e-3)


def test_family_beta_difference_covers_zero_for_one_curve_and_detects_two():
    def data(beta, fam, seed):
        design = pd.DataFrame([(f"q{q}", 5, (p,)) for q in range(200) for p in range(1, 6)],
                              columns=["query_id", "K", "capable_positions"])
        return analysis.choice_data(parsed_rows(beta, 1.0, design, family=fam, seed=seed))

    same = analysis.family_beta_difference(data(STEEP, "a", 1), data(STEEP, "b", 2), B=B, seed=3)
    assert set(same["diff"]) == {"1", "2", "3", "4", "5"} and same["diff"]["1"] == 0.0
    assert all(same["diff_lo"][c] <= 0 <= same["diff_hi"][c] for c in "2345")
    twice = analysis.family_beta_difference(data(2 * STEEP, "a", 1), data(STEEP, "b", 2), B=B, seed=3)
    assert twice["diff_hi"]["5"] < 0 and twice["spread_diff"] > 0  # family a is steeper
    again = analysis.family_beta_difference(data(2 * STEEP, "a", 1), data(STEEP, "b", 2), B=B, seed=3)
    assert again == twice  # seeded


def test_e1_reports_the_family_beta_difference_beside_mae():
    m = analysis.e1_model(e1_frame(STEEP, STEEP, 1.0, n=60), "m", ("c3", "c10"), B=10)
    fbd = m["h1_cells"]["K5/hard"]["family_beta_difference"]
    assert fbd["families"] == "c3-c10" and set(fbd["diff"]) == {"1", "2", "3", "4", "5"}
    assert len(m["h1_cells"]["K20/hard"]["family_beta_difference"]["diff"]) == 8


def _label_check_file(tmp_path, **over):
    import json
    rep = {"dry_run": False, "queries": 3, "judged": 3, "stopped": None, "excluded_queries": ["q1"]}
    rep.update(over)
    p = tmp_path / "label_check.json"
    p.write_text(json.dumps(rep))
    return p


def test_label_check_exclusions_drop_whole_queries_and_are_counted(tmp_path):
    df = e0_frame(STEEP, 1.0, n=20)
    df["model_version"] = "real-1"
    (tmp_path / "E0_m.parsed.jsonl").write_text(df.to_json(orient="records", lines=True))
    qs = sorted(df["query_id"].unique())[:2]
    ex, note = analysis.load_exclusions(_label_check_file(tmp_path, excluded_queries=qs))
    assert ex == set(qs) and note["excluded_queries"] == 2
    frames, notes = analysis.load_parsed(tmp_path, "E0", ["m"], ex)
    n_drop = int(df["query_id"].isin(ex).sum())
    assert n_drop > 0
    assert len(frames["m"]) == len(df) - n_drop
    assert not frames["m"]["query_id"].isin(ex).any()
    assert notes["m"]["excluded_by_label_check"] == {"queries": 2, "trials": n_drop}
    full, _ = analysis.load_parsed(tmp_path, "E0", ["m"])
    assert len(full["m"]) == len(df)


def test_label_check_refuses_dry_run_or_incomplete(tmp_path):
    with pytest.raises(ValueError, match="dry run"):
        analysis.load_exclusions(_label_check_file(tmp_path, dry_run=True))
    with pytest.raises(ValueError, match="incomplete"):
        analysis.load_exclusions(_label_check_file(tmp_path, judged=2))
    with pytest.raises(ValueError, match="incomplete"):
        analysis.load_exclusions(_label_check_file(tmp_path, stopped="limit reached"))


def m2_frame(beta, u=6.0, n=100, seed=0):
    """E0b-shaped synthetic records: tool A in every cell, tool B at a random other position."""
    return m2_rows(beta, u, n, seed=seed)


def test_identification_guard_on_all_correct_single_trials():
    df = e0_frame(STEEP, 30.0, n=60, p_no_call=0.0)  # every choice is the capable tool
    data = analysis.choice_data(df[df["K"] == 5])
    ident = analysis.identification(data)
    assert ident == {"n_informative": 0, "min_informative": 20, "identified": False}
    curve = analysis.curve_with_intervals(data, B, seed=1)
    assert not curve["identified"] and not curve["non_flat"]
    # a model with plenty of wrong choices is identified
    data = analysis.choice_data(e0_frame(STEEP, 1.5)[lambda d: d["K"] == 20])
    assert analysis.identification(data)["identified"]
    assert analysis.identification(data)["min_informative"] == 35


def test_guarded_model_without_wrong_choices_is_not_stop_type_unless_at_ceiling():
    df = e0_frame(STEEP, 30.0, n=60, p_no_call=0.0)
    df.loc[df.index[:10], ["outcome", "chosen_position", "correct"]] = ["no_call", None, False]
    m = analysis.e0_model(df, "a", B=B)
    c = analysis.e0_classify(m)
    assert all(not k["identified"] for k in m["by_K"].values())
    assert not c["flat_and_small_at_every_K"]


def test_e0b_two_capable_tools_identify_position_without_wrong_choices():
    m = analysis.e0b_model(m2_frame(STEEP, u=30.0, n=100), "a", B=B)
    for K in (5, 20):
        k = m["by_K"][K]
        assert k["accuracy"] == 1.0 and k["identified"] and k["non_flat"] and k["spread"] >= 0.2
        assert k["capable_split"]["earlier_share"] > 0.5
    assert analysis.e0b_classify(m) == {"stop_type": False, "position_found_at_K": [5, 20]}
    flat = analysis.e0b_model(m2_frame(FLAT, u=30.0, n=200, seed=4), "b", B=B)
    assert analysis.e0b_classify(flat)["stop_type"]
    assert analysis.e0b_decision({"a": m, "b": flat, "c": flat}, expected=("a", "b", "c"))["decision"] \
        == "position_found"
    assert analysis.e0b_decision({"a": flat, "b": flat, "c": flat}, expected=("a", "b", "c"))["decision"] \
        == "stop"
    assert analysis.e0b_decision({"a": flat}, expected=("a", "b"))["decision"] == "incomplete"


def test_e0b_model_that_never_calls_a_tool_is_not_stop_type():
    df = m2_frame(FLAT, u=30.0, n=100, seed=2)
    df.loc[df["K"] == 20, ["outcome", "chosen_position", "correct"]] = ["no_call", None, False]
    m = analysis.e0b_model(df, "a", B=B)
    assert 20 not in m["by_K"] or not m["by_K"][20]["identified"]
    c = analysis.e0b_classify(m)
    assert not c["stop_type"] and not c["position_found_at_K"]
    flat = analysis.e0b_model(m2_frame(FLAT, u=30.0, n=200, seed=4), "b", B=B)
    assert analysis.e0b_decision({"a": m, "b": flat, "c": flat}, expected=("a", "b", "c"))["decision"] \
        == "author_decides"
