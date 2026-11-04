"""Check the harness's models against OpenRouter's public model list before any paid call.

Uses only free, unauthenticated GETs: `/api/v1/models` (ids, canonical slugs, list prices) and
`/api/v1/models/{id}/endpoints` (the providers serving a model, their prices and supported
parameters). A model passes if its id is listed, the provider it is pinned to (or, unpinned, at least
one provider) serves it with tool calling, and no price the harness could be charged is above the
price the harness uses for its spending bound (a lower actual price only makes the bound looser).

`check_model` is pure, so it is tested on recorded responses; `fetch_*` do the network calls.
"""

from __future__ import annotations

import json
import urllib.error
import urllib.request

from .harness import Model

BASE = "https://openrouter.ai/api/v1"


def _get(url: str, timeout: float = 60.0) -> dict:
    # No key is read or sent: these endpoints are public (the proxy may attach the project's key).
    with urllib.request.urlopen(urllib.request.Request(url, method="GET"), timeout=timeout) as r:
        return json.loads(r.read().decode("utf-8"))


def fetch_models() -> list[dict]:
    return _get(f"{BASE}/models")["data"]


def fetch_endpoints(model_id: str) -> list[dict] | None:
    """The model's endpoints, or None if OpenRouter does not know the id."""
    try:
        return _get(f"{BASE}/models/{model_id}/endpoints")["data"]["endpoints"]
    except urllib.error.HTTPError as e:
        if e.code == 404:
            return None
        raise


def _per_million(price) -> float:
    return float(price) * 1e6


def check_model(model: Model, listed: list[dict], endpoints: list[dict] | None) -> dict:
    """{"ok", "problems", "observed"} for one harness model."""
    problems = []
    entry = next((m for m in listed if m["id"] == model.id), None)
    if entry is None:
        problems.append(f"{model.id} is not in OpenRouter's model list")
    if endpoints is None:
        endpoints = []
        if entry is not None:
            problems.append(f"no endpoints listed for {model.id}")
    if model.provider_order:
        served = [e for e in endpoints if e.get("tag") in model.provider_order]
        if entry is not None and not served:
            problems.append(f"pinned provider {list(model.provider_order)} does not serve {model.id}; "
                            f"serving: {sorted(e.get('tag') for e in endpoints)}")
    else:
        served = endpoints
    served_tools = [e for e in served if "tools" in (e.get("supported_parameters") or [])]
    if served and not served_tools:
        problems.append(f"no serving provider of {model.id} supports tool calling")
    for e in served_tools:
        pin, pout = _per_million(e["pricing"]["prompt"]), _per_million(e["pricing"]["completion"])
        if pin > model.in_price + 1e-9 or pout > model.out_price + 1e-9:
            problems.append(f"{e.get('tag')} charges ${pin:g}/${pout:g} per MTok, above the harness's "
                            f"${model.in_price:g}/${model.out_price:g}")
    observed = {
        "id": model.id,
        "canonical_slug": entry.get("canonical_slug") if entry else None,
        "hugging_face_id": entry.get("hugging_face_id") if entry else None,
        "pinned": list(model.provider_order),
        "harness_price_per_mtok": [model.in_price, model.out_price],
        "endpoints": [{"tag": e.get("tag"), "quantization": e.get("quantization"),
                       "price_per_mtok": [_per_million(e["pricing"]["prompt"]),
                                          _per_million(e["pricing"]["completion"])],
                       "tools": "tools" in (e.get("supported_parameters") or []),
                       "context_length": e.get("context_length")} for e in served],
    }
    return {"ok": not problems, "problems": problems, "observed": observed}


def check_live(model: Model) -> dict:
    return check_model(model, fetch_models(), fetch_endpoints(model.id))
