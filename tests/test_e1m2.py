"""E1 on two-capable lists (PREREGISTRATION.md, Deviations, 2026-11-08): design, requests and the
restated H1/H1b analysis, on synthetic agents."""

import json

import numpy as np
import pandas as pd

from clickmodels import analysis, harness, lists
from clickmodels.choice import cell_label, cell_of, n_cells
from clickmodels.simulate import e1m2_rows

MODERATE = np.array([0, -0.25, -0.4, -0.5, -0.6, -0.7, -0.8, -0.9])
FLAT = np.zeros(8)
B = 20  # small for speed; the real analysis uses B = 2000


def catalog(n_queries=4, families=("c3", "c10")):
    tools, queries = [], []
    for fam in families:
        caps = [lists.Tool(f"{fam}/cap{i}", f"{fam}_cap{i}", "d", {"type": "object"}, f"{fam}s", fam) for i in range(5)]
        near = [lists.Tool(f"{fam}/nm{i}", f"{fam}_nm{i}", "d", {"type": "object"}, f"{fam}s", fam) for i in range(30)]
        tools += caps + near
        queries += [lists.Query(f"{fam}/q{j}", f"query {j}", fam, tuple(t.id for t in caps),
                                tuple(t.id for t in near)) for j in range(n_queries)]
    return lists.Catalog(tools, queries), [q.id for q in queries]


def test_e1_m2_design_counts_reps_and_t0():
    cat, qids = catalog()
    trials = lists.e1_m2_trials(cat, qids)
    per_query_base = 2 * (n_cells(5) + n_cells(20)) + (n_cells(5) + n_cells(20))  # 39
    base = [t for t in trials if t.get("temperature") is None]
    t0 = [t for t in trials if t.get("temperature") == 0]
    assert len(base) == per_query_base * len(qids)
    assert len(t0) == round(0.2 * len(base))
    assert len({t["trial_id"] for t in trials}) == len(trials)
    assert all(t["m"] == 2 and len(t["capable_positions"]) == 2 for t in trials)
    # repeats are fresh draws with their own id; rep 0 keeps E0b's id scheme
    hard = [t for t in base if t["tier"] == "hard"]
    assert sum(t.get("rep") == 1 for t in hard) == len(hard) // 2
    by_id = {t["trial_id"]: t for t in base}
    for t in t0:  # a temperature-0 repeat shows exactly its twin's list
        twin = by_id[t["t0_of"]]
        assert t["tools"] == twin["tools"] and t["trial_id"] == twin["trial_id"] + "/t0"
    assert lists.e1_m2_trials(cat, qids) == trials  # deterministic


def test_e1_hard_tier_repeats_are_fresh_draws_of_the_same_cell():
    cat, qids = catalog(n_queries=10)
    hard = [t for t in lists.e1_m2_trials(cat, qids) if t["tier"] == "hard" and t.get("temperature") is None]
    by_key = {}
    for t in hard:
        by_key.setdefault((t["query_id"], t["K"], t["cell"]), []).append(t)
    assert len(by_key) == len(qids) * (n_cells(5) + n_cells(20)) and all(len(v) == 2 for v in by_key.values())
    differ = 0
    for a, b in by_key.values():
        a, b = sorted((a, b), key=lambda t: t.get("rep", 0))
        assert b["trial_id"] == a["trial_id"] + "/r1" and a["seed"] != b["seed"]
        assert a["cell"] == b["cell"] == cell_label(cell_of(a["position_a"])) == cell_label(cell_of(b["position_a"]))
        differ += a["tools"] != b["tools"]
    assert differ >= 0.9 * len(by_key)  # fresh draws: lists almost never repeat


def test_adjacent_trial_rep0_unchanged():
    cat, qids = catalog()
    assert lists.adjacent_trial(cat, qids[0], 20, "hard", 6, "E0b") == \
        lists.adjacent_trial(cat, qids[0], 20, "hard", 6, "E0b", rep=0)
    r1 = lists.adjacent_trial(cat, qids[0], 20, "hard", 6, "E0b", rep=1)
    assert r1["trial_id"].endswith("/r1") and r1["rep"] == 1


def test_request_sets_temperature_only_on_t0_trials():
    cat, qids = catalog()
    trials = lists.e1_m2_trials(cat, qids)
    m = harness.MODELS["haiku-5.5"]
    base = next(t for t in trials if t.get("temperature") is None)
    t0 = next(t for t in trials if t.get("temperature") == 0)
    assert "temperature" not in harness.build_request(base, cat, m)
    assert harness.build_request(t0, cat, m)["temperature"] == 0


def test_run_logs_trial_temperature(tmp_path):
    cat, qids = catalog(n_queries=1)
    trials = [t for t in lists.e1_m2_trials(cat, qids) if t["K"] == 5][:3]
    trials.append(dict(trials[0], trial_id=trials[0]["trial_id"] + "/t0", temperature=0, t0_of=trials[0]["trial_id"]))
    capable = frozenset(cat.tools[t].name for q in cat.queries.values() for t in q.capable)
    log = tmp_path / "log.jsonl"
    harness.run(trials, cat, harness.MODELS["haiku-5.5"], harness.MockTransport(capable_names=capable),
                harness.Budget(limit=1.0), log, sleep=lambda s: None)
    recs = [json.loads(x) for x in log.read_text().splitlines()]
    assert sorted(r["temperature"] is None for r in recs) == [False, True, True, True]


def frame(beta_a, beta_b, n=100, u=30.0, seed=0, fifty_scale=1.0):
    parts = []
    for fam, beta, s in (("c3", beta_a, seed), ("c10", beta_b, seed + 50)):
        parts.append(e1m2_rows(beta, u, n, fam, "hard", reps=2, seed=s))
        parts.append(e1m2_rows(np.asarray(beta) * fifty_scale, u, n, fam, "50", reps=1, seed=s + 1))
    return pd.concat(parts, ignore_index=True)


def test_a_share_transfer_flat_baseline_predicts_half():
    df = frame(MODERATE, MODERATE, n=40)
    d = analysis.e1_primary(df)
    d = d[(d["K"] == 5) & (d["tier"] == "hard") & (d["family"] == "c3")]
    flat = analysis.a_share_transfer(np.zeros(5), d)
    assert all(abs(v - 0.5) < 1e-6 for v in flat["predicted"].values())
    # A at position 1 is chosen more often than half under a primacy curve
    assert flat["observed"][1] > 0.5


def test_transferring_curve_supports_h1_and_beats_flat():
    m = analysis.e1m2_model(frame(MODERATE, MODERATE, n=100, fifty_scale=0.3), "m", ("c3", "c10"), B=B)
    hard5 = m["h1_cells"]["K5/hard"]
    assert hard5["positional"] and hard5["mae"] < hard5["mae_flat"]
    assert m["h1"]["tier_used"] == "hard" and m["h1"]["testable"]
    assert m["h1"]["supports"]
    dec = analysis.e1m2_decision({"m": m}, expected=("m",))
    assert dec["H1"] == "holds" and dec["stop_rule"] == "continue"


def test_flat_agent_is_untestable_and_triggers_the_stop_rule():
    # seed 3 gives a chance p = 0.007 at K = 20, 50% tier: positional at 0.05/4, not at the adopted 0.05/8
    m = analysis.e1m2_model(frame(FLAT, FLAT, n=100, seed=3), "f", ("c3", "c10"), B=B)
    assert not m["h1"]["testable"] and not m["h1"]["supports"]
    dec = analysis.e1m2_decision({"f": m}, expected=("f",))
    assert dec["H1"] == "refuted" and dec["stop_rule"] == "stop"


def test_curve_that_differs_across_families_fails_transfer():
    reversed_ = np.array([0, 0.6, 0.9, 1.1, 1.3, 1.4, 1.5, 1.6])  # recency in one family, primacy in the other
    m = analysis.e1m2_model(frame(-reversed_, reversed_, n=100, seed=5), "x", ("c3", "c10"), B=B)
    hard5 = m["h1_cells"]["K5/hard"]
    assert hard5["mae"] > analysis.MAE_MAX and not hard5["passes"]


def test_t0_secondary_pairs_with_twins_and_primary_ignores_t0():
    df = frame(MODERATE, MODERATE, n=30)
    base = df[df["tier"] == "hard"].head(200)
    t0 = base.assign(trial_id=base["trial_id"] + "/t0", temperature=0, t0_of=base["trial_id"])
    full = pd.concat([df, t0], ignore_index=True)
    assert len(analysis.e1_primary(full)) == len(analysis.e1_primary(df))
    res = analysis.t0_secondary(full)
    assert res and all(v["same_choice_as_twin"] == 1.0 for v in res.values())


def test_e1_models_and_alpha():
    assert analysis.E1_MODELS == ("haiku-5.5", "qwen3.5-9b")
    assert abs(analysis.H1_ALPHA - 0.00625) < 1e-12
