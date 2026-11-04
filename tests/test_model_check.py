from clickmodels.harness import MODELS, Model
from clickmodels.model_check import check_model


def endpoint(tag, pin, pout, tools=True):
    return {"tag": tag, "quantization": "bf16", "context_length": 1000,
            "pricing": {"prompt": str(pin / 1e6), "completion": str(pout / 1e6)},
            "supported_parameters": ["tools", "max_tokens"] if tools else ["max_tokens"]}


LISTED = [{"id": "acme/m", "canonical_slug": "acme/m-2026", "hugging_face_id": "Acme/M"}]
M = Model("m", "acme/m", 0.10, 0.50, 1.0, ("acme",))


def test_passes_when_pinned_provider_serves_tools_within_price():
    r = check_model(M, LISTED, [endpoint("acme", 0.10, 0.50), endpoint("other", 9, 9)])
    assert r["ok"] and r["problems"] == []
    assert r["observed"]["canonical_slug"] == "acme/m-2026"
    assert [e["tag"] for e in r["observed"]["endpoints"]] == ["acme"]  # only the pinned one counts


def test_fails_on_unknown_id():
    r = check_model(Model("x", "acme/x", 1, 1), LISTED, None)
    assert not r["ok"] and "not in OpenRouter's model list" in r["problems"][0]


def test_fails_when_pinned_provider_missing_or_without_tools():
    assert not check_model(M, LISTED, [endpoint("other", 0.1, 0.5)])["ok"]
    r = check_model(M, LISTED, [endpoint("acme", 0.1, 0.5, tools=False)])
    assert not r["ok"] and "tool calling" in r["problems"][0]


def test_fails_when_price_above_the_bound_and_passes_below():
    assert not check_model(M, LISTED, [endpoint("acme", 0.11, 0.50)])["ok"]
    assert not check_model(M, LISTED, [endpoint("acme", 0.10, 0.60)])["ok"]
    assert check_model(M, LISTED, [endpoint("acme", 0.05, 0.25)])["ok"]


def test_unpinned_model_checks_every_tool_endpoint():
    m = Model("m", "acme/m", 0.10, 0.50)
    assert check_model(m, LISTED, [endpoint("a", 0.1, 0.5), endpoint("b", 0.1, 0.5)])["ok"]
    assert not check_model(m, LISTED, [endpoint("a", 0.1, 0.5), endpoint("b", 0.2, 0.5)])["ok"]


def test_candidate_open_models_are_pinned():
    assert MODELS["qwen3.5-9b"].provider_order and MODELS["qwen3-14b"].provider_order
