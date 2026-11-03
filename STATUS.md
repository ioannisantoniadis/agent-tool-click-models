---
stage: scaffolding       # where the project is now; see the list below
next_checkpoint: 2026-11-10   # the date of the next decision point (YYYY-MM-DD)
outcome: open            # "open" while running; then one line on what happened
updated: 2026-11-03
needs:                   # requests waiting for the author's approval (see "Gates" below)
  - id: pilot-api
    what: >-
      E0 pilot (README "Riskiest assumption first"; PREREGISTRATION.md E0) - 1,300 tool-choice calls
      per model on Claude Haiku 5.5, Claude Sonnet 5.5 and Qwen3-8B (served via OpenRouter, provider
      pinned), 3,900 calls in all. Needs an OpenRouter key for this project with its credit limit set
      to the approved amount, added as a network secret on this environment, AND openrouter.ai allowed
      in the environment's network policy (it is blocked now: the agent's request on 2026-10-29 got a
      403 from the proxy). The harness is built and dry-run on a mock agent (2026-10-29); its preflight
      bound for all 1,300 x 3 calls, at max_tokens 1024 and a conservative input estimate, is $23.82,
      inside the limit below. Also waits on `catalog-design`.
    cost: >-
      about $21 (estimate). Per model 500 calls at K=5 (~1,750 input tokens) + 800 at K=20 (~5,500)
      = 5.3M input and ~0.2M output tokens (150/call); Claude counts x1.3 for its tokenizer. Sonnet
      5.5 at $2/$10 per MTok = $16.2; Haiku 5.5 at $0.10/$0.50 = $0.8; Qwen3-8B assumed <= $0.10/$0.40
      [unverified] = $0.6. Plus 10% for retries and parse failures and ~5.5% OpenRouter credit fee.
    recommended_limit: $30 (as the per-key credit limit on the OpenRouter key; also enforced in code)
    options: >-
      Haiku + Qwen only, about $2 (limit $5), but a small model alone may sit at floor and leave the
      riskiest assumption untested; Sonnet through Anthropic's Batch API halves its cost (~$9) but
      needs a separate Anthropic key; Qwen3-8B on a rented H100 instead of OpenRouter (~$5, GPU gate)
      pins the weights exactly.
  - id: data-source
    what: >-
      Decide the E0/E1 data source (README "Data", due 2 Nov); see docs/data-sources.md. HumanMCP could
      not be checked (arxiv.org and huggingface.co are blocked from the agent's session; emailing its
      authors is gated). MCP-tools (MIT) has no queries and sits on Google Drive, also blocked.
      BiasBusters/ToolBench is reachable now: 10 clusters x 5 equivalent APIs x 100 queries plus 12,456
      ToolBench endpoints for near-misses, but the BiasBusters repo has no license file. Recommended:
      use BiasBusters/ToolBench (family = cluster; ship ids and fetch script, not their data) with
      TF-IDF near-miss mining; optionally email the HumanMCP and BiasBusters authors yourself.
    cost: $0 (a decision; no paid calls or downloads over 5 GB)
    recommended_limit: $0
    options: >-
      (a) BiasBusters/ToolBench now (recommended); (b) download MCP-tools from Google Drive and commit
      it or allow drive.google.com in the environment's network policy, then generate queries (adds a
      small paid-API gate); (c) wait for a reply from the HumanMCP authors (likely misses 2 Nov).
  - id: catalog-design
    what: >-
      Settle the E0/E1 catalog before E0 runs (details: docs/data-sources.md, last section). (1) Near-misses:
      plain TF-IDF mining picked mostly capable tools (for c4, nearly all of the 30 most similar endpoints
      were IP-geolocation APIs), so the rule now drops candidates matching a hand-written per-family
      capability pattern; accept the rule and the patterns in src/clickmodels/biasbusters.py (CAPABLE_IF)?
      (2) Schemas: near-misses have no parameter schemas in the source, so every tool gets an empty one;
      accept? (3) Split by family (seeded): E0 = c4 (IP geolocation), E1 = c3 (news) + c10 (forecast);
      c3's near-misses are weak (top cosine 0.105), so swap c3 for another family? (4) Who does the hand
      check of the 90 E0/E1 near-misses (run scripts/02_catalog.py; sheet at data/derived/handcheck.csv,
      not committed because the source has no license)?
    cost: $0 (decisions and a ~1 hour hand check); option (c) below is paid
    recommended_limit: $0
    options: >-
      (a) accept all four as they stand, author or a second person hand-checks (recommended);
      (b) also redraw E1 by the next family in the seeded order instead of c3; (c) add an LLM capability
      label for every near-miss candidate before the hand check (the preregistered second-model check,
      moved earlier): ~1,000 Haiku 5.5 calls at ~400 input / 50 output tokens = about $0.07, limit $2, its
      own gate; (d) fetch ToolBench's tool files for real schemas (Google Drive, or allow the Hugging Face
      file host for an unofficial 1.76 GB mirror) and run E0 with source schemas for all tools.
  - id: e1-power
    what: >-
      Settle E1's size before E0 runs (a $0 decision; the preregistration can still be edited
      directly until E0's first call). BiasBusters has 100 queries per family, not the 250 the paper
      planned. A simulation on synthetic agents (scripts/07_power_h1.py, data/power_h1.json; not a
      result) finds that with 100 queries a curve that transfers perfectly passes H1's MAE <= 0.05 only
      68-90% of the time per K (99-100% at 250), and a model must pass at both K, so H1 could be
      refuted by noise alone. The same test also often passes a curve twice as steep when accuracy is
      high (60-85%).
    cost: >-
      $0 now. Option (a) adds 2,600 hard-tier trials per model to E1 (6,000 -> 8,600); at the
      harness's worst-case bound that is about +$38 for Sonnet 5.5 (the E1 gate is not requested yet)
    recommended_limit: $0
    options: >-
      (a) recommended: place each E1 query's capable tool twice per hard-tier cell, with a fresh
      distractor draw (about 200 trials per cell; close to the 250-query power if queries differ
      little; still clustered by query in the bootstrap); (b) keep 100 and add the simulated power to
      the preregistration and paper as a stated limitation; (c) (a) plus a preregistered note that MAE
      is insensitive to steepness at high accuracy, reporting the per-family beta difference beside it
approved:                # the author's approvals: the id of a request, its hard limit, the date
  - {id: data-source, limit: $0, date: 2026-10-28, choice: "(a) BiasBusters/ToolBench now, with TF-IDF near-miss mining; ship ids and the fetch script, not their data"}
  - {id: catalog-design, limit: $0, date: 2026-10-29, choice: "(a) accept all four as they stand; the author does the hand check of the 90 near-misses later, before E0 runs (not now)"}
  - {id: e1-power, limit: $0, date: 2026-11-03, choice: "(c) place each E1 query's capable tool twice per hard-tier cell with a fresh distractor draw, plus a preregistered note that MAE is insensitive to steepness at high accuracy, reporting the per-family beta difference beside it; the extra E1 cost is approved only with the E1 gate"}
  - {id: pilot-api, limit: $30, date: 2026-11-03, choice: "as requested: Haiku 5.5, Sonnet 5.5 and Qwen3-8B via OpenRouter; $30 is the key's credit limit and the cap in code. The author is creating the key now; start only once the network secret and openrouter.ai are in place (check with GET /api/v1/key), and only after the author's catalog hand check"}
---

# Status: Agents Are Users Too: Click Models for How LLM Agents Pick Tools From a Ranked List

The idea garden reads the front matter above every day and posts on the project's issue (which emails
the author) when `stage`, `next_checkpoint` or `outcome` changes, a checkpoint falls due, or a new
request appears under `needs`. Keep it current: change `stage` when the project moves on, set
`next_checkpoint` to the next decision point, and when the project ends replace `open` with one line on
what happened ("H1 refuted at the minimal experiment; stopped", "submitted to an ICLR 2027 workshop",
"first paying customer"). That line goes into the garden's `taste.md`.

Stages for research: `plan` · `scaffolding` · `minimal-experiment` · `full-study` · `writing` ·
`submitted` · `published` · `stopped`. For ventures and products: `plan` · `demand-test` · `building` ·
`pilot` · `first-customer` · `revenue` · `stopped`.

## Gates

Anything that spends money or is heavy waits for the author: paid API calls, GPU time, downloads over
5 GB, new accounts or keys, contacting people, publishing. To ask, add a request under `needs`:

```yaml
needs:
  - id: pilot-api                  # short and unique
    what: Run the minimal experiment on two API models (about 6,000 calls)
    cost: about $15 (estimate, with how it was worked out)
    recommended_limit: $25         # the hard cap the agent recommends
    options: Haiku only for about $3, or both models for $15
```

The author approves by adding the id to `approved` with the limit they chose (or by telling the agent
in a session): `approved: [{id: pilot-api, limit: $25, date: 2026-10-28}]`. Work under a gate starts
only once it is approved, never exceeds the approved limit, and records its spend in `BUDGET.md`.

## Author's note: paid gates deferred (2026-10-29)

The author has deferred every request that costs money or needs a new account, key or prepaid budget
(paid API calls, GPU time, paying a person) and will decide on them later. Leave those requests under
`needs` as they are: don't re-raise them, rewrite their estimates daily or stop because of them. Keep
moving everything that needs no approval, for example:

- make each paid step a one-command run once its key arrives: the scripts, the spending limit in code,
  a dry run on mocks, and the exact network hosts and secrets it needs;
- free work on CPU or tiny models, analysis code tested on synthetic data with the preregistered
  checks, figures and tables produced from simulated results;
- the paper: related work (checked sources only), methods written from the preregistration, and the
  threats to validity;
- $0 decisions the author still has to make: keep them short, give one recommendation, and say what
  each one unblocks.

If only gated work is left, say so in the log and stop for that day.

## Execution agent

What works on this repo automatically, as set up on 2026-10-27. Update this section when any of it
changes, so it's always clear what runs here and with what access.

| | |
|---|---|
| What | a scheduled task (cloud routine) running Claude Code in Anthropic's cloud |
| Where to see, pause or delete it | [claude.ai/code/routines/trig_01VPHUTCm6nwV7UGk9HPCtkf](https://claude.ai/code/routines/trig_01VPHUTCm6nwV7UGk9HPCtkf) |
| When | daily at 03:00 UTC |
| Model | Claude Opus 5.5, on the author's Claude subscription (counts against its usage limits) |
| Instructions | follow `CLAUDE.md`; do the next ungated step of the plan; raise gates under `needs`; update this file; push |
| Tools | Bash, Read, Write, Edit, Glob, Grep, WebSearch, WebFetch; no MCP connectors |
| Environment | its own cloud environment, `agent-tool-click-models` (since 2026-10-28; until then the shared `Default`) |
| Network | *Limited*, with package managers allowed, plus `pypi.org`, `files.pythonhosted.org`, `raw.githubusercontent.com`, `arxiv.org`, `huggingface.co`, `cdn-lfs.huggingface.co`; GitHub and Anthropic's API are always reachable |
| Secrets | none yet. A key is added only when a gate is approved, as a network secret on this environment, so the agent never sees it (see `docs/spending-gates.md` in the idea garden) |
| Pushes | straight to `main`, as `Claude <noreply@anthropic.com>`; review its commits there |

## Log

- 2026-10-27: spun off from the idea garden (https://github.com/ioannisantoniadis/idea-garden/tree/main/ideas/human/2026-10-26-position-bias-agent-tool-selection).
- 2026-10-27: gates added (`needs`/`approved`); first checkpoint moved to 2026-11-03; an execution agent now works on this repo daily.
- 2026-10-27: PREREGISTRATION.md completed from docs/paper.md §5 and committed (H1, H1b, H3, H4 with
  exact thresholds; H2/H5 deferred to M6). Conditional-logit fitting code (`src/clickmodels/`) with 12
  passing tests on synthetic agents, checked against statsmodels. Gate `pilot-api` (~$21, limit $30)
  requested. Next: settle the data source (HumanMCP release vs MCP-Zero fallback) and license, then
  the list generator and the harness with a mocked-provider dry run. Author: please confirm open
  decision 3 (default temperature, temperature 0 on a 20% subset) before E0 runs.
- 2026-10-28: list generator (`src/clickmodels/lists.py`: E0 design, hard/50% tiers, per-trial SHA-256
  seeds, query split, MCP-tools loader) with 13 tests; 25 tests pass. Data audit in
  `docs/data-sources.md`: HumanMCP and the MCP-tools file are unreachable from the agent's session,
  BiasBusters/ToolBench is reachable but unlicensed. Gate `data-source` ($0, a decision) requested;
  `pilot-api` still waiting and no OPENROUTER_API_KEY is set. Next: `01_fetch.py` and a BiasBusters
  catalog with TF-IDF near-misses (if the author agrees), then the harness with a mocked-provider dry run.
- 2026-10-28: recorded the execution agent's setup above (by the author, via Claude in a session).
- 2026-10-28: the author decided `data-source`: option (a), BiasBusters/ToolBench (recorded by Claude in a session at the author's request). The paid requests (`pilot-api`) wait for the author.
- 2026-10-28: the agent moved to its own cloud environment, with arXiv and Hugging Face reachable; its instructions now say keys arrive as network secrets, never as environment variables (by the author, via Claude in a session).
- 2026-10-28: `scripts/01_fetch.py` (BiasBusters at the pinned commit, SHA-256 checked) and
  `scripts/02_catalog.py` (families = clusters, TF-IDF near-misses with a per-family capability
  filter, far distractors from unused categories, family-level split: E0 = c4, E1 = c3 + c10), with
  12 tests; 37 pass. Runs logged ($0). Committed ids and scores only (`data/near_misses.json`,
  `data/splits.json`). Found: plain similarity mining labels capable tools as near-misses, and the
  source has no schemas for near-misses; both, plus c3's weak near-misses and the hand check, are in
  the new $0 request `catalog-design`. `pilot-api` still waits. Next: `03_normalise.py`, then
  `05_run.py`/`06_parse.py` with a mocked-provider dry run of E0.
- 2026-10-29: E0 harness built and dry-run on a mock agent ($0, no network): `04_design.py` writes the
  1,300 E0 trials; `harness.py` + `05_run.py` send OpenAI-compatible requests (fixed system prompt in
  `harness.SYSTEM_PROMPT`, tools in list order, provider-default temperature and reasoning, provider
  pinned, max_tokens 1024), retry 3 times, log every call as JSONL, refuse a paid run whose gate is
  not under `approved`, and stop before the call that would cross the limit; `parse.py` +
  `06_parse.py` give the preregistered outcomes (refusal only from the provider's structured signal;
  text-only replies are no_call). 22 new tests, 59 pass. Found: openrouter.ai is blocked by this
  environment's network policy, so approving `pilot-api` also needs it allowed (added to the request).
  Author, please glance at `SYSTEM_PROMPT` and the outcome rules in `parse.py` before E0: they are
  fixed from the first call. Risk to check on the first real calls: Qwen3-8B's default thinking mode
  may use up 1,024 tokens before a tool call (it would count as no_call). Next: `03_normalise.py`
  (length and style matching, committed before E0, as the preregistration requires) and a
  pre-call check that the model ids and prices match OpenRouter's model list.
- 2026-10-30: `03_normalise.py` and `src/clickmodels/normalise.py` ($0, no network): deterministic
  style rules (markup, URLs, symbols and a 45-word promotional lexicon removed, sentences deduplicated)
  and a 30-word cap at sentence boundaries, endpoint text first, no padding; plus the gamed variant for
  E2's adversarial ranker (a fixed self-promoting prefix, not ToolTweak's optimised attack). Committed
  before E0, as the preregistration requires; 04/05/06 now use the normalised catalog (E0 trials
  unchanged). 9 new tests, 68 pass. Residual gap in median words, capable minus near-miss: c4 -6, c3
  +5.5, c10 +5 (was -11, +12.5, -3); counts in `data/normalise_report.json`. Author, when you do the
  hand check, please also skim a few normalised descriptions (`data/derived/catalog_empty_norm.json`)
  and the rules: like `SYSTEM_PROMPT`, they are fixed from the first E0 call. Next: a pre-call check of
  model ids and prices against OpenRouter's model list (for when the network allows it), and the E1
  design (A/B swap and IIA trials) in `04_design.py`.
- 2026-10-31: E1 design built ($0, no network): `lists.swap_trials` (two-capable A/B pairs, both
  orders, identical distractors), `lists.iia_trial` (5 near-misses appended, for E2) and
  `lists.minimal_trials`; `04_design.py --experiment E1` writes 6,000 trials (200 queries x [13
  placements x hard and 50% tiers + 2 swap pairs]); `06_parse.py` now summarises per family x K x
  tier. Mock dry run: 6,000 per model, 0 missing; worst-case bound Sonnet $88.60 per model. 8 new
  tests, 76 pass. A power simulation of H1 on synthetic agents (not a result) shows 100 queries per
  family is underpowered for the MAE <= 0.05 test; $0 decision `e1-power` requested (recommended:
  two placements per hard-tier cell). Next: GPT-5 mini in the harness, then `10_fit.py` (bootstrap
  intervals and the E0 decision rule, tested on synthetic runs). Waiting on the author: the hand
  check, `e1-power`; paid gates deferred.
- 2026-11-01: the preregistered analyses are code ($0, no network): `src/clickmodels/analysis.py` with
  `scripts/10_fit.py` (E0: per-cell and shuffled accuracy, curves with B = 2,000 query-bootstrap
  intervals, flatness, spread, and the proceed / stop-branch / author-decides decision) and
  `scripts/11_transfer.py` (E1: H1 two-direction MAE with the pass and support rules, H1b's spread
  difference with a joint bootstrap; `12_h1b.py` folded in). Both refuse to write a dry run into
  `results/` and leave out a model whose version string changed mid-run. GPT-5 mini added to the
  harness (E1 mock dry run, worst case $15.24 at an unverified price; it is a reasoning model, so
  watch for no_call at max_tokens 1024). 12 new tests, 88 pass. Full dry runs on the mock logs work
  end to end (E0 8.5 min, E1 24 min; synthetic, not results). Two ambiguities made exact in the
  preregistration before E0's first call (allowed then, so not deviations): an E0 model is stop-type
  if all 13 cells are at ceiling or the curve is flat with spread < 0.2 at *each* K; H1's observed
  share is over chosen-outcome trials. Author, please glance at both (PREREGISTRATION.md, E0 and H1
  step 1). Next: PBM, cascade and held-out log-likelihood comparison in `10_fit.py`, then the paper's
  methods section from the preregistration. Waiting on the author: the hand check, `e1-power`; paid
  gates deferred.
- 2026-11-02: the comparison models are code ($0, no network): `src/clickmodels/compare.py` fits
  relevance-only, the position logit, a PBM conditioned on exactly one click (a PBM merely
  renormalised over the list is the logit itself, so it is no comparison) and a cascade conditioned on
  a listed choice, and scores them by held-out log-likelihood on the seeded 20% query hold-out. Wired
  into `10_fit.py` (per model × K) and `11_transfer.py` (per model × K × tier, families pooled) as
  H1's secondary measure. The definitions were made exact in PREREGISTRATION.md ("Choice model")
  before E0's first call; author, please glance at them. 12 new tests (each model normalises, matches
  a hand computation, and wins held-out when it generated the data), 100 pass. E0 dry run on the mock
  logs works (507 s); on it, with 20 held-out queries the four models land within ~4 log-likelihood
  units and relevance-only wins at K = 5 for two of three mock agents, so this measure will be noisy
  at E0's size (it decides nothing; a 5-fold query cross-validation would use all queries, if you
  prefer that, say so before E0). Next: the paper's methods section from the preregistration, then the
  query random-intercept robustness fit. Waiting on the author: the hand check, `e1-power`; paid gates
  deferred.
- 2026-11-03: checkpoint reached with E0 still not run: it waits on the author's hand check of the 90
  near-misses, `e1-power` (both $0) and `pilot-api` (deferred). Today ($0, no network): the paper's
  methods section, `paper/methods.md`, drafted from the preregistration and the code (no results;
  open items marked); and the preregistered robustness fit, query random intercepts on u
  (`src/clickmodels/mixed.py`, Gauss-Hermite marginal likelihood with an analytic gradient, checked
  against a brute-force integral), reported beside the main fit in `10_fit.py` and `11_transfer.py`.
  7 new tests, 107 pass. E0 dry run on the mock logs works (580 s; the mock has no query
  heterogeneity and the fit finds none). Next checkpoint moved to 2026-11-10: to keep M2's 23 Nov
  date, E0 needs the hand check, `e1-power` and `pilot-api` by about then. Next ungated work: the
  E2/H3 design (`20_predict_crossover.py` and the ranker trials, tested on synthetic agents), then the
  related-work section from checked sources.
- 2026-11-03 (author, via Claude in a session): verified the `pilot-api` credential from this environment with free requests only: the OpenRouter key works through the proxy (GET /api/v1/key: HTTP 200, limit $30, $30 remaining, no reset; account credit $30), and no key appears in the environment. `anthropic/claude-haiku-5.5` and `anthropic/claude-sonnet-5.5` exist on OpenRouter, but **`qwen/qwen3-8b` does not**: find the right Qwen3-8B id and its price in GET /api/v1/models (free) and fix `src/clickmodels/harness.py` before any paid call. E0 still waits for the author's catalog hand check.
