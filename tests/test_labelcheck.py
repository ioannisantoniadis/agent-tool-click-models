import json

from clickmodels import harness, labelcheck
from test_lists import make_catalog

MODEL = harness.MODELS["gpt-5-mini"]


def reply(content):
    return {"model": "judge-v1", "choices": [{"message": {"role": "assistant", "content": content}}]}


def answers(order, able):
    return json.dumps({str(n): ("yes" if t in able else "no") for n, t in enumerate(order, 1)})


def test_items_cover_capable_and_near_misses_in_a_fixed_shuffled_order():
    cat = make_catalog()
    q = cat.queries["q0"]
    order = labelcheck.items(q, cat)
    assert sorted(order) == sorted(q.capable + q.near_misses)
    assert order == labelcheck.items(q, cat)  # fixed per query
    assert order != list(q.capable + q.near_misses)  # shuffled
    assert order != labelcheck.items(cat.queries["q1"], cat)  # seeded per query


def test_request_numbers_every_tool_and_sends_no_tool_definitions():
    cat = make_catalog()
    q = cat.queries["q0"]
    body = labelcheck.build_request(q, cat, MODEL)
    user = body["messages"][1]["content"]
    assert user.startswith(f"Request: {q.text}\n")
    order = labelcheck.items(q, cat)
    for n, tid in enumerate(order, 1):
        assert f"\n{n}. {cat.tools[tid].name}: {cat.tools[tid].description}" in user
    assert "tools" not in body and "tool_choice" not in body
    assert body["provider"] == {"order": ["openai"], "allow_fallbacks": False}
    assert body["max_tokens"] == labelcheck.MAX_TOKENS


def test_parse_accepts_only_a_complete_yes_no_object():
    assert labelcheck.parse(reply('{"1": "yes", "2": "No"}'), 2) == {1: True, 2: False}
    assert labelcheck.parse(reply('Here: {"1": "yes", "2": "no"} done'), 2) == {1: True, 2: False}
    assert labelcheck.parse(reply('{"1": "yes"}'), 2) is None  # a number missing
    assert labelcheck.parse(reply('{"1": "yes", "2": "no", "3": "no"}'), 2) is None  # extra
    assert labelcheck.parse(reply('{"1": "yes", "2": "maybe"}'), 2) is None
    assert labelcheck.parse(reply("yes to all"), 2) is None
    assert labelcheck.parse(reply(None), 2) is None
    assert labelcheck.parse(None, 2) is None


def test_judge_query_applies_the_capable_threshold_and_counts_near_miss_yes():
    cat = make_catalog()
    q = cat.queries["q0"]  # 2 capable, 25 near-misses
    order = labelcheck.items(q, cat)
    nm = q.near_misses[3]
    r = labelcheck.judge_query(q, cat, reply(answers(order, {q.capable[0], nm})), min_capable=2)
    assert r["parsed"] and r["fails"] and r["capable_yes"] == 1
    assert r["capable_no_ids"] == [q.capable[1]] and r["near_miss_yes"] == [nm]
    r = labelcheck.judge_query(q, cat, reply(answers(order, set(q.capable))), min_capable=2)
    assert not r["fails"] and r["near_miss_yes"] == []
    r = labelcheck.judge_query(q, cat, reply("garbled"), min_capable=1)
    assert not r["parsed"] and r["fails"]  # an unchecked label is excluded, not kept


def test_mock_judge_end_to_end_and_summary():
    cat = make_catalog()
    qs = list(cat.queries.values())
    judge = labelcheck.MockJudge(
        capable_by_query={q.text: {cat.tools[t].name for t in q.capable} for q in qs},
        p_flip=0.0, p_garbled=0.0)
    res = [labelcheck.judge_query(q, cat, judge(labelcheck.build_request(q, cat, MODEL)), 2)
           for q in qs]
    assert all(r["parsed"] and not r["fails"] and r["near_miss_yes"] == [] for r in res)
    s = labelcheck.summarise(res)
    assert s["excluded_queries"] == []
    assert s["families"]["geo"]["capable_yes_hist"]["2"] == len(qs)
    noisy = labelcheck.MockJudge(capable_by_query=judge.capable_by_query, p_flip=0.3, p_garbled=0.2)
    res = [labelcheck.judge_query(q, cat, noisy(labelcheck.build_request(q, cat, MODEL)), 2)
           for q in qs]
    s = labelcheck.summarise(res)
    assert s["excluded_queries"] == sorted(r["query_id"] for r in res if r["fails"])
    assert sum(s["near_miss_judged_able"].get("geo", {}).values()) == sum(
        len(r["near_miss_yes"] or []) for r in res)
