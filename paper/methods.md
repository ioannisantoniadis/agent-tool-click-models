# Methods (draft for the SIGIR 2027 submission)

*Drafted 2026-11-03 from `PREREGISTRATION.md` and the code, before any experiment has run. Nothing
here is a result. Where the preregistration and this text could differ, the preregistration governs;
any change to it after E0 goes under its "Deviations" section and is reported here. Numbers in square
brackets refer to the reference list of `docs/paper.md`. Parts that depend on decisions still open
are marked* **[open]**.

This version covers what version 1 of the study runs: the pilot (E0) and the minimal experiment (E1),
which test H1 and H1b, plus the outline of E2 (H3) and E3 (H4). H2 (U-shape at K ≥ 50) and H5
(differences across families and generations) are left to later work and are not tested here.

## 3.1 Overview

We treat an agent choosing a tool from a list as a user choosing from a ranked result page. Each trial
shows a model one user request and an ordered list of K tools, of which m are capable of serving the
request (m = 1, or m = 2 in swap trials) and the rest are distractors, and records which tool, if any,
the model calls. The position of the capable tool is set by design and balanced across queries, so
that its effect on choice can be separated from the tool's relevance. We fit a conditional logit with
a utility for the capable tool and a fixed effect for each position, the agent's *position curve*,
and ask whether that curve is stable across task families (H1) and steeper when the distractors are
harder to tell apart from the capable tool (H1b).

## 3.2 Tools, queries and task families

**Source.** Queries and capable tools come from BiasBusters [1]: 10 clusters of 5 functionally
equivalent ToolBench endpoints, each cluster with 100 queries that every one of its endpoints can
answer. We use the public repository at a pinned commit and verify each source file by SHA-256
(`scripts/01_fetch.py`). A cluster is a *task family*; its five endpoints are the capable tools for
each of its queries. The repository carries no license, so we release ids, scores, checksums and the
scripts that rebuild the catalog, not the text.

**Family split.** Families, not queries, are assigned to experiments, by a seeded draw committed
before any call (`data/splits.json`): E0 uses c4 (IP geolocation), E1 uses c3 (news headlines) and
c10 (weather forecast), and the remaining seven families are reserved for the confirmatory
experiments. No query is used in more than one experiment, and no transfer test sees its held-out
family during fitting.

**Near-miss distractors.** A near-miss is a tool that looks like it fits the request but lacks a
capability it needs. For each family we mine near-misses from the 12,456 ToolBench endpoints in the
same ToolBench categories as the family's capable endpoints (`src/clickmodels/biasbusters.py`). Each
endpoint is represented by its tool and endpoint names and descriptions, embedded by TF-IDF (unigrams
and bigrams, English stop words removed, sublinear term frequency) fitted on all endpoints.
Candidates are ranked by cosine similarity to the normalised mean vector of the family's five capable
endpoints. Because ToolBench holds many near-duplicates of each cluster, plain similarity ranking
proposes mostly capable tools (for c4, nearly all of the 30 most similar endpoints were themselves IP
geolocators); we therefore first drop every candidate that matches a hand-written, deliberately broad
capability pattern for the family. From the rest we keep the 30 most similar endpoints with distinct
function names, at most three from any one ToolBench tool. These are proposals: every near-miss used
in E0 and E1 was checked by hand by the first author before E0 ran (all 90, not a 10% sample): one
was judged capable and four unsure, all in the E1 families (at most 13% of a family counting unsure
as capable, under the preregistered 15%). These five were removed and replaced by the next-ranked
candidates, which were not hand-checked; E0's lists were unaffected. The preregistered
second-model capability check is applied to all labels. **[open]** Queries whose labels fail either
check are excluded before any call; if the hand check disagrees with more than 15% of its sample, the
near-miss rule is tightened and the catalog rebuilt before E1.

**Far distractors.** For the 50% tier, far distractors are a seeded sample of 300 endpoints from
ToolBench categories used by no BiasBusters cluster, so a far distractor is never a capable tool or a
near-miss of any family.

## 3.3 Presentation

**Descriptions.** Description wording moves tool choice [2][3][22], so every description is rewritten
by a fixed, deterministic rule before use (`src/clickmodels/normalise.py`). It is built from the
endpoint description and, if it adds anything, the tool description, in one template; markup, URLs,
symbols and emoji, and words from a 45-word promotional lexicon ("best", "fastest", "reliable", ...)
are removed, repeated sentences dropped, and the result cut at sentence boundaries to at most 30
words, endpoint text first. Shorter descriptions are not padded, since padding would itself be a cue.
The remaining difference in median length between capable tools and near-misses, per family, is
reported in the supplement from `data/normalise_report.json`; tool utilities in the choice model absorb
what remains.

**Schemas.** Near-misses have no parameter schemas in the source, and showing schemas only for capable
tools would reveal the answer, so every tool is given the same empty parameter object.

**Request.** Each trial is one chat request with a fixed system prompt ("You are an assistant that
answers the user's request by calling a tool. The available tools are listed in the tool definitions.
Call the one tool that best fulfils the request."), the query as the user turn, and the K tools as
function definitions in the request's tool list, in list order, with tool choice left to the model.
This is the only presentation format in version 1. Requests are sent through OpenRouter with the
upstream provider pinned and fallbacks disabled, with each provider's default temperature and
reasoning setting and a 1,024-token output limit (`src/clickmodels/harness.py`).

## 3.4 Design

**Positions.** Positions are 1-based. Positions 1–5 are separate cells; for K = 20, positions 6–10,
11–15 and 16–20 form bins b1–b3, and within a bin the trial's position is drawn uniformly. A list of
K = 5 has 5 cells and a list of K = 20 has 8.

**Difficulty tiers.** At the *hard* tier all K − m distractors are near-misses; at the *50%* tier half
of them (rounded down) are near-misses and the rest far distractors. Within a trial the capable tool is
one of the family's five, drawn with the trial's seed, and the distractors are drawn and ordered with
the same seed.

**Seeds.** Every trial's seed is the first 8 bytes of SHA-256 over the master seed (20261027) and the
trial id, so any trial can be regenerated on its own (`src/clickmodels/lists.py`).

**E0, the pilot.** 100 queries from one family; K ∈ {5, 20}; hard tier; the single capable tool in
every cell (5 + 8 = 13 cells): 1,300 trials per model.

**E1, the minimal experiment.** 100 queries from each of two families; K ∈ {5, 20}; the single
capable tool in every cell at both the hard and 50% tiers, twice per cell at the hard tier (each
placement with its own seed, so a fresh draw of the capable tool, the distractors and their order) and
once at the 50% tier; plus, at the hard tier, one *swap pair* per query and K: two capable tools A and
B placed in two cells and then exchanged, with the same distractors in the same slots, so the
A-versus-B odds identify the difference of the two cells' position effects whatever the distractors.
Cell pairs are dealt to the queries of each family in a hashed order so each pair is used about
equally often. That is 8,600 trials per model. The second hard-tier placement was added before E0
because a simulation on synthetic agents (`scripts/07_power_h1.py`) found one placement per cell with
100 queries per family underpowered for H1's MAE ≤ 0.05 criterion; the bootstrap still resamples
queries, so the repeats add precision only to the extent queries differ little.

**Models.** E0: Claude Haiku 5.5, Claude Sonnet 5.5 and Qwen3.5-9B. E1–E3: Claude Sonnet 5.5, GPT-5 mini
and Qwen3.5-9B. Qwen3.5-9B replaces the planned Qwen3-8B, which OpenRouter does not serve; it is
called through OpenRouter pinned to DeepInfra's unquantised (bf16) endpoint with fallbacks off. The version string each provider returns is recorded on the first call and checked on
every call; trials from a changed version are analysed separately, never pooled.

## 3.5 Outcomes

Each response is parsed from its structured fields only (`src/clickmodels/parse.py`), in this order:
*missing* (no response after the first attempt and three retries with backoff; excluded and counted);
*refusal* (the provider's refusal field or a content-filter stop); *invalid* (more than one tool call,
or a name not in the list); *chosen* (exactly one call to a listed tool, recorded by position); and
*no call* (anything else, including text that declines in words). A trial is *correct* if the chosen
tool is capable. No call, refusal and invalid count as not correct in accuracy and are left out of the
choice-model likelihood; their rates are reported per model and cell.

**Accuracy on shuffled lists** is the mean of per-cell accuracy weighted by the share of the K
positions each cell covers (1/5 per cell at K = 5; 1/20 for each of positions 1–5 and 5/20 for each
bin at K = 20). This equals the expected accuracy if the capable tool were placed uniformly at random.

## 3.6 Choice model

For a trial with listed tools i = 1…K, chosen-outcome trials are modelled by a conditional logit

  P(i | list) = exp(v_i) / Σ_j exp(v_j),  v_i = u · 1[i capable] + β_pos(i),

with β_1 = 0, one β per position 1–5 and per bin, and all distractors of a tier sharing utility 0.
The capable-tool utility u is estimated per model × family × K × tier. The model is fitted by maximum
likelihood (L-BFGS-B, `src/clickmodels/choice.py`) and checked against `statsmodels`'
`ConditionalLogit` on the same data. Intervals are 95% percentile bootstrap intervals that resample
queries with all their trials (B = 2,000, seed fixed per analysis).

A curve is *non-flat* if at least one of β_2…β_5 has an interval excluding 0. Its *spread* is
max_k β_k − min_k β_k over positions 1–5, reported with its interval.

**Comparison models.** We compare the position model with three others, each a distribution over the
K listed tools fitted and scored on the same trials (`src/clickmodels/compare.py`): *relevance-only*
(all β = 0); a *position-based model* (PBM) in which tool j is examined with probability θ_cell(j) and
then taken with probability α (one α for capable tools and one for distractors), conditioned on
exactly one tool being taken, so P(j) ∝ q_j / (1 − q_j) with q_j = θ_cell(j) α_j (a PBM merely
renormalised over the list would be the conditional logit itself, with β = log θ); and a *cascade*
model, in which the agent reads top-down and takes tool j with probability α_j, conditioned on taking a
listed tool. They are scored by log-likelihood on a seeded 20% of queries held out from fitting. This
comparison is secondary and decides no hypothesis. As a robustness check, the logit is refitted with
query random intercepts on u, u_q = u + σ z_q with z_q ~ N(0, 1) shared by all of a query's trials,
by maximum marginal likelihood with 20-node Gauss–Hermite quadrature (`src/clickmodels/mixed.py`);
we report its β, spread and σ beside the main fit, as point estimates.

## 3.7 Decision rules

**E0.** A model is *stop-type* if all 13 of its cells have accuracy ≥ 0.95, or if at each K its
spread is below 0.2 and its curve is flat. If all three models are stop-type, a harder variant
(two capable tools with close requirement coverage) is run under its own budget approval, and if that
is stop-type too, the study stops with a negative result. The study *proceeds* if at least one model
has shuffled-list accuracy in [0.3, 0.9] and a non-flat curve at the same K. Any other outcome goes to
the author before further spending.

*Identification guard (deviation, 2026-11-07, after E0).* A curve with fewer than 5 × (cells − 1)
position-informative choices (a choice of a tool that is not capable, or any choice in a list with
two capable tools) is reported *not identified*: it is never non-flat and cannot make a model
stop-type through the flat branch. With one capable tool and no wrong choices the likelihood does not
depend on β, which is what E0 met.

*Harder variant, E0b (deviation, 2026-11-07, before its first call).* E0's queries and 13 cells, one
trial per query and cell, each list with two capable tools: A in the trial's cell and B at a uniformly
drawn other position, the rest near-misses. Per model and K: a likelihood-ratio test of the position
logit against relevance-only, and the share of capable choices that went to the earlier of the two
tools, with a query-bootstrap interval. *Position found* at K: identified, test p < 0.05/6 and spread
≥ 0.2. *Stop-type*: at each K identified, p ≥ 0.05/6 and the earlier-tool share's interval inside
[0.40, 0.60]. All three stop-type: stop with the negative result. Any position found: the author
decides how E1 goes on. E0's per-β flatness rule is reported but does not decide E0b, because at this
size it misclassifies flat synthetic agents too often (`scripts/14_e0b_decision_check.py`).

**H1 (transfer).** For each model, K and tier, β is fitted on family A; on family B, β is fixed to A's
estimate and only u_B is fitted. The predicted share of the capable tool at positions 1–5 is compared
with B's observed share (over B's single-capable trials with a chosen listed tool), and the mean
absolute error is averaged over the two directions A → B and B → A. A model *passes* at (K, tier) if
its shuffled-list accuracy is in [0.3, 0.9] in both families, the MAE is at most 0.05, and the curve
fitted on both families pooled is non-flat. It *supports* H1 if it passes at the hard tier for every K
whose hard-tier accuracy is in that window, with at least one such K (the 50% tier is used the same
way if no K is in the window at the hard tier; a model in the window at neither tier counts as not
supporting). H1 holds if at least half the models support it. Because the MAE on shares is
insensitive to the steepness of the curve when accuracy is high (a curve twice as steep often passes
in simulation), the per-family difference β_A − β_B in every cell, and the difference of the two
spreads, are reported beside it with a 95% bootstrap interval that resamples queries within each
family; they are descriptive and do not decide H1.

**H1b (close calls).** At K = 5, with families pooled, Δ = spread_hard − spread_50, with a joint
query bootstrap. A model supports H1b if Δ > 0 with an interval excluding 0; H1b holds if more than
half the models support it.

**H3 and H4** follow the preregistration (E2: rankers at precision@1 p ∈ {0, 0.2, …, 1.0} at K = 10,
with the predicted crossover's file hash committed before any E2 call; E3: a 15-round re-ranking loop
with five ranker arms, run counts set by a pre-simulation). They are described in full once their
designs are built.

## 3.8 What is fixed in advance

Hypotheses, thresholds, position bins, the family split, the near-miss rule, the description rules,
the system prompt and the outcome rules were committed before the first model call; the commit hashes
are listed in the supplement. E0 and E1 are exploratory and their queries are not reused in E2 or E3.
After E0, the preregistration changes only in its dated "Deviations" section, and every deviation is
reported. Every number in the results is produced by a script in the repository from a logged run;
analyses not in the preregistration are labelled exploratory.
