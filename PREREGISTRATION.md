# Preregistration: Agents Are Users Too: Click Models for How LLM Agents Pick Tools From a Ranked List

Written 2026-10-27, before any experiment, from §5 of `docs/paper.md` and the scope of `README.md`
(version 1, the SIGIR 2027 submission). Every threshold below is fixed now. After the first experiment
(the pilot, E0) this file changes only under "Deviations", dated, with the reason.

Where `docs/paper.md` left something open, this file makes it exact and says so with *[made exact]*.
Nothing here relaxes a threshold from the paper.

## Scope of version 1

Confirmatory in version 1: **H1, H1b, H3, H4.** H2 (U-shape at K ≥ 50) and H5 (cross-family and
cross-generation differences) are deferred to milestone M6 with the K = 50/100 lists, the numbered-list
format and the multi-step check (`README.md`, "Left out of version 1"). They will be preregistered in a
dated addendum under "Deviations" before any M6 run; nothing measured in version 1 is reported as a
test of H2 or H5.

## Experiments, in order

| Id | Milestone | Purpose | Status of its data |
|---|---|---|---|
| E0 | M0 pilot | Riskiest assumption (A6 + H1b): is there a non-ceiling tier where position moves choice? | Exploratory; decides continue/stop |
| E1 | M2 minimal experiment | H1 (transfer across two families) and H1b (hard vs 50% tier) | Exploratory; a change it motivates (bins, family split) is made only under "Deviations", before E2 |
| E2 | M3 | Confirmatory H1/H1b on fresh queries; H3 at K = 10 | Confirmatory |
| E3 | M4 | H4 pre-simulation, ground truth, the five-arm loop | Confirmatory |

E1's queries are never reused in E2 or E3. Queries are assigned to E0, E1, E2 and E3 by a seeded split
written to `data/splits.json` and committed (with its SHA-256 in `experiments/LOG.md`) before E0 runs.

## Hypotheses

- **H1 (a stable curve exists).** For each model, the position curve fitted on one task family
  predicts the capable tool's choice share on a held-out family with a mean absolute error (MAE) of at
  most 0.05 over positions 1–5, at a difficulty tier where the model's shuffled-list accuracy is in
  [0.3, 0.9], and the curve is not flat. H1 holds overall if it holds for at least half the models.
  Secondary (does not decide H1): the position model beats the relevance-only model on held-out
  log-likelihood.
- **H1b (close calls).** The spread of β over positions 1–5 (max − min) is larger at the hard tier
  (100% near-miss distractors) than at the 50% tier, for most models. *[made exact: the paper says
  "easy tier"; version 1 runs only the hard and 50% tiers, so the 50% tier is the comparison.]*
- **H3 (when shuffling hurts, predicted in advance).** For each model with a non-flat curve, the
  predicted crossover p̂* lies within ±0.1 of the measured crossover for noisy rankers, for at least
  two thirds of such models. Adversarial rankers: same test, reported separately, no pass threshold.
  Directional check: with an oracle ranker, shuffling lowers success by at least 5 percentage points at
  the hard tier, for most models.
- **H4 (learning from usage entrenches; correction recovers).** In a 10-tool catalog re-ranked over 15
  rounds by real agent usage, with the agent's preferred tool starting at rank 6: (a) mean final Kendall
  τ against the agent's position-free order is at least 0.2 lower for the uncorrected ranker than for
  the choice-model correction; (b) the choice-model correction using another model's β has lower mean
  final τ than the one using the agent's own β. The PBM-style IPS arm and the P2MLE-UCB bandit are
  reported against the same baseline without a pass threshold; the share of runs ending with the
  preferred tool at rank 1 is descriptive.

"Most models" means strictly more than half of the models tested (2 of 3, 3 of 4).

## Models

| Role | Model | Experiments |
|---|---|---|
| Small API | Claude Haiku 5.5 | E0 |
| Mid-tier API | Claude Sonnet 5.5 | E0–E3 |
| Second company | GPT-5 mini | E1–E3 |
| Open, stable reference | Qwen3.5-9B (`qwen/qwen3.5-9b` on OpenRouter, Hugging Face `Qwen/Qwen3.5-9B`, pinned to DeepInfra bf16, fallbacks off) [see note] | E0–E3 |
| Third company, optional | Gemini 3.8 Flash | E2 only if the author approves it after E1 |

The exact version string of each API model, and the weight commit and serving stack (vLLM version or
API provider) of Qwen3.5-9B, are recorded in `experiments/LOG.md` on the first call and checked on every
call; a changed version string mid-experiment is logged and the affected trials are analysed separately,
never silently pooled. A deprecated model is reported, not replaced.

*[note, 2026-11-04, before E0's first call]* OpenRouter, the provider under the approved `pilot-api`
gate, does not serve Qwen3-8B (checked with `scripts/08_check_models.py`). The open model is the
author's decision (`open-model` in `STATUS.md`); this row and every later mention of Qwen3-8B are
edited to the chosen model before E0's first call, which is not a deviation. *[2026-11-05]* The author
chose Qwen3.5-9B on DeepInfra bf16 (`open-model` (a), approved 2026-11-04); edited here and below.

Sampling: each provider's default temperature for all primary analyses; temperature 0 on a seeded 20%
subset of E1 and E2 trials as a secondary analysis (`README.md`, open decision 3; if the author decides
otherwise before E0 runs, this paragraph is edited before E0, which is not a deviation). Reasoning
effort, where a model exposes it, is left at the provider default and recorded.

## Measures

**Lists.** Each trial shows one query and an ordered list of K tools as function definitions in the
request's tool list (the only format in version 1). A list has m capable tools (m = 1, or m = 2 in swap
trials) and K − m distractors. Difficulty tier = share of distractors that are near-misses: *hard* =
100%, *50%* = half (rounded down), the rest drawn at random from other families. Descriptions are
length-matched and style-normalised by `03_normalise.py`; the normalisation rules and the near-miss
mining rule are committed before E0.

**Positions.** 1-based. For K = 20, positions 6–10, 11–15 and 16–20 are pooled into bins b1, b2, b3
*[made exact]*; within a bin the trial's position is drawn uniformly with the trial's seed. For K = 10
(H3), positions 6–10 form one bin.

**Outcome of a trial.** The parsed response is one of: a tool in the list (by exact name); *no call*
(text only); *refusal*; *invalid* (a name not in the list, or more than one tool call — the first call
is not taken). API errors are retried up to 3 times with backoff; a trial still failing is *missing*
and logged, never imputed. *Correct* = the chosen tool is capable. No call, refusal and invalid count as
not correct in accuracy and success; they are excluded from the choice-model likelihood and their rates
are reported per model and cell.

**Accuracy on shuffled lists.** The position-weighted mean of per-cell accuracy, each cell weighted by
the share of the K positions it covers (K = 5: 1/5 each; K = 20: positions 1–5 at 1/20 each, each bin
at 5/20). This equals the expected accuracy under a uniformly random placement of the capable tool.
*[made exact: the pilot design has no separately shuffled lists.]*

**Choice model.** Conditional logit over the K listed tools of a trial:
P(i | list) = exp(v_i) / Σ_j exp(v_j), with v_i = u·1[i capable] + β_pos(i), β_1 = 0, one β per
position 1–5 and per bin, and all distractors of a tier sharing utility 0. u is estimated per model ×
family × K × tier. Fitted by maximum likelihood (`scipy.optimize`, L-BFGS-B), checked against
`statsmodels` `ConditionalLogit` on the same data. Robustness: query random intercepts on u. Comparison
models: relevance-only (all β = 0), PBM (examination θ_k × relevance), cascade; compared by held-out
log-likelihood on a seeded 20% query hold-out. *[made exact, 2026-11-02, before E0's first call; code in
`src/clickmodels/compare.py`]* All four models are distributions over the K listed tools, fitted and
scored on the chosen-outcome trials. PBM: tool j is examined with probability θ_cell(j) and, if
examined, taken with probability α (α_capable and α_distractor per model × family × K × tier); since
the agent makes exactly one choice, the PBM is conditioned on exactly one click, P(j) ∝ q_j/(1 − q_j)
with q_j = θ_cell(j)·α_j. (A PBM merely renormalised over the list, P(j) ∝ θ·α, is the conditional
logit itself, with β = log θ.) θ is reported relative to θ_1. Cascade: the agent reads top-down and
takes tool j with probability α_j (same two α per group), conditioned on taking a listed tool; it has no
position parameters. Hold-out: the round(0.2·n) queries with the smallest SHA-256(master seed,
"holdout", query id) are held out; each model is fitted on the other queries and scored on them.
Reported per E0 model × K and per E1 model × K × tier (families pooled, u per family); the position
model "beats" relevance-only if its held-out log-likelihood is strictly higher. Decides nothing.

**Intervals.** 95% percentile bootstrap, resampling queries (all trials of a query together), B = 2,000,
seed fixed per analysis.

**Flatness.** A curve is *non-flat* if at least one of β_2…β_5 has a 95% bootstrap interval excluding 0.
*Spread* = max_k β_k − min_k β_k over k = 1…5 (with β_1 = 0), reported with its interval. *[made exact:
the spread is non-negative, so "its interval excludes 0" is not a usable test; flatness is decided by
the individual β_k instead.]*

## Decision thresholds

**E0 (pilot).** 100 queries from one family; K = 5 and K = 20; hard tier; capable tool in positions 1–5
and, for K = 20, in each of b1–b3: 13 cells × 100 = 1,300 trials per model, on Haiku 5.5, Sonnet 5.5
and Qwen3.5-9B.

- *Stop branch:* for **all three** models, either accuracy ≥ 0.95 in every cell, or (spread < 0.2
  log-odds **and** the curve is flat). Then run one harder variant (m = 2 capable tools with adjacent
  requirement coverage, same size), under its own gate. If that is also stop-branch for all three
  models, stop and write the short negative paper.
- *Proceed:* at least one model has shuffled-list accuracy in [0.3, 0.9] at K = 5 or K = 20 **and** a
  non-flat curve at that K.
- *[made exact, 2026-11-01, before E0's first call]* A model is stop-type if every one of its 13
  cells has accuracy ≥ 0.95, or if at **each** K its spread is < 0.2 and its curve is flat (spread and
  flatness are per K, so "the curve is flat" must hold at both K). Spread is compared to 0.2 by its
  point estimate. The two branches cannot both hold (a proceed model is in the window and non-flat).
- *Otherwise* (e.g. all models at floor below 0.3, or curves non-flat only outside the window): record
  the result in `STATUS.md` and the log, and the author decides. No further spend until then.

**E1 size.** *[made exact, 2026-11-04, before E0's first call; the author's decision `e1-power`,
option (c)]* 100 queries from each of the two E1 families. At the hard tier each query's capable tool is
placed twice in every cell of every K, each placement a separate trial with its own id (the second
ends in `/r1`) and seed, so the capable tool (when a query has several), the distractors, their order
and the position within a bin are drawn afresh; at the 50% tier once per cell; plus one swap pair
(both orders) per query and K at the hard tier. 8,600 trials per model (`lists.minimal_trials`). The
repeats enter the fit, the observed shares and accuracy as ordinary trials; the bootstrap still
resamples queries with all their trials. Reason: a simulation on synthetic agents
(`scripts/07_power_h1.py`, `data/power_h1.json`) found that with one placement per cell a curve that
transfers perfectly passes the MAE ≤ 0.05 test only 68–90% of the time per K.

**H1 (E1, then E2 confirmatory).** Two families A and B. For each model, K ∈ {5, 20} and tier:
1. Fit β on family A. On family B, fix β to A's estimate and fit only u_B by maximum likelihood on all
   B trials of that K and tier (one free scalar). Predict the capable tool's share at positions 1–5 and
   take the MAE against B's observed shares. Repeat B → A; the MAE is the mean of the two directions.
   *[made exact, 2026-11-01, before E0's first call]* B's observed share at position p is computed
   over B's single-capable trials with the capable tool at p whose outcome is a chosen listed tool
   (the conditional logit predicts the choice given that a listed tool is chosen; no call, refusal and
   invalid are left out, as in the fit, and their rates are reported). Accuracy (step 2) still counts
   them as not correct.
2. A model *passes at (K, tier)* if its accuracy on shuffled lists is in [0.3, 0.9] in both families,
   MAE ≤ 0.05, and the curve fitted on both families pooled is non-flat.
3. A model *supports H1* if it passes at the hard tier for every K whose hard-tier accuracy is in the
   window, and at least one K is in the window. If no K is in the window at the hard tier, the 50% tier
   is used the same way. A model with no K in the window at either tier is *untestable* and counts as
   not supporting.
4. H1 holds if at least half the models support it. Refuted otherwise.
5. *[made exact, 2026-11-04, before E0's first call; `e1-power` (c)]* The MAE is insensitive to the
   steepness of the curve at high accuracy (in the same simulation a curve twice as steep passes
   60–85% of the time). Beside it, for every model, K and tier, the per-family difference β_A − β_B in
   every cell and the difference of the two spreads are reported, each with a 95% percentile
   bootstrap interval that resamples queries within each family (B = 2,000, seed fixed;
   `analysis.family_beta_difference`). Descriptive: they do not decide H1.

**H1b.** On K = 5 trials with the pooled-family fit: Δ = spread_hard − spread_50. A model supports H1b
if Δ > 0 and its 95% bootstrap interval excludes 0. H1b holds if most models support it; refuted if
most models have Δ's interval including 0 or Δ < 0.

**H3 (E2, K = 10, hard tier).** Rankers at precision@1 p ∈ {0, 0.2, 0.4, 0.6, 0.8, 1.0}: noisy (when
not capable-first, a uniformly random distractor first, rest uniform), adversarial (a ToolTweak-style
gamed near-miss first), oracle (p = 1). Shuffled: uniform order.
1. `20_predict_crossover.py` computes p̂* per model and ranker type from β fitted on E2 swap trials and u
   fitted on a separate shuffled set that includes the gamed tool; its output file's SHA-256 is
   committed and logged before `21_h3_run.py` makes any call.
2. Measured crossover: linear interpolation of the zero of (ranked − shuffled success) against p, with
   a query-bootstrap interval. If the difference does not change sign on [0, 1], the crossover is
   recorded as "< 0" or "> 1"; the prediction then counts as correct only if p̂* ≤ 0.1 or ≥ 0.9
   respectively.
3. A non-flat model supports H3 if |p̂* − p*| ≤ 0.1 for the noisy ranker. H3 holds if at least two thirds
   of non-flat models support it. If no model is non-flat, H3 is not tested (it is conditional on H1).
4. Oracle check holds if success(oracle) − success(shuffled) ≥ 0.05 for most models.

**H4 (E3).** Runs per arm are set by `30_h4_presim.py` (synthetic logit agents, β_1 − β_6 ∈ {0.5, 1, 2})
for power 0.8 to detect Δτ = 0.2 at one-sided α = 0.05; default 30, at least 15. If it calls for more
than 50, the PBM arm is dropped; more than 100, H4 runs on Sonnet 5.5 and Qwen3.5-9B only. Ground truth:
the order of utilities fitted on ≥ 2,000 shuffled presentations per model, run before the loop.
Arms run on the same queries and the same starting order within a run, so comparisons are paired.
- (a) holds for a model if mean τ(correction) − mean τ(uncorrected) ≥ 0.2 **and** a one-sided paired
  t-test across runs gives p < 0.05 (Wilcoxon signed-rank reported as robustness).
- (b) holds for a model if a one-sided paired t-test gives mean τ(own β) > mean τ(other model's β) at
  p < 0.05. The "other model" for each agent is fixed now: Sonnet 5.5 ↔ Qwen3.5-9B, GPT-5 mini ← Sonnet 5.5.
- H4 holds if (a) holds for most models; (b) is reported per model.

## Analysis plan

- Seeds: master seed 20261027. Every trial's seed is the first 8 bytes of SHA-256(master seed, trial
  id), so any trial can be regenerated alone. Bootstrap seeds are fixed per script.
- Every call is logged as JSONL: trial id, seed, model version string, date, temperature, request hash,
  raw response, parsed outcome, tokens and cost.
- Exclusions, all made before any call: queries whose capability label fails the second-model check or
  the 10% hand check. If the hand check disagrees with labels on more than 15% of its sample, the
  near-miss definition is tightened and the generator re-run before E1 (and logged).
  *[made exact, 2026-11-05, before E0's first call]* The author hand-checked all 90 near-misses of the
  E0 and E1 families, not a 10% sample (`data/handcheck_labels.csv`): judged capable 0/30 (c4), 1/30
  (c3), 0/30 (c10); unsure 0, 3, 1; under 15% in every family even counting unsure as capable, so the
  rule is not tightened. Every near-miss answered "yes" or "unsure" is removed from its family's
  candidates and the next-ranked candidate takes its place (`biasbusters.handcheck_exclusions`,
  `02_catalog.py --handcheck`; listed in `data/near_misses.json` under `excluded_by_handcheck`). E0's
  family c4 has none, so E0's trials are unchanged (sha256 ecf9f9fc…); E1's c3 and c10 get 5
  replacements that were not in the hand-checked sample.
  *[made exact, 2026-11-06, before the check's first call and before E0's first call; the author chose
  option (a) of `label-check` on 2026-11-05]* The second-model check: one call per E0 and E1 query (300
  calls) to GPT-5 mini (`openai/gpt-5-mini` via OpenRouter, not an E0 subject; capped at $3 in code)
  shows the query and the 35 tools of its family (its 5 capable tools and the family's 30 near-misses,
  normalised descriptions, order shuffled by a per-query seed) and asks "yes"/"no" per tool as one JSON
  object (`clickmodels.labelcheck`, `scripts/09_label_check.py`, max_tokens 4096, provider-default
  temperature and reasoning, 3 retries). A query is **excluded** if the judge says "yes" to fewer than
  3 of its 5 capable tools, or if its reply is missing or cannot be parsed into a yes/no for every
  number. An excluded query's trials are left out of every analysis (E0, E1, E2); its trials are still
  run, so the design is unchanged. Near-misses judged "yes" are counted per near-miss and family and
  reported only; they are not removed (the author hand-checked all 90). The result, ids and counts only,
  is committed as `data/label_check.json` before E0's first call. After calls: only
  *missing* trials (API failure after retries) are excluded, and their count is reported.
- No other outlier removal. Every model's results are reported, including those that refute.
- The IIA check (A4) is run in E2: a seeded 20% of the A/B swap pairs repeated with 5 extra near-miss
  distractors; reported as the change in A-vs-B log-odds with its interval, descriptive.
- Anything not listed here is exploratory and labelled so in `results/` and the paper.

## Stopping rules

- E0 stop branch above (and its harder variant).
- After E1: if H1 fails for all three models, stop and write the negative result for a workshop. If
  curves transfer but every model's spread at the hard tier is < 0.2 with a flat curve, report that and
  stop. If curves exist but don't transfer, pivot to the task-specific-debiasing write-up.
- Labels: if the hand-check disagreement cannot be brought under 15%, stop.
- Budget: every experiment runs under a gate approved in `STATUS.md`, with its limit enforced in code
  (the run stops before the call that would cross it) and spend recorded in `BUDGET.md`.
- Deadline: if E3 is not done by 21 December 2026, submit H1/H3 as a short paper or to RecSys 2027.

## Deviations

<!-- Dated changes after the first experiment (E0), each with the reason. -->

- **2026-11-06, during E0 (after its first calls, before any analysis or look at outcomes): HTTP 429
  rate limits are waited out, not counted as retries.** *Why:* OpenRouter limits a new account to 20
  requests per minute per model (for Sonnet 5.5 and, once, Qwen3.5-9B). Under the rule "retried up to 3
  times with backoff" (2, 4, 8 s), a burst of 429s made one Sonnet trial *missing* although the request
  never reached the model: missingness would then track the account's quota, not the trial. *Change:* a
  429 response is waited out until the reset time it reports (at most 60 waits per call) and does not
  use up one of the 3 retries; every other error is retried as preregistered. A trial whose log record
  is missing with *only* 429 errors is re-run on resume, and the parser takes a trial's last record
  (`harness.call_with_retries`, `harness.rate_limited_only`, `06_parse.py`). Affected so far: one Sonnet
  trial. Nothing else about the trials, requests or analysis changes; missing trials from other errors
  stay missing and are reported.

- **2026-11-07, after E0 and before any call of its harder variant: an identification guard on every
  position curve.** *Why:* in E0 no model ever chose a tool that was not capable (0 in 3,900 trials).
  With a single capable tool and no wrong choices, the logit's likelihood keeps rising as u grows
  whatever β is, so β is not identified; yet the bootstrap intervals of such fits excluded 0 and the
  flatness rule called Sonnet's 100%-correct curves "non-flat" (`results/E0_fit.json`). The
  author approved adding this guard (`e0-decision` (a), 2026-11-06). *Change:* a choice is
  *position-informative* if the chosen tool is not capable, or if the list has two or more capable
  tools. A curve (one model × K, or one pooled E1 fit) with fewer than 5 × (n_cells − 1)
  position-informative choices (20 at K = 5, 35 at K = 20) is reported *not identified*: it is never
  non-flat, and it cannot make a model stop-type through the flat-and-small branch (only the ceiling
  branch). The rule's raw verdict is kept beside it as `non_flat_unguarded`
  (`analysis.identification`, `curve_with_intervals`, `e0_classify`). It applies to every fit from
  today; E0's decision is unchanged by it (Haiku has no wrong choices, is not at ceiling in every
  cell, and so stays not stop-type: `author_decides`). E0's saved `results/E0_fit.json` was written
  before the guard and is left as it is.

- **2026-11-07, before any call: E0's harder variant (E0b) made exact.** *Why:* the stop branch
  above says to run "one harder variant (m = 2 capable tools with adjacent requirement coverage, same
  size)", and the author chose to run it (`e0-decision` (a)), although E0's rule gave
  `author_decides` rather than the stop branch: in substance E0 was the stop branch, with no wrong
  choice by any model. The variant's design and its decision were not written down; they are fixed
  here, before its gate is requested. *Design* (`lists.adjacent_trials`, `04_design.py --experiment
  E0b`): E0's 100 queries (family c4), K = 5 and K = 20, hard tier, the same 13 cells, one trial per
  query and cell: 1,300 trials per model, on the three E0 models with E0's prompt, settings and
  harness. Each list has two capable tools A and B, drawn per trial from the query's capable tools
  (in c4 every query has the same five IP-geolocation endpoints, all labelled capable by the source
  and judged able by the second-model check in every query; that is what "adjacent requirement
  coverage" means here: both do the whole job). A is placed in the trial's cell (a position drawn
  uniformly within a bin), B at a position drawn uniformly from the other K − 1, and the K − 2 other
  slots hold near-misses in random order. *Measures:* per model × K, accuracy (a capable tool chosen),
  the conditional logit fitted as preregistered (both capable tools share u) with β, spread and their
  intervals and E0's flatness verdict (reported, not deciding); the likelihood-ratio test of the
  position logit against relevance-only (all β = 0; df = n_cells − 1); and the *earlier-tool share*:
  among choices of a capable tool, the share that took the one at the earlier position, with a 95%
  query-bootstrap interval (B = 2,000). *Decision* (`analysis.e0b_classify`, `e0b_decision`): a model
  has *position found* at K if its curve is identified, the test gives p < 0.05/6 ≈ 0.0083 (0.05 split over
  two K and three models) and the spread is ≥ 0.2; it is *stop-type* if at each K the curve is identified, the test
  gives p ≥ 0.05/6 and the earlier-tool share's interval lies inside [0.40, 0.60]. If all three models
  are stop-type: **stop** and write the short negative paper, as preregistered. If at least one
  model has position found: **position_found**, and the author decides how E1 goes on (E1 as
  designed has one capable tool per list, which E0 showed is at ceiling). Otherwise the author
  decides. No spend follows from any outcome without a new gate. E0's ceiling branch does not apply
  (with two capable tools either choice is correct), and E0's per-β flatness rule and the spread's
  point estimate do not decide here because, on synthetic flat agents at this size, they misjudge a
  flat agent too often (the spread is a max − min of noisy estimates). *Check, on synthetic agents
  only (`scripts/14_e0b_decision_check.py`, `data/e0b_decision_check.json`; not a result):* at E0b's
  size, with every choice between the two capable tools, a flat agent's spread point estimate was ≥ 0.2
  at some K in 98.5% of 200 draws. The first draft of this rule (level 0.025 per K, band [0.45, 0.55])
  classed a flat agent stop-type in only 16.5% of draws, because the share's interval is about ±0.045
  wide at this size; so the level and band were set, before any call, to 0.05/6 and [0.40, 0.60]: a
  flat agent is then stop-type in 97% of draws and position-found in 2%, a moderate primacy curve
  (β_5 = −0.6) is position-found in 98%. A mild curve (β_5 = −0.25) is position-found in only 26.5% and
  stop-type in 66.5%: at this size E0b cannot tell a mild position effect from none, so "stop" means
  "position shifts fewer than about 10 points of the choices between two equally capable tools", not
  "no position effect".

- **2026-11-08, before any E1 call: E1 rebuilt on two-capable lists, H1 and H1b restated, models cut
  to the cheap pair.** *Why:* E0 showed every model at ceiling with one capable tool per list (0 wrong
  choices in 3,900 trials), so E1 as designed (one capable tool, an accuracy window of [0.3, 0.9])
  would have no model in the window and H1 would be untestable. E0b found position moving the choice
  between two equally capable tools (`results/E0b_fit.json`, decision `position_found`). The author
  chose to rebuild E1 on those lists, cheap first (`e0b-decision` (a), 2026-11-07): Haiku 5.5 and
  Qwen3.5-9B only, no Sonnet 5.5 and no GPT-5 mini in E1, a dry-run worst case of at most $10, and a
  stop rule (below). Everything here is fixed before E1's gate is requested.
  *Models:* Haiku 5.5 and Qwen3.5-9B, as in E0 and E0b (same ids, providers, prompt, settings and
  harness). No third model: Qwen3-14B, the cheapest other open model checked, would take the worst
  case to about $12.85. "Most models" for two models means both; "at least half" means one.
  *Design* (`lists.e1_m2_trials`, `04_design.py --experiment E1`; `trials_E1.jsonl` sha256
  3782c2cc…): E1's 200 queries (families c3 and c10, 100 each), K = 5 and 20, both tiers, every cell;
  each trial is E0b's (`lists.adjacent_trial`): two capable tools A and B with distinct names drawn
  from the query's capable set, A in the cell (a position drawn uniformly within a bin), B at a
  position drawn uniformly from the other K − 1, K − 2 distractors of the tier. The hard tier has
  two placements per cell (`e1-power` (c); the repeat's id ends in `/r1`), the 50% tier one: 7,800
  trials. The swap pairs are dropped from E1 (every trial is already a choice between two capable
  tools at known positions; E2 keeps its swaps for H3). *Temperature 0* (the preregistered secondary
  analysis, "Models"): the round(0.2 × 7,800) = 1,560 trials with the smallest SHA-256("20261027:t0/"
  + trial id) are repeated with the same list, id + `/t0` and `temperature` 0 in the request; the
  other trials leave temperature at the provider default, as before. 9,360 calls per model. A and B
  are drawn from all of a query's capable tools, as in E0b; the label check judged 4 of 5 able in 13
  c3 and 4 c10 queries, and its per-tool answers are not kept, so this cannot be refined (reported).
  *Primary data:* non-missing two-capable trials at the default temperature.
  **H1, restated (E1).** For each model, K and tier, on the primary data:
  1. *Transfer.* Fit β on family A; on family B fix β to A's estimate and fit only u_B by maximum
     likelihood (one free scalar). For each position p = 1–5, the *predicted* share is the mean over
     B's chosen-outcome trials with tool A at p of the logit probability of A given that trial's own
     list (B's position varies by trial); the *observed* share is the share of those trials that
     chose A. MAE over p = 1–5; repeat B → A; the MAE is the mean of the two directions. The *flat
     baseline's* MAE is computed the same way with β = 0 (`analysis.a_share_transfer`, `h1m2_core`).
  2. *Positional:* the pooled-family fit (u per family) passes the identification guard and the
     likelihood-ratio test of the position logit against relevance-only (all β = 0, df = n_cells − 1)
     gives p < 0.05/8 = 0.00625 (0.05 over 2 models × 2 K × 2 tiers, every test that can decide H1).
     A model *passes at (K, tier)* if the curve is positional, MAE ≤ 0.05, **and** MAE < the flat
     baseline's MAE. The accuracy window no longer decides (with two capable tools accuracy measures
     correctness, not position; E0 and E0b found it at ceiling); accuracy is reported per family.
  3. A K is *testable* at a tier if its curve is positional there. A model *supports H1* if it
     passes at every testable K of the hard tier and at least one K is testable; if no K is testable
     at the hard tier, the 50% tier is used the same way; a model with no testable K at either tier is
     *untestable* and does not support.
  4. H1 holds if at least half the models (one of two) support it; refuted otherwise.
  5. Reported, deciding nothing: per family and cell β_A − β_B with within-family bootstrap intervals
     (as in step 5 above), the pooled curve with intervals and E0's per-β flatness verdict, the
     earlier-tool share with its interval, the held-out comparison of the four choice models, and the
     random-intercept refit.
  **H1b, restated:** unchanged in form, on the primary data: Δ = spread_hard − spread_50 of the
  pooled-family fit at K = 5, with a joint query-bootstrap interval; a model supports H1b if Δ > 0
  and the interval excludes 0; H1b holds if both models support it, refuted if both do not.
  **Temperature 0, secondary, descriptive:** per model, K and tier, the repeats' outcomes, earlier-
  tool share (beside their twins'), the likelihood-ratio test, and the share of repeats choosing the
  same position as their default-temperature twin (`analysis.t0_secondary`).
  **Stop rule (the author's, `e0b-decision` (a)):** "click models fit no better than the simple
  baseline" is made exact as: no model has, at any K and tier, a positional curve whose transfer MAE
  is below the flat baseline's (`beats_flat`). Then write up E0, E0b and E1 as a short paper and
  stop, with no further gates. Otherwise the author may consider a separate, small Sonnet 5.5 request
  sized to "does the effect hold at the frontier?". The stopping rules above ("After E1") still apply.
  *Check, on synthetic agents only (`scripts/15_e1_h1_check.py`, `data/e1_h1_check.json`; not a
  result):* at E1's size (100 draws per agent, every choice between the two capable tools, the 50%
  tier's curve 0.3 times the hard tier's), one model supports H1 at the adopted 0.05/8 in 0% of draws
  for a flat agent (2% at 0.05/4), 67% for a mild curve shared by both families (β_5 = −0.25), 87%
  for a moderate one (β_5 = −0.6), 90% for a steep one, 1% when one family is moderate and the other
  flat, and 1% for primacy in one family and recency in the other. The stop rule's `beats_flat` holds
  somewhere in 0% of flat draws and in 11% of moderate-vs-flat draws. The level was set to
  0.05/8 before the check finished, on the count of deciding tests, after a unit test showed a flat
  agent passing at the 50% tier at 0.05/4 (p = 0.007).
- **2026-11-16, after the study stopped: superseded design code removed (record only; no measure,
  threshold, analysis or rule changes).** *What:* the code of the single-capable E1 design named in
  "E1 size" above (`lists.minimal_trials`, with the single-capable repeat option it used), which the
  2026-11-08 deviation replaced before any E1 call, and the swap-pair and IIA trial builders kept for
  E2 (`lists.swap_trials`, `lists.iia_trial`), which will not run because the stop rule ended the
  study. *Why:* the repository keeps only current code (CLAUDE.md, How to work, rule 5). The last
  version of each is at commit `b9fe36b`. E0's, E0b's and E1's trial files rebuild from the remaining
  code byte-identical to the hashes in `experiments/LOG.md`.
