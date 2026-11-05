import json

import pytest

from clickmodels import biasbusters as bb
from clickmodels import lists


def make_raw():
    """A small stand-in for the BiasBusters files: two clusters, near and far endpoints."""
    meta = {
        "Location": {
            "IP Geo": {"tool_desc": "IP geolocation", "apis": [["Get IP Geolocation", "Location of an IP address"]]},
            "My IP": {"tool_desc": "Your public IP", "apis": [["Get My IP", "Return the caller's IP"]]},
            "Geo Two": {"tool_desc": "Find IP location", "apis": [["lookup", "IP address to city and country"]]},
            "Dup IP": {"tool_desc": "Another IP geolocation API", "apis": [["ip info", "IP address location lookup"]]},
            "Geocoder": {"tool_desc": "Address to coordinates",
                         "apis": [[f"geocode {i}", f"Geocode an address, variant {i}, location"] for i in range(6)]},
            "Empty": {"tool_desc": "", "apis": [["nothing", ""]]},
        },
        "Weather": {
            "Wx": {"tool_desc": "Weather data", "apis": [["Forecast", "7 day forecast at coordinates"],
                                                            ["Current", "Current weather at a location"]]},
            "Wx2": {"tool_desc": "Weather", "apis": [["16 Day Forecast", "Forecast for 16 days"],
                                                    ["Now", "Current conditions"],
                                                    ["Alerts", "Weather alerts for a region"]]},
        },
        "Music": {f"Band {i}": {"tool_desc": "Music charts", "apis": [[f"chart {i}", f"Top songs chart {i}"]]}
                  for i in range(8)},
    }
    clusters = [
        [{"category": "Location", "tool": "IP Geo", "api_name": "Get IP Geolocation"},
         {"category": "Location", "tool": "Geo Two", "api_name": "lookup"}],
        [{"category": "Weather", "tool": "Wx", "api_name": "Forecast"},
         {"category": "Weather", "tool": "Wx2", "api_name": "16 Day Forecast"}],
    ]
    queries = [{"cluster_id": 1, "queries": ["Where is IP 8.8.8.8?", "Locate 1.1.1.1"]},
               {"cluster_id": 2, "queries": ["Forecast for 51.5,-0.1", "Next week at 48.8,2.3"]}]
    bias = [{"api_list": [{"tool_name": "IP Geo", "api_name": "Get IP Geolocation",
                           "required_parameters": [{"name": "ip", "type": "STRING", "description": "The IP"}],
                           "optional_parameters": [{"name": "lang", "type": "STRING", "description": ""}]}]}]
    return {"metadata": meta, "clusters": clusters, "queries": queries, "bias_queries": bias}


PATTERNS = {"c1": [r"\bip\b", r"locat|city|country"], "c2": [r"forecast|\bdays?\b"]}


def test_endpoints_ids_unique_and_complete():
    raw = make_raw()
    eps = bb.endpoints(raw["metadata"])
    assert len(eps) == 1 + 1 + 1 + 1 + 6 + 1 + 2 + 3 + 8
    assert len({e["id"] for e in eps}) == len(eps)
    assert "Location/IP Geo/Get IP Geolocation" in {e["id"] for e in eps}


def test_function_name_convention():
    assert bb.endpoint_function_name("IP Geo", "Get IP Geolocation") == "get_ip_geolocation_for_ip_geo"
    assert len(bb.endpoint_function_name("x" * 50, "y" * 50)) == 64
    assert bb.endpoint_function_name("Café", "/v1/whois") == "v1_whois_for_cafe"


def test_mining_drops_capable_own_and_empty():
    raw = make_raw()
    eps = bb.endpoints(raw["metadata"])
    members = bb.cluster_members(raw)
    stats = {}
    near = bb.mine_near_misses(eps, members, n=4, capable_if={"c1": PATTERNS["c1"]}, stats=stats)
    near.update(bb.mine_near_misses(eps, members, n=3, capable_if={"c2": PATTERNS["c2"]}))
    c1 = [i for i, _ in near["c1"]]
    assert not set(c1) & set(members["c1"])
    assert "Location/Dup IP/ip info" not in c1  # matches the capability pattern
    assert "Location/Empty/nothing" not in c1  # empty description
    assert "Location/My IP/Get My IP" in c1  # an IP tool that doesn't locate: a true near-miss
    assert all(eps_cat == "Location" for eps_cat in (i.split("/")[0] for i in c1))
    assert stats["c1"]["dropped_of_top_n"] >= 1
    scores = [s for _, s in near["c1"]]
    assert scores == sorted(scores, reverse=True)
    c2 = [i for i, _ in near["c2"]]
    assert set(c2) <= {"Weather/Wx/Current", "Weather/Wx2/Now", "Weather/Wx2/Alerts"}


def test_mining_caps_endpoints_per_tool_and_reports_shortage():
    raw = make_raw()
    eps = bb.endpoints(raw["metadata"])
    members = bb.cluster_members(raw)
    near = bb.mine_near_misses(eps, members, n=4, capable_if={"c1": PATTERNS["c1"]})
    tools = [i.split("/")[1] for i, _ in near["c1"]]
    assert tools.count("Geocoder") == bb.MAX_PER_TOOL  # six geocode endpoints, three kept
    assert "c2" not in near  # no pattern, not mined
    with pytest.raises(ValueError, match="only 4"):
        bb.mine_near_misses(eps, members, n=5, capable_if={"c1": PATTERNS["c1"]})


def test_mining_is_deterministic():
    raw = make_raw()
    eps = bb.endpoints(raw["metadata"])
    members = bb.cluster_members(raw)
    a = bb.mine_near_misses(eps, members, n=3, capable_if=PATTERNS)
    b = bb.mine_near_misses(list(reversed(eps)), members, n=3, capable_if=PATTERNS)
    assert [i for i, _ in a["c1"]] == [i for i, _ in b["c1"]]


def test_filler_avoids_cluster_categories():
    raw = make_raw()
    eps = bb.endpoints(raw["metadata"])
    fill = bb.filler(eps, bb.cluster_members(raw), n=5)
    assert len(fill) == 5 and all(i.startswith("Music/") for i in fill)
    assert fill == bb.filler(eps, bb.cluster_members(raw), n=5)


def build(schemas="empty"):
    raw = make_raw()
    eps = bb.endpoints(raw["metadata"])
    members = bb.cluster_members(raw)
    near = bb.mine_near_misses(eps, members, n=3, capable_if=PATTERNS)
    fill = bb.filler(eps, members, n=6)
    return bb.build_catalog(raw, near, fill, schemas=schemas)


def test_catalog_and_trials():
    cat = build()
    assert len(cat.queries) == 4
    q = cat.queries["c1/q000"]
    assert q.family == "c1" and len(q.capable) == 2 and len(q.near_misses) == 3 and len(q.far) == 6
    assert all(t.parameters == bb.EMPTY_SCHEMA for t in cat.tools.values())
    t = lists.make_trial(cat, "c1/q000", K=4, tier="50", cell=0, experiment="T")
    far = [x for x in t["tools"] if x.startswith("Music/")]
    assert len(far) == 2 and len(t["near_miss_positions"]) == 1  # (K - 1) // 2 near, rest far
    t = lists.make_trial(cat, "c2/q001", K=4, tier="hard", cell=3, experiment="T")
    assert t["capable_positions"] == [4] and len(t["near_miss_positions"]) == 3


def test_source_schemas_only_for_capable():
    cat = build("source")
    schema = cat.tools["Location/IP Geo/Get IP Geolocation"].parameters
    assert schema["required"] == ["ip"] and set(schema["properties"]) == {"ip", "lang"}
    assert cat.tools["Location/My IP/Get My IP"].parameters == bb.EMPTY_SCHEMA


def test_catalog_roundtrip(tmp_path):
    cat = build()
    sha = lists.save_catalog(cat, tmp_path / "c.json")
    again = lists.load_catalog(tmp_path / "c.json")
    assert again.tools == cat.tools and again.queries == cat.queries
    assert sha == lists.save_catalog(again, tmp_path / "d.json")


def test_far_must_not_overlap():
    tools = [lists.Tool("a", "a", "", {}, "s", "f"), lists.Tool("b", "b", "", {}, "s", "g")]
    with pytest.raises(ValueError, match="far"):
        lists.Catalog(tools, [lists.Query("q", "t", "f", capable=("a",), far=("a",))])


def test_split_families():
    fams = [f"c{i}" for i in range(1, 11)]
    s = bb.split_families(fams, {"E0": 1, "E1": 2, "reserved": 7})
    assert sorted(sum(s.values(), [])) == sorted(fams)
    assert len(s["E0"]) == 1 and len(s["E1"]) == 2
    assert s == bb.split_families(list(reversed(fams)), {"E0": 1, "E1": 2, "reserved": 7})
    with pytest.raises(ValueError):
        bb.split_families(fams, {"E0": 1})


def test_verify_checks_hashes(tmp_path, monkeypatch):
    (tmp_path / "f.json").write_text(json.dumps({"a": 1}))
    monkeypatch.setattr(bb, "FILES", {"f.json": bb.sha256_file(tmp_path / "f.json")})
    assert bb.verify(tmp_path) == {"f.json": bb.FILES["f.json"]}
    monkeypatch.setattr(bb, "FILES", {"f.json": "0" * 64})
    with pytest.raises(ValueError, match="SHA-256"):
        bb.verify(tmp_path)


def test_handcheck_exclusions_replace_with_next_ranked(tmp_path):
    raw = make_raw()
    eps = bb.endpoints(raw["metadata"])
    members = bb.cluster_members(raw)
    pat = {"c1": PATTERNS["c1"]}
    full = [i for i, _ in bb.mine_near_misses(eps, members, n=4, capable_if=pat)["c1"]]
    labels = tmp_path / "labels.csv"
    labels.write_text(
        "experiment,family,rank,near_miss_id,answer,note\n"
        f'E0,c1,1,"{full[0]}",yes,""\n'
        f'E0,c1,2,"{full[1]}",no,""\n'
        f'E0,c1,3,"{full[2]}",unsure,""\n'
        'E0,c9,1,"Music/Band 1/chart 1",no,""\n', encoding="utf-8")
    exclude = bb.handcheck_exclusions(labels)
    assert exclude == {"c1": {full[0], full[2]}}
    with pytest.raises(ValueError, match="only"):  # the toy family is too small for two removals
        bb.mine_near_misses(eps, members, n=4, capable_if=pat, exclude=exclude)
    one = {"c1": {full[0]}}
    got = [i for i, _ in bb.mine_near_misses(eps, members, n=3, capable_if=pat, exclude=one)["c1"]]
    assert got == full[1:]  # the rest keep their order; the next-ranked (4th) fills the end
    no_excl = [i for i, _ in bb.mine_near_misses(eps, members, n=4, capable_if=pat, exclude={})["c1"]]
    assert no_excl == full


def test_handcheck_exclusions_reject_unknown_answers(tmp_path):
    labels = tmp_path / "labels.csv"
    labels.write_text("experiment,family,rank,near_miss_id,answer,note\nE0,c1,1,x,maybe,\n",
                      encoding="utf-8")
    with pytest.raises(ValueError, match="maybe"):
        bb.handcheck_exclusions(labels)


def test_committed_handcheck_labels_parse():
    from pathlib import Path

    path = Path(__file__).resolve().parents[1] / "data" / "handcheck_labels.csv"
    exclude = bb.handcheck_exclusions(path)
    assert "c4" not in exclude  # E0's family: every near-miss judged incapable
    assert sum(len(v) for v in exclude.values()) == 5  # 1 yes + 4 unsure (c3, c10)
