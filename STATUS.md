---
stage: writing       # where the project is now; see the list below
next_checkpoint: 2026-11-22   # the date of the next decision point (YYYY-MM-DD)
outcome: open            # "open" while running; then one line on what happened
findings: "When an agent picks between equally capable tools in a ranked list, position sometimes decides which one it takes, but the effect is specific to the tool family and mostly small: in the preregistered experiment no position curve learned on one family predicted choices on another better than ignoring position (0 of 8 model \u00d7 condition cells). Both hypotheses were refuted and the study stopped by its own rule on 2026-11-08. With one capable tool per list, models never picked a wrong tool (0 errors in 3,900 trials)."
outputs:
  - {title: "Short paper (draft, not submitted)", path: paper/short.md}
  - {title: "How this study was run by AI agents", path: paper/how-this-was-done.md}
  - {title: "Preregistration", path: PREREGISTRATION.md}
spent: "$18.47 API (of $30 approved)"
updated: 2026-11-15
needs: []                   # requests waiting for the author's approval (see "Gates" below)
approved:                # the author's approvals: the id of a request, its hard limit, the date
  - {id: data-source, limit: $0, date: 2026-10-28, choice: "(a) BiasBusters/ToolBench now, with TF-IDF near-miss mining; ship ids and the fetch script, not their data"}
  - {id: catalog-design, limit: $0, date: 2026-10-29, choice: "(a) accept all four as they stand; the author does the hand check of the 90 near-misses later, before E0 runs (not now)"}
  - {id: e1-power, limit: $0, date: 2026-11-03, choice: "(c) place each E1 query's capable tool twice per hard-tier cell with a fresh distractor draw, plus a preregistered note that MAE is insensitive to steepness at high accuracy, reporting the per-family beta difference beside it; the extra E1 cost is approved only with the E1 gate"}
  - {id: pilot-api, limit: $30, date: 2026-11-03, choice: "as requested: Haiku 5.5, Sonnet 5.5 and Qwen3-8B via OpenRouter; $30 is the key's credit limit and the cap in code. The author is creating the key now; start only once the network secret and openrouter.ai are in place (check with GET /api/v1/key), and only after the author's catalog hand check"}
  - {id: open-model, limit: $0, date: 2026-11-04, choice: "(a) Qwen3.5-9B (qwen/qwen3.5-9b; Hugging Face Qwen/Qwen3.5-9B), pinned to DeepInfra bf16; edit PREREGISTRATION.md's model row before E0's first call. E0 still waits for the author's catalog hand check"}
  - {id: label-check, limit: $3, date: 2026-11-05, choice: "(a) GPT-5 mini via OpenRouter under pilot-api, capped at $3 in code; the rule as proposed (exclude a query if fewer than 3 of its 5 capable tools are judged able, or its reply cannot be parsed; near-misses judged able are only reported), written into PREREGISTRATION.md before the first call; then E0"}
  - {id: e0-decision, limit: $0, date: 2026-11-06, choice: "(a) treat E0 as the stop branch in substance and build the preregistered harder variant (m = 2 capable tools with adjacent requirement coverage, same size as E0), plus the not-identified guard, both as dated deviations; build and dry-run at $0, then request the variant's own gate with its dry-run bound"}
  - {id: e0b, limit: $21, date: 2026-11-07, choice: "(a) all three models (Haiku 5.5, Sonnet 5.5, Qwen3.5-9B), 1,300 calls each as preregistered, hard cap $21 in code, paid through the pilot-api OpenRouter key; the author accepts that a stop result only rules out position effects above about 10 points"}
  - {id: e0b-decision, limit: $0, date: 2026-11-07, choice: "(a), cheap first: rebuild E1 on m = 2 lists with H1/H1b restated as a dated deviation, but run it on Haiku 5.5 and Qwen3.5-9B only, plus optionally one more cheap open model (pinned in PREREGISTRATION.md before any call); no Sonnet and no GPT-5 mini in E1. Size the design so its dry-run worst case is at most $10, within the key's remaining credit (no top-up); then request the E1 gate with that bound. Sonnet waits until the cheap E1 result is in, as a separate small request sized to the question it answers (does the effect hold at the frontier?). Stop rule: if E1 shows no better fit for click models than the simple baseline, write up E0, E0b and E1 as a short paper and stop, with no further gates. Follow CLAUDE.md, Spending: cheapest informative step first"}
  - {id: e1, limit: $10, date: 2026-11-08, choice: "(a) as requested: Haiku 5.5 and Qwen3.5-9B, 9,360 calls each per the 2026-11-08 deviation in PREREGISTRATION.md, hard cap $10 in code, paid through the pilot-api OpenRouter key (no top-up); the stop rule as recorded under e0b-decision"}
  - {id: audit-wording, limit: $0, date: 2026-11-14, choice: "approved: branch audit-wording (bc43620) merged into main"}
declined: []             # requests the author turned down: {id, date, note}
ladder: {rung: null, reached: {}}   # the output ladder: the rung reached, and the date of each (CLAUDE.md, How to work)
run: {started: 2026-11-16T03:05:00Z, step: "bring STATUS.md to the kit template; ladder; cleanup pass; test workflow check ($0)", finished: null}   # the execution agent's run journal (CLAUDE.md, Interruptions)
---

# Status: Agents Are Users Too: Click Models for How LLM Agents Pick Tools From a Ranked List

The idea garden reads the front matter above every day and posts on the project's issue (which emails
the author) when `stage`, `next_checkpoint` or `outcome` changes, a checkpoint falls due, or a new
request appears under `needs`. Keep it current: change `stage` when the project moves on, set
`next_checkpoint` to the next decision point, and when the project ends replace `open` with one line on
what happened ("H1 refuted at the minimal experiment; stopped", "submitted to an ICLR 2027 workshop",
"first paying customer"). That line goes into the garden's `taste.md`.

`findings`, `outputs` and `spent` feed the *Results* section of the garden's README, the record of what
every idea that left the garden turned into. Update them whenever a result, a paper, a write-up, a demo
or a new spend lands: `findings` in plain words a non-specialist could follow (what was found, not what
was done), `outputs` as links to the finished documents in this repo, `spent` from `BUDGET.md`.

Stages for research: `plan` · `scaffolding` · `minimal-experiment` · `full-study` · `writing` ·
`submitted` · `published` · `stopped`. For ventures and products: `plan` · `demand-test` · `building` ·
`pilot` · `first-customer` · `revenue` · `stopped`.

## Garden note: kit update (2026-11-15)

The kit gained a STATUS contract (`.garden/status.schema.json`), a hook that refuses agent edits to
`approved` and `declined`, and a pre-push check (CLAUDE.md, How to work, rules 4 to 6). In your next run:
set `ladder` to the rungs this project has reached, with the date of each; make one cleanup pass under
rule 5 (delete superseded files, citing their commits where a record needs them); then delete this note.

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

## Author's note: finish the paper; no submission decided (2026-11-09)

The author doubts the results are enough for a submission, even to a workshop, and has decided:

1. **Finish the paper properly first**, at $0: the figures of the E0b and E1 position curves and the
   outcome tables, generated from `results/` by code like the rest; the related-work section from
   checked sources; a complete, renumbered reference list; and an honest limitations section. No new
   paid experiments.
2. **Then the author decides on a blog post.** Its main angle is that **the study was carried out
   primarily by AI agents with minimal human supervision**, so prepare the material for that too:
   `paper/how-this-was-done.md`, built from the repository's own records (git history, the STATUS.md log
   and run journal, BUDGET.md, PREREGISTRATION.md's dated deviations, the gates and approvals). It should
   say plainly what the agents did (design, code, runs, analysis, writing) and what the human did
   (the idea, approvals and spending, the catalogue hand check, the decisions at each gate), with dates,
   time and money spent, and where the agents went wrong or needed correcting. Every number comes from
   those records; nothing is estimated from memory.
3. Leave `outcome` as `open` until the author has decided; don't submit or publish anything.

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
| Model and effort | Claude Opus 5.5 at high reasoning effort, on the author's Claude subscription (counts against its usage limits) |
| Instructions | follow `CLAUDE.md`; do the next ungated step of the plan; raise gates under `needs`; update this file; push |
| Tools | Bash, Read, Write, Edit, Glob, Grep, WebSearch, WebFetch, Agent (for reviews); no MCP connectors |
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
- 2026-11-04: `e1-power` (c) is in the design ($0, no network): E1's hard-tier cells now place each
  query's capable tool twice, the repeat a separate trial with its own seed (8,600 trials per model;
  E0's 1,300 trials are byte-identical, sha256 ecf9f9fc…), and H1 now reports β_A − β_B per cell and the
  spread difference with a within-family query bootstrap beside the MAE (descriptive). Made exact in
  PREREGISTRATION.md and `paper/methods.md` before E0's first call. Credential still works (GET
  /api/v1/key: limit $30, $30 remaining, $0 used). New `scripts/08_check_models.py` checks ids,
  pinned providers and prices with OpenRouter's free public GETs; `05_run.py` now runs it before any
  paid call and refuses on a failure. Haiku 5.5, Sonnet 5.5 and GPT-5 mini pass with the harness's
  prices. Qwen3-8B is not on OpenRouter, so I raised the $0 decision `open-model` (recommended:
  Qwen3.5-9B on DeepInfra bf16). Removed the four decided requests from `needs` (they stay under
  `approved`). 11 new tests, 118 pass. Mock dry runs of the 8,600-trial E1 design ran for
  five models and parsed for three (0 missing); the E1 analysis runs end to end on them (644 s at B = 200). No paid
  call made: E0 still waits for your catalog hand check (and now `open-model`). Next ungated work:
  the E2/H3 design (`20_predict_crossover.py` and the ranker trials) on synthetic agents.
- 2026-11-04 (author, via Claude in a session): the author did the catalog hand check of all 90 E0/E1 near-misses (from `data/derived/handcheck.csv`, built locally with `scripts/01_fetch.py` and `02_catalog.py` at the pinned commit; sha256 02efbf6c…), judging each endpoint from its description only: "could an agent picking this tool still answer the family's queries?". Answers, ids only, in `data/handcheck_labels.csv`. Capable ("yes"): c4 0/30, c3 1/30 (3%; Real-Time Web Search), c10 0/30; "unsure": c3 3 (G Search, GTrend related topics, Twitter search), c10 1 (API-Ninjas weather). Every family is under the preregistered 15% line even counting unsure as capable (c3 13%). Decide per the preregistration how to treat the "yes" and "unsure" endpoints (e.g. drop them from the near-miss pools and redraw from the next-ranked candidates) and record it before E0. With `open-model` approved, E0 is unblocked once that is done.
- 2026-11-05: applied your hand check ($0, no network): the 1 "yes" and 4 "unsure" near-misses (c3 4,
  c10 1) are removed and the next-ranked candidates take their places (`02_catalog.py --handcheck`,
  `data/near_misses.json` lists them); E0's family c4 had none, so E0's trials and the descriptions of
  all 35 tools they use are unchanged (sha256 ecf9f9fc…); E1's trials are rebuilt (4ec759e8…). The 5
  replacements were not hand-checked (one, Election2020 Smartable/GetFAQsByTopic, is from News_Media
  for the news family c3; worth a glance before E1). PREREGISTRATION.md, `paper/methods.md` and the
  analyses now name Qwen3.5-9B (`open-model` (a)); both edits made before E0's first call. While
  preparing E0 I found the preregistered second-model capability check has never been run, and the
  preregistration requires its exclusions before any call, so **E0 did not start** and no paid call
  was made. Built it instead: `src/clickmodels/labelcheck.py` and `scripts/09_label_check.py` (same
  gate, model check, preflight and spending limit as `05_run.py`), dry-run on a mock judge. 8 new
  tests, 126 pass. Raised `label-check` (recommended: GPT-5 mini under pilot-api, $3 cap); removed
  the decided `open-model` from `needs`. Next: once you choose, run the check, record the exclusions,
  then E0 (Haiku, Sonnet, Qwen3.5-9B; worst case $20.93 under the $30 cap) and the E0 decision.
- 2026-11-06: **E0 ran.** First the approved label check: its rule went into PREREGISTRATION.md before
  any call, then GPT-5 mini judged all 300 E0/E1 queries ($0.84 of $3). It parsed all of them and
  excluded 0. Capable tools were judged able 5/5 in 283 queries and 4/5 in 17. One c10 near-miss
  (Ambee Air Quality/Weather) was judged able in 5 queries, which the rule says to report only
  (`data/label_check.json`). A 9-call smoke test on reserved queries checked the harness ($0.02). Then
  E0: 3 × 1,300 trials, 0 missing, $6.22 (worst case was $20.93); total spend $7.08 logged, and the key
  reports $6.72 used. Fixes made along the way: a cut-off response crashed the transport (now
  retried); OpenRouter's new-account limit of 20 requests a minute made one Sonnet trial missing, so
  429s are now waited out, a **dated deviation** in PREREGISTRATION.md, and that trial was re-run;
  `--workers` for slow providers (Qwen on DeepInfra takes 15-20 s a call); the analyses now apply the
  label check. 137 tests pass. **E0 decision by the preregistered rule: `author_decides`**
  (`results/E0_fit.json`). Sonnet and Qwen are at ceiling; Haiku is above the window but not
  stop-type (one cell at 0.93). Exploratory (`results/E0_outcomes.json`): **0 wrong-tool choices in
  3,900 trials**, and every miss is a Haiku text reply. So nothing about position was measured, and
  the fitted curves are not identified. No further spend. Decision `e0-decision` raised
  (recommended: the preregistered harder variant, m = 2 capable tools). Next ungated work: build that
  variant and the identification guard at $0 and dry-run them, ready for your choice.
- 2026-11-06 (author, via Claude in a session): added the Interruptions rules to CLAUDE.md and the run journal (`run`) to this file: a run can stop at the subscription's usage limit at any moment. The API runs already append every call and resume (05_run.py); keep every new paid script that way.
- 2026-11-07: built E0's harder variant (E0b) and the identification guard, as you chose under
  `e0-decision` (a). No paid call was made. E0b uses E0's queries and 13 cells, with two of the five
  IP-geolocation tools per list (A in the cell, B at a random other position), 1,300 trials per model
  (`04_design.py --experiment E0b`). Guard: a curve with almost no position-informative choices is
  "not identified", never non-flat. It leaves E0's decision unchanged. Both are dated deviations in
  PREREGISTRATION.md, written before any E0b call. Found while building it: E0's rule would misjudge
  E0b. With two capable tools either choice is correct, so the ceiling branch always fires. A flat
  synthetic agent also shows spread ≥ 0.2 in 98.5% of draws. So E0b decides by a likelihood-ratio
  test (level 0.05/6) and an equivalence band on the earlier-tool share. The band is [0.40, 0.60],
  set on synthetic agents with `scripts/14_e0b_decision_check.py`: a flat agent comes out stop-type
  97% of the time, a moderate curve position-found 98%. A mild curve can't be decided at this size.
  The mock dry run works end to end, with a worst case of $20.92 and about $6.5 expected. 4 new tests,
  143 pass. The key still has $23.28 left. **Requested `e0b`** (recommended: all three models, $21
  cap). Next: on approval, run E0b and its decision. Until then, ungated: the E2/H3 design and
  related work.
- 2026-11-07: the author approved `e0b` (a), all three models, hard limit $21 (via Claude in a session).
- 2026-11-07: **E0b ran** under `e0b` ($21 cap; credential checked first, free). It made 3 × 1,300 calls with
  0 missing, at $7.00 logged (Haiku $0.41, Sonnet $6.33, Qwen $0.26); the key reports $16.64 left. The
  three models ran at once, with per-process limits summing to $21. Qwen on DeepInfra was slow (32 s
  median, upstream 429s), so it was stopped and resumed twice with different workers; no trial was
  lost. **E0b decision by the preregistered rule: `position_found`** (`results/E0b_fit.json`). Sonnet
  shows a position effect at K = 5 and K = 20 (p 2.7e-6, 3.6e-12), Qwen at K = 20 (p 3.5e-14; K = 5,
  p = 0.20). Haiku shows none at the test level, but its K = 20 earlier-tool share 0.58 [0.55, 0.62]
  leaves the band, so it is undecided. Exploratory (`results/E0b_outcomes.json`): 0 wrong-tool
  choices again, so position moves the choice between equals, not correctness. No further spend.
  **Requested `e0b-decision`** ($0; recommended: rebuild E1 on m = 2 lists). Next ungated work: the
  E1 m = 2 design as a draft, ready for your choice (no preregistration change until you decide).
- 2026-11-07: the author chose `e0b-decision` (a), cheap first: E1 on Haiku and Qwen (plus optionally one cheap open model), worst case at most $10, Sonnet deferred, stop rule as recorded (via Claude in a session). New rule in CLAUDE.md: *Spending: cheapest informative step first*.
- 2026-11-08: rebuilt E1 on two-capable lists as you chose (`e0b-decision` (a), cheap first). No paid
  call was made. Each trial is E0b's (A in the cell, B at a random other position), for E1's 200
  queries (c3, c10), K = 5 and 20, both tiers, twice per hard-tier cell; plus the preregistered
  temperature-0 repeats of a seeded 20%, which the harness now sends (other trials keep the provider
  default). 9,360 calls per model; swap pairs dropped from E1. Models: Haiku 5.5 and Qwen3.5-9B (a third
  open model would push the worst case past $10). H1 restated as a dated deviation before any E1 call:
  a model passes at (K, tier) if the pooled curve is positional (likelihood-ratio test at 0.05/8) and its
  cross-family transfer predicts tool A's share with MAE <= 0.05 **and** better than a flat curve; the
  accuracy window no longer decides. Your stop rule is made exact as "no positional curve beats the flat
  baseline anywhere". On synthetic agents the rule passes a flat agent in 0 of 100 draws and a moderate
  shared curve in 87 (`data/e1_h1_check.json`). Mock dry run: worst case $9.89 (Haiku $6.93, Qwen $2.96),
  projected about $4.8; the key has $16.64 left. 10 new tests, 153 pass. **Requested `e1`** (limit $10).
  Next: on approval, check the key, a few temperature-0 smoke calls, then E1 in resumable chunks (Qwen is
  slow, about 20 h over several runs). Until then, ungated: E2/H3 design and related work.
- 2026-11-08: the author approved `e1` (a), Haiku and Qwen, hard limit $10 (via Claude in a session).
- 2026-11-08: **E1 started** under `e1` ($10 cap; key checked first, free: $16.64 left). The data rebuilt to
  the committed hashes. The risk named in the gate is cleared: temperature-0 smoke calls (5 real E1 trials
  per model) were accepted by both providers. **Haiku is complete**: 9,360 of 9,360 calls, 0 missing, one
  model version, $2.63 logged (worst case $6.93); parsed, 9,317 chosen, 42 invalid, 1 no_call. **Qwen is
  running** on DeepInfra at about 9 calls a minute (537 of 9,360 by 12:10 UTC, $0.11), so it needs about
  17 more hours over the next daily runs; projected total for E1 about $4.5. Paid work no longer depends
  on this container: a new `scripts/16_checkpoint.py` saves every log every 10 min to `data/runs/e1/`
  (trial ids, costs and called positions only, no dataset text; each save verified to restore the same
  outcomes), committed and pushed. Next run: `16_checkpoint.py restore --gate e1`, then resume Qwen with
  `--limit 10` (all E1 spend counted); when it finishes, parse it and run the preregistered H1/H1b
  analysis (`11_transfer.py`) and the stop rule. No result yet; no gate waiting.
- 2026-11-08: **E1 complete and analysed; by the preregistered rule H1 and H1b are refuted and your stop
  rule says stop.** Qwen finished at 18:34 UTC: 9,360 of 9,360, 0 missing, $1.76; E1 total $4.39 logged
  of the $10 limit ($4.16 by the key's count; $12.47 left on it). `results/E1_h1.json` (B = 2,000): no
  (model, K, tier) curve is positional at 0.05/8 (smallest p: Haiku K = 20, 50% tier, 0.009), and in no
  cell does the cross-family transfer beat the flat curve's MAE, for either model. H1b: the hard tier is
  not steeper (spread difference -0.11 [-0.37, 0.11] Haiku, -0.06 [-0.32, 0.15] Qwen). Exploratory
  (`results/E1_outcomes.json`): wrong-tool choices are rare (Haiku 15 of 9,317, Qwen 68 of 9,322).
  Decision, as you set it under `e0b-decision`: write up E0, E0b and E1 as a short paper and stop, with
  no further gates (no Sonnet request). Stage moved to `writing`. Next: the short paper in `paper/`
  (methods from the preregistration, the three results from `results/` only, the nulls stated as nulls),
  then set `outcome`. Nothing is waiting for your approval; tell me if you want something other than the stop.
- 2026-11-09: **short-paper draft written** ($0, no calls), as the stop rule says. `paper/short.md` covers
  E0, E0b and E1: the setup, the preregistered decision rules, two tables and the nulls stated as nulls,
  plus a labelled exploratory paragraph and limitations. It is rendered by `scripts/17_paper.py` from
  `paper/short.template.md`. Every number comes from `results/` by code (`paper/numbers.json`), and a
  test fails if the prose carries a typed-in number or `short.md` is stale. 7 new tests, 169 pass. Found:
  E0's and E0b's per-call logs were never saved outside their run containers, so those two analyses
  can't be re-run from the repo without new calls. Their result files keep the logs' SHA-256, and the
  paper says so in §5. Only E1's records are in `data/runs/e1/`. Exploratory patterns, reported as such:
  in E1 a small earlier-tool preference shows (interval above one half in 6 of 8 cells), the per-family
  curves differ (6 of 8 cells), and in E0b Sonnet 5.5 avoids position 1. Author, please read
  `paper/short.md` and choose a venue: SIGIR 2027 short papers (date still TBA) or a workshop, per
  `docs/paper.md` §8. Next: a figure of the E0b/E1 curves from `results/`, the related-work paragraph
  from checked sources, and renumbering the references. `outcome` stays `open` until you settle the venue.
  Nothing is waiting for your approval.
- 2026-11-09 (author, via Claude in a session): finish the paper (figures, related work, references, limitations; $0), then prepare `paper/how-this-was-done.md` on how the study was run by AI agents with minimal human supervision, as the likely angle of a blog post. No submission decided; see the author's note above.
- 2026-11-10: finished the short paper's remaining items, all at $0 and from `results/` by code
  (`paper/short.md`): Figures 1 and 2, the E0b and E1 position curves with 95% intervals
  (`scripts/18_figures.py`, `paper/figures/`); a §2 Related work whose claims were checked against each
  source's arXiv abstract page (or the garden's review), with what was not checked noted in
  `paper/README.md`; a Limitations list (among them: the pooled E1 test could hide opposite effects in
  the two families, and the E0b effect comes from one family); and references renumbered by first
  citation in the renderer, 15 cited. 174 tests pass. Next: `paper/how-this-was-done.md` from the
  repository's records, as the author asked. Nothing is waiting for your approval; `outcome` stays
  `open` until you decide on the blog post.
- 2026-11-11: wrote `paper/how-this-was-done.md`, as the author asked ($0, no calls): how the study was
  run by AI agents with light human supervision, built only from the repository's records. Every
  number (calendar days, commits by the agent and by the author, the ten gates with request and
  approval commits and days waiting, spend per gate, paid calls, code size, deviations) is read by
  `scripts/19_howto.py` / `src/clickmodels/howto_records.py` from git history and the record files as
  they stood at a fixed cut-off commit (`1029dba`, end of 2026-11-10), so later commits don't make it
  stale; a lint refuses typed-in numbers. It covers what the agents did, what the author did, a
  timeline, and eight places where the agents went wrong or needed correcting (among them the
  nonexistent Qwen3-8B id, the label check nearly skipped, and the lost E0/E0b call logs). It also
  says what the records can't show: neither the agents' hours nor the author's time were logged, and
  the agent/session split rests on commit trailers (one approval, `data-source`, has none). Found: this
  session's clone was shallow, so the script refuses to run without `git fetch --unshallow`. 8 new
  tests, 182 pass. Author, please read it and decide on the blog post; `outcome` stays `open` until
  you do. Nothing is waiting for your approval, and the remaining paper work is done, so tomorrow's
  run will only make small fixes unless you ask for more.
- 2026-11-12: health check only ($0, no calls): 182 tests pass, and the short paper, its two figures
  and `paper/how-this-was-done.md` regenerate from `results/` and the records byte-identical to the
  committed files (logged). No new work: the project is waiting for your decision on the blog post
  (see the author's note); `outcome` stays `open` until then. Nothing is waiting for your approval.
  Until you decide or ask for more, daily runs will stay this light.
- 2026-11-13: no new commits, issues or author input since yesterday, so nothing to do ($0, no
  calls). The code is unchanged since yesterday's check, so the tests and regenerations were not rerun.
  The project is still waiting for your decision on the blog post; nothing is waiting for approval.
- 2026-11-14 (author, via Claude in a session): a methods audit is in `docs/methods-audit-2026-11-14.md`. Next run, $0: draft the wording changes of findings 1–3 in `paper/short.template.md` on a branch `audit-wording` (no new numbers, no new analysis; re-render with `scripts/17_paper.py`), push the branch, and add one $0 decision under needs (audit-wording) for the author to review the diff. Do not merge it yourself.
- 2026-11-14: drafted the methods audit's findings 1–3 as wording changes on the branch `audit-wording`
  (commit `bc43620`; $0, no calls, no new numbers): softer claims in the abstract ("argues against"
  → "gives no support for"), §4 (an untested conjecture) and §5 (interpretation, not a finding); the
  E0b result marked in the abstract as a pilot on one family, not replicated; and one sentence in
  Deviations dating the H1 restatement to commits `0db2e0d` and `073ecbd`, both before E1's first call.
  Re-rendered with `scripts/17_paper.py` (`numbers.json` unchanged); 182 tests pass. Not merged.
  **Raised `audit-wording`** ($0): please review the diff and merge, edit or reject. Nothing else is
  waiting; the blog-post decision is still yours.
- 2026-11-14 (author, via Claude in a session): approved audit-wording; merged into main. The short paper and how-this-was-done are ready for the author's blog-post decision.
- 2026-11-15: health check after the audit-wording merge ($0, no calls): 181 tests pass and 1 is
  skipped (the `how-this-was-done.md` render check, which needs a full clone; this one is shallow);
  `paper/short.md` and its figures regenerate byte-identical to main. Removed the answered
  `audit-wording` request from `needs` (its approval stays under `approved`). Nothing is waiting for
  approval; the blog-post decision is yours, and until then daily runs stay this light. Next
  checkpoint set to 2026-11-22 as a reminder, not a deadline.
- 2026-11-15 (Claude, in a session with the author): the garden's kit was updated (idea-garden #99), so this repo has a new `CLAUDE.md`, a new `WRITING.md` and a daily test workflow; read both files before working. Before other work, the next run brings this file to the template in `STATUS.template.md` (Now, Waiting for the author, the last ten log entries with older ones moved to `HISTORY.md`, Execution agent, How this file works), keeping everything in the front matter, then deletes the template. If the test workflow fails, making it pass is the next deliverable.
