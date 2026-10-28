# Data sources: what is reachable, under what license (checked 2026-10-28)

README ("Data") asks for the data source and its license to be settled before the generator runs on
real data. This is what the execution agent could check from its cloud session on 2026-10-28. Nothing
here was downloaded into the repo; the checks used shallow clones in a scratch directory.

| Source | What it holds | Reachable from the agent's session | License | Pinned at |
|---|---|---|---|---|
| HumanMCP [arXiv:2602.23367] | 2,800 tools, 308 servers, human-like queries | **Not checked**: arxiv.org and huggingface.co are blocked by the session's network policy | unknown | — |
| MCP-Zero code (`github.com/xfey/MCP-Zero`) | Retrieval code; README documents the MCP-tools format | yes (git) | MIT (Copyright 2025 Xiang Fei) | `fd666c44c9290a671949b974444c30f4ab161622` |
| MCP-tools corpus (MCP-Zero's data: 308 servers, 2,797 tools, with text-embedding-3-large vectors) | Tools only, **no queries** | **No**: only on Google Drive (Git LFS quota exhausted, per `MCP-tools/download_data.md`); drive.google.com is blocked | MIT if covered by the repo license (not stated separately) | — |
| BiasBusters (`github.com/thierry123454/tool-selection-bias`) | 10 clusters × 5 functionally equivalent ToolBench APIs × 100 queries; `api_metadata.json` with 12,456 endpoints of 2,617 ToolBench tools in 49 categories | yes (git, 385 MB) | **no license file** (README says "built on ToolBench; see their license") | `bdebc4ae796509222be24c7e985ebe183aa280f0` |
| ToolBench (`github.com/OpenBMB/ToolBench`) | Upstream of BiasBusters' tools (RapidAPI endpoints) | yes (git) | Apache-2.0 | `d56fdd89faf8c91fa135090b212bb9057ee5cfc2` |

The BiasBusters clusters cover the categories Advertising, AI/ML, Business, Communication, Data,
Database, Email, Location, Mapping, Media, Monitoring, News_Media, Text_Analysis, Tools, Translation
and Weather. Each cluster has exactly 100 queries, which is the size of the E0 pilot family.

## What this means for E0

- **HumanMCP** cannot be checked from here. The plan's day-1 step "check the PDF and email the
  authors" needs the author: emailing people is gated, and the PDF host is blocked.
- **MCP-tools** is the planned fallback, but it has no queries, so it needs queries written by a model
  (a paid-API gate) plus a hand check, and the file has to reach the repo by hand first.
- **BiasBusters/ToolBench** is in reach now and has queries. Its five equivalent APIs per cluster are
  the capable set (m = 1 is shown per trial, drawn from the five). Near-misses would be same-category
  ToolBench endpoints outside the cluster that are the most similar to it. The risk is that some of
  these are capable too, because the clusters were built as near-duplicates. The preregistered
  second-model capability check and the 10% hand check exist to catch that. The data has no license,
  so the public release would ship only ids, the fetch script and the pinned commit, not the data,
  unless the BiasBusters authors grant permission.
- Near-miss mining needs a similarity measure. Embedding models on Hugging Face are blocked from this
  session. A local TF-IDF/BM25 similarity (scikit-learn, from PyPI, which is reachable) needs no
  download or key; MCP-tools ships OpenAI embeddings, but only for its own tools.

## Recommendation

Use BiasBusters/ToolBench for E0 and E1 (task family = cluster), mine near-misses with TF-IDF within
the ToolBench categories of the cluster's APIs, and keep MCP-tools as the source for a confirmatory family later if
the author gets the file. This needs no money now. The author decides; the request is `data-source`
in `STATUS.md`.

## The catalog built from BiasBusters (2026-10-28, after the author chose option a)

`scripts/01_fetch.py` checks out the four files the catalog uses at the pinned commit and verifies
their SHA-256 (pinned in `src/clickmodels/biasbusters.py`). `scripts/02_catalog.py` builds the
catalog; the near-miss rule is in that module's docstring. Committed: `data/near_misses.json` (ids,
cosine scores, the capability patterns) and `data/splits.json`. Not committed, since the source has
no license: `data/derived/` (tools with descriptions, and the hand-check sheet). Both scripts are
deterministic; the run is logged in `experiments/LOG.md`.

Three things found while building it, all for the author (request `catalog-design` in STATUS.md):

1. **Plain similarity mining picks capable tools.** ToolBench holds many near-duplicates of each
   cluster. For c4 (IP geolocation), the 30 endpoints most similar to the cluster were, on reading,
   nearly all IP-geolocation endpoints, i.e. tools that can answer the query. The rule now drops
   candidates matching a hand-written per-family capability pattern before ranking
   (`CAPABLE_IF`, written so far for the E0 and E1 families c4, c3, c10). The script reports how
   many of the 30 most similar candidates each pattern dropped (`dropped_by_pattern` in
   `data/near_misses.json`). The patterns are a judgement and need the hand check.
2. **No parameter schemas for near-misses.** `api_metadata.json` has names and descriptions only;
   the ToolBench tool files with schemas are in ToolBench's `data.zip` (Google Drive, or an
   unofficial 1.76 GB Hugging Face mirror whose file host is blocked from the agent's session). Only
   the 50 capable endpoints have schemas. Showing schemas for capable tools only would let schema
   presence reveal the answer, so every tool gets the same empty parameter object by default.
3. **c3 (news headlines) has weak near-misses.** Every news endpoint may be capable, so its pattern
   drops all of them, and what is left (music charts, web, job and app search) is far from the
   cluster (top cosine 0.105 in `data/near_misses.json`, against 0.217 for c10 and 0.326 for c4). Some web-search endpoints may
   in fact answer news queries.
