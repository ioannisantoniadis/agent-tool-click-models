import json
from collections import Counter

import pytest

from clickmodels import lists
from clickmodels.choice import cell_label, cell_of


def make_catalog(n_near=25, n_far_per_family=15, dup_name=False):
    tools, queries = [], []
    for fam in ("search", "files", "messaging"):
        for i in range(n_far_per_family):
            tools.append(lists.Tool(f"{fam}-srv/t{i}", f"{fam}_tool_{i}", f"{fam} tool {i}",
                                    {"type": "object", "properties": {}}, f"{fam}-srv", fam))
    near = [lists.Tool(f"geo-srv/n{i}", f"geo_near_{i}", f"near-miss {i}", {"type": "object"},
                       "geo-srv", "geo") for i in range(n_near)]
    if dup_name:  # a near-miss sharing the capable tool's function name
        near[0] = lists.Tool("other-srv/geocode", "geocode", "dup", {"type": "object"}, "other-srv", "geo")
    cap = [lists.Tool("geo-srv/geocode", "geocode", "address to coordinates", {"type": "object"},
                      "geo-srv", "geo"),
           lists.Tool("geo2-srv/forward", "forward_geocode", "address to lat/lng", {"type": "object"},
                      "geo2-srv", "geo")]
    tools += near + cap
    for q in range(10):
        queries.append(lists.Query(f"q{q}", f"coordinates of address {q}", "geo",
                                   capable=tuple(t.id for t in cap),
                                   near_misses=tuple(t.id for t in near)))
    return lists.Catalog(tools, queries)


def test_trial_seed_is_fixed():
    # sha256("20261027:E0/q0/K5/hard/c1")[:8], pinned so a change to the seeding rule is caught
    s = lists.trial_seed("E0/q0/K5/hard/c1")
    assert s == 5088991949800523160
    assert s != lists.trial_seed("E0/q0/K5/hard/c2")
    assert lists.trial_seed("x", master_seed=1) != lists.trial_seed("x", master_seed=2)


def test_pilot_design_shape():
    cat = make_catalog()
    trials = lists.pilot_trials(cat, ["q0", "q1"])
    assert len(trials) == 2 * 13
    assert len({t["trial_id"] for t in trials}) == 26
    cells = Counter((t["K"], t["cell"]) for t in trials)
    assert set(cells.values()) == {2}
    assert {c for k, c in cells if k == 20} == {"1", "2", "3", "4", "5", "6-10", "11-15", "16-20"}


def test_trial_contents_hard_tier():
    cat = make_catalog()
    for t in lists.pilot_trials(cat, [f"q{i}" for i in range(10)]):
        K, (pos,) = t["K"], t["capable_positions"]
        assert len(t["tools"]) == K and len(set(t["tools"])) == K
        assert t["tools"][pos - 1] in cat.queries[t["query_id"]].capable
        assert pos in lists.cell_positions(cell_of(pos)) and cell_label(cell_of(pos)) == t["cell"]
        assert sorted(t["near_miss_positions"] + [pos]) == list(range(1, K + 1))  # all distractors near
        names = [cat.tools[x].name for x in t["tools"]]
        assert len(set(names)) == K


def test_fifty_percent_tier():
    cat = make_catalog()
    for K in (5, 20):
        t = lists.make_trial(cat, "q0", K, "50", 0, "E1")
        assert len(t["near_miss_positions"]) == (K - 1) // 2
        far = [x for i, x in enumerate(t["tools"], 1)
               if i not in t["near_miss_positions"] and i not in t["capable_positions"]]
        assert len(far) == K - 1 - (K - 1) // 2
        assert all(cat.tools[x].family != "geo" for x in far)


def test_regenerates_alone_and_is_deterministic():
    cat = make_catalog()
    a = lists.pilot_trials(cat, ["q3"])
    b = [lists.make_trial(cat, "q3", t["K"], "hard", c, "E0")
         for t, c in zip(a, list(range(5)) + list(range(8)))]
    assert a == b
    assert lists.pilot_trials(cat, ["q3"], master_seed=1) != a


def test_bin_positions_cover_the_bin():
    cat = make_catalog()
    seen = {lists.make_trial(cat, f"q{i}", 20, "hard", 7, f"X{r}")["capable_positions"][0]
            for i in range(10) for r in range(10)}
    assert seen == set(range(16, 21))


def test_capable_tool_alternates_between_capable_options():
    cat = make_catalog()
    picked = Counter(t["tools"][t["capable_positions"][0] - 1]
                     for t in lists.pilot_trials(cat, [f"q{i}" for i in range(10)]))
    assert len(picked) == 2 and min(picked.values()) > 30


def test_names_stay_unique_and_short_pool_raises():
    cat = make_catalog(dup_name=True)
    for t in lists.pilot_trials(cat, ["q0", "q1"]):
        assert "other-srv/geocode" not in t["tools"] or "geo-srv/geocode" not in t["tools"]
    small = make_catalog(n_near=10)
    lists.make_trial(small, "q0", 5, "hard", 0, "E0")
    with pytest.raises(ValueError, match="near-misses"):
        lists.make_trial(small, "q0", 20, "hard", 0, "E0")


def test_catalog_validation():
    t = lists.Tool("a/x", "x", "", {}, "a", "f")
    with pytest.raises(ValueError, match="unknown tool"):
        lists.Catalog([t], [lists.Query("q", "", "f", ("a/y",))])
    with pytest.raises(ValueError, match="invalid function name"):
        lists.Catalog([lists.Tool("a/x", "bad name", "", {}, "a", "f")], [])
    with pytest.raises(ValueError, match="both capable and near-miss"):
        lists.Catalog([t], [lists.Query("q", "", "f", ("a/x",), ("a/x",))])


def test_split_is_disjoint_stable_and_order_free():
    ids = [f"q{i}" for i in range(1000)]
    frac = {"E0": 0.1, "E1": 0.3, "E2": 0.3, "E3": 0.3}
    s = lists.split_queries(ids, frac)
    assert s == lists.split_queries(list(reversed(ids)), frac)
    assert sum(len(v) for v in s.values()) == 1000 and len(set().union(*s.values())) == 1000
    assert [len(s[k]) for k in frac] == [100, 300, 300, 300]
    with pytest.raises(ValueError):
        lists.split_queries(ids, {"E0": 0.5})


def test_function_names_and_parameters():
    assert lists.function_name("get weather (v2)") == "get_weather_v2"
    assert len(lists.function_name("x" * 100)) == 64
    with pytest.raises(ValueError):
        lists.function_name("!!!")
    schema = lists.parse_parameters({"city": "(string) The city", "days": "(Optional, int) How many",
                                     "raw": "no type given"})
    assert schema["required"] == ["city", "raw"]
    assert schema["properties"]["days"] == {"type": "integer", "description": "How many"}
    assert schema["properties"]["raw"]["type"] == "string"


def test_load_mcp_tools_and_function_defs(tmp_path):
    record = [{"server_name": "weather", "server_summary": "", "server_description": "",
               "description_embedding": [0.1], "summary_embedding": [0.1],
               "tools": [{"name": "get-forecast", "description": "Forecast for a city",
                          "description_embedding": [0.2],
                          "parameter": {"city": "(string) City name"}}]}]
    p = tmp_path / "mcp.json"
    p.write_text(json.dumps(record))
    (tool,) = lists.load_mcp_tools(p, family_of=lambda s: "weather")
    assert tool.id == "weather/get-forecast" and tool.name == "get-forecast" and tool.family == "weather"
    cat = lists.Catalog([tool], [])
    assert lists.function_defs({"tools": [tool.id]}, cat) == [
        {"name": "get-forecast", "description": "Forecast for a city", "parameters": tool.parameters}]


def test_write_jsonl_hash(tmp_path):
    cat = make_catalog()
    trials = lists.pilot_trials(cat, ["q0"])
    h1 = lists.write_jsonl(trials, tmp_path / "a.jsonl")
    h2 = lists.write_jsonl(lists.pilot_trials(cat, ["q0"]), tmp_path / "b.jsonl")
    assert h1 == h2 and len((tmp_path / "a.jsonl").read_text().splitlines()) == 13


def test_swap_pair_differs_only_in_a_and_b():
    cat = make_catalog()
    for tier in ("hard", "50"):
        for K, (ca, cb) in ((5, (0, 4)), (20, (1, 6))):
            ab, ba = lists.swap_trials(cat, "q3", K, tier, ca, cb, "E1")
            assert ab["pair_id"] == ba["pair_id"] and (ab["order"], ba["order"]) == ("AB", "BA")
            pa, pb = ab["capable_positions"]
            assert ab["capable_positions"] == ba["capable_positions"]
            assert cell_of(pa) == ca and cell_of(pb) == cb
            assert (ab["tools"][pa - 1], ab["tools"][pb - 1]) == (ab["tool_a"], ab["tool_b"])
            assert (ba["tools"][pa - 1], ba["tools"][pb - 1]) == (ab["tool_b"], ab["tool_a"])
            assert ab["tool_a"] != ab["tool_b"]
            assert {ab["tool_a"], ab["tool_b"]} <= set(cat.queries["q3"].capable)
            others = [i for i in range(K) if i + 1 not in (pa, pb)]
            assert [ab["tools"][i] for i in others] == [ba["tools"][i] for i in others]
            assert len(set(ab["tools"])) == K
            assert ab["near_miss_positions"] == ba["near_miss_positions"]
            n_near = K - 2 if tier == "hard" else (K - 2) // 2
            assert len(ab["near_miss_positions"]) == n_near
            assert ab["trial_id"] != ba["trial_id"]


def test_swap_needs_two_cells_and_two_capable():
    cat = make_catalog()
    with pytest.raises(ValueError):
        lists.swap_trials(cat, "q0", 5, "hard", 2, 2, "E1")
    with pytest.raises(ValueError):
        lists.swap_trials(cat, "q0", 5, "hard", 0, 5, "E1")


def test_iia_repeat_keeps_positions():
    cat = make_catalog()
    ab, _ = lists.swap_trials(cat, "q1", 5, "hard", 1, 3, "E1")
    r = lists.iia_trial(cat, ab)
    assert r["K"] == 10 and r["tools"][:5] == ab["tools"]
    assert r["capable_positions"] == ab["capable_positions"] and r["iia_of"] == ab["trial_id"]
    assert len(set(r["tools"])) == 10
    assert set(r["tools"][5:]) <= set(cat.queries["q1"].near_misses)
    assert r["near_miss_positions"] == [p for p in range(1, 11) if p not in ab["capable_positions"]]


def test_minimal_design_shape_and_balance():
    cat = make_catalog()
    qids = [f"q{i}" for i in range(10)]
    trials = lists.minimal_trials(cat, qids)
    assert len(trials) == 10 * (13 * 2 + 13 + 2 * 2)  # hard tier twice per cell (e1-power, c)
    assert len({t["trial_id"] for t in trials}) == len(trials)
    swaps = [t for t in trials if "pair_id" in t]
    assert {t["tier"] for t in swaps} == {"hard"}
    k5 = Counter(t["cell"] for t in swaps if t["K"] == 5 and t["order"] == "AB")
    assert len(k5) == 10 and set(k5.values()) == {1}  # 10 queries deal each of the 10 K=5 pairs once
    assert lists.minimal_trials(cat, qids) == trials  # deterministic
    single = [t for t in trials if "pair_id" not in t]
    assert Counter(t["tier"] for t in single) == {"hard": 260, "50": 130}
    assert Counter(t.get("rep", 0) for t in single if t["tier"] == "hard") == {0: 130, 1: 130}
    assert all("rep" not in t for t in single if t["tier"] == "50")


def test_repeats_are_fresh_draws_of_the_same_cell():
    cat = make_catalog()
    qids = [f"q{i}" for i in range(10)]
    trials = [t for t in lists.minimal_trials(cat, qids) if "pair_id" not in t and t["tier"] == "hard"]
    by_key = {}
    for t in trials:
        by_key.setdefault((t["query_id"], t["K"], t["cell"]), []).append(t)
    assert len(by_key) == 130 and all(len(v) == 2 for v in by_key.values())
    differ = 0
    for a, b in by_key.values():
        assert b["trial_id"] == a["trial_id"] + "/r1" and a["seed"] != b["seed"]
        assert cell_of(a["capable_positions"][0]) == cell_of(b["capable_positions"][0])
        assert a["cell"] == b["cell"] == cell_label(cell_of(b["capable_positions"][0]))
        differ += a["tools"] != b["tools"]
    assert differ >= 120  # fresh draws: lists almost never repeat


def test_e0_design_unchanged_by_repeats():
    cat = make_catalog()
    a = lists.pilot_trials(cat, ["q0", "q1"])
    assert all("rep" not in t and "/r" not in t["trial_id"] for t in a)
    assert lists.pilot_trials(cat, ["q0", "q1"], reps=2)[::2] == a


def test_adjacent_design_shape_and_contents():
    cat = make_catalog()
    qids = [f"q{i}" for i in range(10)]
    trials = lists.adjacent_trials(cat, qids)
    assert len(trials) == 10 * 13 and len({t["trial_id"] for t in trials}) == 130
    assert set(Counter((t["K"], t["cell"]) for t in trials).values()) == {10}
    b_positions = Counter()
    for t in trials:
        K, pa, pb = t["K"], t["position_a"], t["position_b"]
        assert t["m"] == 2 and t["experiment"] == "E0b" and t["trial_id"].startswith("E0b/")
        assert pa != pb and t["capable_positions"] == sorted([pa, pb])
        assert cell_label(cell_of(pa)) == t["cell"]
        assert t["tools"][pa - 1] == t["tool_a"] and t["tools"][pb - 1] == t["tool_b"]
        assert {t["tool_a"], t["tool_b"]} == set(cat.queries[t["query_id"]].capable)
        assert len(t["tools"]) == K and len({cat.tools[x].name for x in t["tools"]}) == K
        # hard tier: every other slot is a near-miss
        assert sorted(t["near_miss_positions"] + [pa, pb]) == list(range(1, K + 1))
        if K == 5:
            b_positions[pb] += 1
    assert set(b_positions) == {1, 2, 3, 4, 5}  # B is not tied to any one position
    # which capable tool is A is drawn per trial
    assert len({t["tool_a"] for t in trials}) == 2


def test_adjacent_trial_regenerates_alone_and_needs_two_capable():
    cat = make_catalog()
    t = lists.adjacent_trials(cat, ["q3"])[7]
    again = lists.adjacent_trial(cat, "q3", t["K"], "hard", cell_of(t["position_a"]), "E0b")
    assert again == t
    one = lists.Catalog(list(cat.tools.values()),
                        [lists.Query("solo", "x", "geo", capable=("geo-srv/geocode",),
                                     near_misses=cat.queries["q0"].near_misses)])
    with pytest.raises(ValueError):
        lists.adjacent_trial(one, "solo", 5, "hard", 0, "E0b")
