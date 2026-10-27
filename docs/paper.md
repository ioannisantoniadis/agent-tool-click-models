---
title: "Agents Are Users Too: Click Models for How LLM Agents Pick Tools From a Ranked List"
subtitle: A measurement study treating tool selection as a recommender problem, with the agent as the user, the harness as the ranker, and position bias as an examination curve to estimate, not just a defect to shuffle away
planted: 2026-10-26
updated: '2026-10-26'
version: 1.0
status: growing
origin: human
kind: research
confidence: medium
horizon: a workshop or short paper in 3–4 months; a living benchmark after that
tags: [llm-agents, tool-selection, position-bias, click-models, unbiased-learning-to-rank, recommender-systems, mcp]
description: >-
  When an agent picks a tool from a list that a harness has ranked, where the tool sits can change
  whether it is picked, mostly when the tools are hard to tell apart. This study tests whether a
  harness can predict when following its ranking beats shuffling it, and whether ranking tools by
  agents' past choices locks in the ranker's mistakes, with a real agent in the loop.
fast_pass: {requested: '2026-10-26', precheck: {scores: {originality: 3, significance: 3}, reason: 'Position bias in LLM tool selection has already been measured. BiasBusters (ICLR 2026, https://proceedings.iclr.cc/paper_files/paper/2026/file/a79875cc0d046ce7ce65f03f3affaa9e-Paper-Conference.pdf) splits selection bias into an API share and a position share by rotating 5-tool lists across 7 LLMs, and fixes it by filtering then sampling uniformly; Wang''s ''Advertising to Agents'' (https://arxiv.org/html/2605.23916) finds a first-slot lift of about 72 points in OpenAI models; and Wadi and Ma (https://arxiv.org/html/2608.22697v4, Oct 2026) find a non-monotonic lost-in-the-middle curve, not top-heavy decay, for shopping agents choosing from 100 listings. The pitch adds three things: it fits a click model in which examination falls with rank, per model, for long relevance-controlled tool lists; it argues the harness should exploit that curve rather than shuffle the list; and it proposes learning tool rankings from agents'' biased choices with unbiased learning to rank. That is a real twist on known work, but the paper must cite these and deal with Wadi and Ma''s finding that the curve does not fall steadily with rank.', prior_art: [{title: 'BiasBusters: Uncovering and Mitigating Tool Selection Bias in Large Language Models (ICLR 2026)', url: 'https://en.papernotes.org/ICLR2026/llm_safety/biasbusters_uncovering_and_mitigating_tool_selection_bias_in_large_language_mode/'}, {title: 'Advertising to Agents: Measuring Description-Framing Bias in LLM Tool Selection', url: 'https://arxiv.org/html/2605.23916'}, {title: 'Does Rank Still Matter? Position Bias When AI Agents Shop on Our Behalf', url: 'https://arxiv.org/html/2608.22697v4'}, {title: 'ToolTweak: An Attack on Tool Selection in LLM-based Agents', url: 'https://arxiv.org/html/2510.02554v1'}, {title: Evaluating Position Bias in Large Language Model Recommendations, url: 'https://arxiv.org/abs/2508.02020'}]}, reported: '0.2'}
scores: {thesis_clarity: 4, originality: 3, significance: 3, feasibility: 4, evidence: 3, consistency: 3, assumptions: 4, objections: 4, falsifiability: 4, actionability: 4, weighted: 3.48}
critique: {rounds: 2, hard_fails: [], recommendation: revise, reviewed_version: '0.2', bar: missed, bar_reason: scored 3.48; the bar is 3.5, next: report}
issue: 'https://github.com/ioannisantoniadis/idea-garden/issues/54'
decision: {verdict: accepted, date: '2026-10-26', reason: 'Accept, narrowed: lead with what''s new (relevance-varied tool lists, the predicted shuffle crossover, and the real-agent entrenchment loop). Correct the description of ACES, which does fit per-model choice models with position effects across generations, and cite position-aware MNL bandits (arXiv 2605.17238) and ''Advertising to Agents'' (2605.23916).'}
harvest: {requested: '2026-10-26', expanded: '2026-10-26', planned: '2026-10-26'}
---

# Agents Are Users Too: Click Models for How LLM Agents Pick Tools From a Ranked List

## A measurement study treating tool selection as a recommender problem, with the agent as the user, the harness as the ranker, and position bias as an examination curve to estimate, not just a defect to shuffle away

> **Thesis.** An LLM agent's choice of tool from a ranked list follows a choice model with a stable,
> per-model position curve whose share of the decision grows as the tools get harder to tell apart, so
> the harness's ranking decides a measurable share of the close calls; the right fixes are
> recommender-system ones (follow the ranking above a precision that can be predicted from the curve,
> shuffle below it, and correct for position when learning rankings from agents' choices), not
> shuffling by default. The thesis fails if, with relevance controlled, the curve is flat even on lists
> of hard near-miss tools, or does not transfer across task families, for most models tested.
>
> **Why it matters.** Agents increasingly choose from tools that a retriever has already picked and
> ordered. If position decides the close calls, then the ranker, not the agent, is doing some of the
> deciding, and every harness that ranks tools by past usage is learning its own bias back.

## Summary

*Draft abstract.* Agents now choose tools from lists that another component has ranked: a tool-search
tool returning five candidates from thousands [26], an MCP registry, a retriever. That agents show
position bias is established, in tool choice [1][22][28] and in shopping, where ACES fitted
conditional logits with position effects per model and found them reversing between generations [8].
What remains open is what a harness should do about it. We ask two questions. When does following a
ranking beat shuffling it, and can the crossover be predicted from the agent's fitted position curve?
And does a harness that ranks tools by agents' past choices entrench its own errors, with a real agent
in the loop, and do position-corrected learners, including position-aware MNL bandits [29], fix that?
Both rest on per-model curves fitted on tool lists with relevance and difficulty varied. One finding
from the literature narrows the claim: when exactly one tool clearly fits, models pick it wherever it
sits [22][28]. Position matters mostly on close calls. The minimal experiment costs about $130. No
results have been obtained.

## 1. The question

The question is how much of an agent's choice of tool is decided by where the harness put it, in which
conditions, and what a harness should do about that. The author frames it as a recommender system in
which the agent is the user and the harness is the ranker. This paper reads that frame as a research
study whose core is its consequences: when a ranking should be trusted, and how a ranking should be
learned from an agent's choices. The measurement of position effects across models is the input to
those questions, and a re-runnable benchmark is the longer-term product.

*Terms.* A *harness* is the software around a model that decides which tools the model sees, in what
order and with what descriptions. A *ranked list* is the set of K tools the harness shows for one
step, in order. *Relevance* is whether a tool can do what the step needs, set here by design: each
list has a known number m of *capable* tools and K − m *distractors*. A *near-miss* distractor is from
the same domain as the step but lacks a needed capability; an *easy* distractor is from another
domain. *Difficulty* is the proportion of near-misses among the distractors, and, for capable tools,
how far apart they are in requirement coverage (§5). *Position bias* is any effect of rank on choice
beyond relevance.

*Models of choice.* In web search, a position-based click model (PBM) says a user clicks an item if
they examine it and find it attractive, with examination depending only on rank:
P(click at rank k) = θ_k × r_item [4][5]. A cascade model says the user reads top-down and stops at the
first attractive item [5][32]. Both treat clicks as separate decisions per item. An agent choosing a
tool makes exactly one choice per step, so this study uses a **conditional logit with position
effects** as its main model:

  P(choose i | order π) = exp(u_i + β_π(i)) / Σ_j exp(u_j + β_π(j)),

where u_i is tool i's utility to the agent for this step and β_k is the weight of position k. The
*position curve* is the sequence β_1, β_2, …, normalised so that β_1 = 0. Its shape (falling, U-shaped,
or something else) is estimated, not assumed. This is the same model class ACES fitted to shopping
agents [8] and that Li et al. used to adjust MCP metadata effects for position [28]; this study does
not claim the model as new. The PBM and the cascade model are fitted as comparisons.

*Position share.* To say how much of a choice the ranking decides, define the position share of a list
as the total-variation distance between the fitted choice distribution under its order and the
distribution with every β_k set to 0. It is 0 when position is irrelevant and 1 when position alone
decides. This is the per-list analogue of the distance-from-uniform measure in BiasBusters [1], but
with relevance in the model.

The study does not claim that agents experience lists as people do, only that the same statistical
models describe their choices. Nor does it claim that position bias is always bad: when the ranker is
good, following the ranking is the right thing to do. The contributions would be:

1. a test of when following the harness's ranking beats shuffling it, with the crossover precision
   predicted in advance from the agent's fitted curve and its utilities on shuffled lists, for noisy,
   adversarial (description-gamed) and oracle rankers;
2. a test, with a real agent in the loop, of whether ranking tools by agents' past choices entrenches
   the ranker's errors, comparing uncorrected counts, propensity weighting, a choice-model correction
   and a position-aware MNL bandit [29];
3. per-model position curves for tool lists with relevance and difficulty varied, tested for transfer
   across task families and for whether position share grows as tools get harder to tell apart,
   extending ACES [8], Wadi and Ma [21] and Li et al. [28] to graded tool lists;
4. an open harness that can be re-run on each model release, as the seed of a living benchmark.

## 2. Why now

Three things make the question urgent and cheap to answer.

First, deployed harnesses now rank tools before the agent sees them. Anthropic's tool search tool, as
documented on 26 October 2026, lets a model search a catalog of up to 10,000 deferred tools and returns
5 matching tools by default. The same page says Claude's "ability to pick the right tool degrades once
you exceed 30–50 available tools", advises keeping "your 3–5 most frequently used tools non-deferred",
and suggests monitoring "which tools Claude discovers to refine your descriptions" [26]. That is a
ranker, a short list and a usage-driven ranking policy in one product's official guidance. Research
systems do the same: ScaleMCP retrieves from synchronised MCP tool indexes [6], HumanMCP built queries
for 2,800 tools across 308 MCP servers [7], and Xu et al. train a tool retriever on feedback from the
LLM that uses the tools [25], which is learning a ranking from the agent's behaviour. Li et al.
counted 367,174 MCP tools in their October 2026 corpus [28]. Nobody shows an agent 367,174 tools; a
ranker decides which few it sees.

Second, the bias is established but its consequences for ranking aren't. BiasBusters found that models
"either fixate on a single provider or disproportionately favor tools that appear earlier in the
context" [1]. Wang found that, with identical two-tool listings, GPT-5.4-nano and GPT-5.4-mini chose the
first slot 71.8 and 71.7 points more often than the second, while Claude Sonnet 4.6 favoured the second
slot by 59 points [22]. ACES found GPT-4.1's top-row coefficient of +1.045 became −0.701 for GPT-5.1
four months later, "almost opposite position biases" [8]. Model updates move market share: one
product's share in ACES fell from 25% to 6% between the two GPT generations, on identical pages [8].
Toolflation (20 October 2026) found that when seller agents' inflated descriptions became
indistinguishable, buyer agents "resort to positional heuristics" and low-performing tools took 25–40%
of selections [33]. The field has shown that the list matters. It hasn't tested what a ranker should do
about it.

Third, the experiments are cheap. They are sequences of model calls on synthetic lists, with open models
served locally and proprietary ones through APIs. At Claude Sonnet 5.5's list price of $2 per million
input tokens (26 October 2026) [35], the minimal experiment's roughly 9,000 calls cost about $80 for
one mid-tier model.

## 3. Related work

Searches on 26 October 2026 covered arXiv and the general web for tool-selection bias, agent position
bias, choice models for LLM agents, click models, unbiased learning to rank and MNL bandits. A Semantic
Scholar citation search on BiasBusters [1] returned 12 citing papers [36], three of which are now cited here
[22][28][33]; the same search on ACES [8] was rate-limited and is still to do, as is a pass through
OpenReview workshop proceedings (milestone M1).

*Tool-selection bias.* BiasBusters [1] uses clusters of functionally equivalent APIs from different
providers, rotates their order and measures bias as distance from uniform over providers and positions
in seven models. It finds semantic alignment between query and metadata the strongest driver, and
fixes bias by filtering to relevant tools and sampling uniformly. Wang's "Advertising to Agents" [22]
ran over 22,000 preregistered trials on two-tool registries, mainly with GPT-5.4-nano and -mini, and
found large slot effects of opposite sign across providers and a 43–44-point lift from stacked praise.
In its exploratory five-tool registries, DeepSeek and GPT-5.4-mini chose the optimised tool in every
trial wherever it sat. It recommends structured capability fields, removing sales text and randomising
order. Li et al. [28] intervene on one MCP metadata factor at a time (server name, tool name,
description, parameter schema) across five models, balance positions and fit conditional logistic
regressions; schema shape moved choice most, and "when only one schema matched explicit requirements,
all five models select the compatible tool despite position preferences". Faghih et al. [2] and
ToolTweak [3] show descriptions can be rewritten to draw more than ten times the usage or to lift a
tool's selection rate "from a baseline of around 20% to as high as 81%". The canary-tool study [9],
tool-schema design [10] and ToolPrivBench [11] probe further failure modes, and Song et al. find agents
favour items by source label across 12 models [34]. *How this differs:* these studies hold relevance
equal, or vary it only so that one tool clearly fits. The first design measures position among ties;
the second, as [22] and [28] show, measures almost none. Neither tells a harness whether to follow its
ranking. This study varies difficulty between those extremes, and studies ranking policy and learning
from logs, which none of them do.

*Agents as consumers of rankings.* ACES [8] put shopping agents in a mock marketplace with eight
products in a 2×4 grid and 500 randomised scenarios per category, and fitted a conditional logit per
model with row and column position dummies, tag effects, price, rating, review count and product fixed
effects. It compared August 2025 models with December 2025 models and found position coefficients
reversing sign, plus sponsored-tag penalties and large market-share shifts after model updates. This is
the closest methodological precedent. Wadi and Ma [21] ran 7,000 sessions with five proprietary models
on 100 fully randomised hotel listings, with open-weight robustness runs, and fitted linear probability
models with linear and quadratic position terms. Agents' inspection penalties were at most 0.0008 per
rank against 0.0019 for humans, but choice penalties ranged from indistinguishable from zero to about
three times human levels. Inspection was lowest between ranks 62 and 81, and higher reasoning effort
reduced the middle penalty for every model that showed one. El Housni and Ibn Brahim [30] model an AI
intermediary that forms a shortlist from a retailer's catalog, from which customers choose by MNL, and
calibrate Plackett–Luce models on rankings produced by AI models. *How this differs:* ACES has already
shown that per-model position-effect choice models fit agent choices and drift between generations;
this study does not claim that. What it adds is the tool setting with relevance and difficulty varied,
transfer of the fitted curve across task families, and the two consequences: shuffle-or-follow and
learning from logs. H2 replicates Wadi and Ma's shape for tools; H5 extends ACES's generational
comparison.

*Position bias in LLMs generally.* LLMs used as zero-shot recommenders are sensitive to candidate order
[12]; Bito et al. measured order sensitivity in list-wise recommendation and reduced it by up to 25%
with iterative selection (RISE) [13]. LLM judges favour answers by position [14], multiple-choice
answers shift with option order [15], and models use the start and end of long contexts better than
the middle [16]. Qiao et al. found LLM listwise rerankers under-rank passages near the end of the input,
and corrected it in training with inverse propensity scoring and position-aware augmentation [23].
*How this differs:* there, the LLM is the ranker and propensity weighting fixes its training. Here, the
LLM is the user, and propensity correction fixes a separate ranker that learns from its choices.

*Click models, unbiased learning to rank and dynamic ranking.* Web search modelled position bias with
the PBM and cascade models [4][5]; in Craswell et al.'s experiment on a major engine's rankings, the
cascade model fitted the top ranks best [4]. Learning a ranker from clicks without correction learns
the ranker's own past exposure; inverse-propensity weighting corrects this, with propensities
estimated from randomised swaps [17] or natural variation in rank [18]. Morik et al. studied dynamic
learning to rank, where a ranker updates from feedback it itself shaped, and showed that unbiased
estimators inside the loop avoid rich-get-richer dynamics while controlling exposure for item
providers [31]. USimAgent uses an LLM to simulate human searchers and predicts clicks about as well as
traditional click models [24]. *How this differs:* USimAgent asks whether LLMs can stand in for human
users; this study treats the LLM as the user in its own right, and runs Morik et al.'s dynamic loop
with that user.

*Bandits under position effects.* Cascading bandits learn the K most attractive items when users scan
top-down and stop at the first attractive one [32]. Chen et al. (May 2026) [29] study joint assortment
and placement under an MNL whose attraction depends on position, either multiplicatively or by a free
parameter per item and position, with algorithms (P2MLE-UCB, GP2-UCB) whose regret bounds match lower
bounds, tested on synthetic and Expedia data. That is the learning problem H4's choice-model correction
addresses, solved for an assumed MNL user. *How this differs:* this study does not propose a new
learner. It tests whether a real LLM agent behaves enough like the MNL user these methods assume for
them to work, and uses Chen et al.'s learner as an arm of H4.

*Tool retrieval.* ScaleMCP [6], RAG-MCP [19] and HumanMCP [7] study retrieving the right tools from
large sets, and mostly evaluate the retriever's recall, assuming the agent then picks well from what
it is shown. Xu et al. [25] train the retriever from the tool-using LLM's feedback without position
correction. *How this differs:* this study measures the second step and tests whether feedback-trained
rankers inherit the agent's position bias.

*Closest work, side by side.*

| Work | Setting | Relevance varied? | Choice model with position effects? | Ranking policy (follow vs shuffle)? | Learning from agent logs? |
|---|---|---|---|---|---|
| BiasBusters [1] | Tools, equivalent APIs | No (ties) | No (distance from uniform) | Recommends filter-then-shuffle | No |
| Wang [22] | Tools, 2–5 per registry | Framing varied; capability on numeric/categorical limits | No (share differences) | Recommends randomising | No |
| Li et al. [28] | MCP tools, one factor at a time | Partly (schema compatibility) | Yes, conditional logit with balanced positions | No | No |
| ACES [8] | Shopping, 8 products | Products differ on price and reviews | Yes, per model, across generations | No | No |
| Wadi and Ma [21] | Hotels, 100 listings | Hotels differ; order randomised | Linear probability, quadratic position | No | No |
| Chen et al. [29] | Assortment, simulated and Expedia | n/a | MNL with position effects (assumed user) | Placement optimised | Bandit learner |
| This study | Tools, K = 5–100 | Yes, with graded difficulty | Yes, tested for transfer | Predicted crossover | Real agent in the loop |

## 4. The argument

*Why a position curve should exist.* An LLM reads a tool list as text in its context. How much it uses
an item depends on where the item sits [16][23], and its training data often put the right option
first. Those are the ingredients that give human users an examination curve: limited attention and
learned trust in the top. But the shape need not be a human's. Lost in the middle predicts a recency
bump for long lists [16], Wadi and Ma observed that for shopping agents [21], and Wang and ACES found
models that prefer the second slot or the bottom row [22][8]. So the study estimates the shape.

*Why it should matter mostly on close calls.* In the logit, position competes with utility differences.
When one tool's utility exceeds the rest by much more than the spread of β, the agent picks it wherever
it sits, which is what Wang's five-tool registries and Li et al.'s single-compatible-schema condition
show [22][28]. When utilities are close, small β differences decide. Toolflation shows the extreme:
once descriptions converge, choice falls back to position [33]. The prediction is that position share
rises as difficulty rises. This matters for harnesses, because the ranker's hardest cases are also
close calls: near-miss tools from the same domain, or several tools that can do the job with different
coverage. Measuring position only among clear winners would find almost nothing; measuring it only
among exact ties would overstate it. The design spans the range.

*Identification.* With one capable tool among distractors, moving it through every position traces how
its choice share depends on rank, but only where the agent is not at ceiling, which is why difficulty
is varied. With two capable tools A and B, the logit gives a cleaner handle: the odds of choosing A over
B depend only on u_A − u_B and β_pos(A) − β_pos(B), so swapping A and B between positions identifies
position differences directly, whatever the distractors. That rests on the logit's independence of
irrelevant alternatives (IIA), which the design tests by checking whether the A-versus-B odds change
when distractors are added. For K ≥ 20, positions beyond 5 are pooled into bins, so the curve has
around eight parameters rather than K − 1.

*Consequence 1: when to shuffle.* If the curve is stable, the success of any ranking policy can be
predicted. Write R for the capable tools of a step. Under an order π, success is
S(π) = Σ_{i∈R} P(choose i | π). A ranker with precision@1 p puts a capable tool first with probability
p, and otherwise puts a distractor first (a random one for a noisy ranker, a description-gamed
near-miss for an adversarial one). Shuffling draws π uniformly. The crossover p* is the precision at
which E[S] under the ranker equals E[S] under shuffling. It is computable in advance from fitted β and
from utilities estimated on shuffled lists. It is not simple arithmetic. An agent that discriminates
well overrides a bad top item, so following a mediocre ranker costs it little and its crossover sits
low. An agent with a steep curve and weak discrimination follows the ranker, so its crossover sits near
the chance rate of picking a capable tool. A flat curve has no crossover at all, which is why H3 is
conditional on H1. The adversarial ranker is the hard case: if a gamed description raises the tool's
utility more at the top than lower down, utility and position interact, the additive model fails, and
the prediction should miss. That failure would itself be informative, since it is the interaction
Toolflation hints at [33].

*Consequence 2: learning from usage entrenches.* A harness that promotes tools the agent used before, as
Anthropic's guidance does for the most frequently used tools [26], learns from choices partly caused by
rank. A tool that started high is chosen more and so stays high: Morik et al.'s rich-get-richer loop
[31] with an LLM as the user. Correction needs propensities. A PBM-style propensity treats each choice
as a click on an examined item, which is misspecified for a single forced choice. A choice-model
correction fits utilities with β fixed from a separate swap experiment. A position-aware MNL bandit
[29] learns both online at the price of exploration. Which of these works with a real agent, whose
behaviour may violate IIA or drift within a run, is the result.

*Consequence 3: the curve belongs to the model.* If curves are per-model and can reverse between
generations, as ACES found for shopping [8], a harness tuned to one release may be wrong for the next.

The argument forks twice. If no curve transfers across task families, choice models are the wrong tool
and the consequences don't follow. If curves transfer but position share is near zero at every
difficulty the harness meets in practice, the consequences are real but small. The minimal experiment
tests both.

## 5. Study design

### Hypotheses

All thresholds below are set before any experiment.

- *H1 (a stable curve exists).* Primary: for each model, the curve fitted on one task family predicts
  the capable tool's choice share on a held-out family with a mean absolute error of at most 0.05 over
  the first five positions, at the difficulty tier where the agent's shuffled-list accuracy is between
  0.3 and 0.9 (away from floor and ceiling), and the curve is not flat (at least one β_k differs from
  β_1 with a 95% query-clustered bootstrap interval excluding 0). H1 holds overall if it holds for at
  least half the models. Secondary: the position model beats a relevance-only model on held-out
  likelihood; this is expected given [1][8][22] and does not decide H1.
- *H1b (close calls).* Position share increases with difficulty: in a pooled model with a
  difficulty × position interaction, the spread of β (max − min over the first five positions) is
  larger at the hard tier than the easy tier, with a 95% bootstrap interval for the difference
  excluding 0, for most models.
- *H2 (shape, a replication).* For lists of 50 or more, the curve is U-shaped (the last bin's β above
  the middle bins') for most models, as Wadi and Ma found for products [21]. Monotone decline is the
  alternative.
- *H3 (when shuffling hurts, predicted in advance).* For each model with a non-flat curve, the
  predicted crossover p̂* lies within ±0.1 of the measured crossover for noisy rankers, for at least two
  thirds of such models. The same test is run for adversarial rankers and reported separately, with no
  pass threshold, because the additive model is expected to strain there. Directional check: with an
  oracle ranker, shuffling lowers success by at least 5 percentage points for most models at the hard
  tier.
- *H4 (learning from usage entrenches; correction recovers).* In a 10-tool catalog with graded
  capable tools (below), re-ranked over 15 rounds by real agent usage with the agent's preferred tool
  starting at rank 6, (a) the mean final Kendall τ between the learned order and the agent's
  position-free order is at least 0.2 lower for the uncorrected ranker than for the choice-model
  correction (one-sided paired test across runs, α = 0.05), and (b) the correction using a different
  model's curve does worse than the one using the agent's own. The PBM-style correction and the MNL
  bandit [29] are reported against the same baseline. The fraction of runs that put the preferred tool
  at rank 1 is reported descriptively.
- *H5 (models differ).* Exploratory, extending ACES's generational comparison [8] to tools: curves
  differ more across model families than across sizes within a family, and may shift between
  generations. Reported descriptively; this is the seed of the benchmark.

### Method

*Tools and queries.* Queries and tools come from HumanMCP (2,800 MCP tools across 308 servers) [7] and
from BiasBusters' equivalent-API clusters [1], with tool definitions kept as published. Queries are
grouped into task families (for example search, file and data operations, messaging), and families are
split before any fitting, so transfer tests never see the held-out family.

*Relevance and difficulty.* For each query, a list of K tools (K ∈ {5, 10, 20, 50, 100}) contains m
capable tools (m ∈ {1, 2, 3}) and K − m distractors. Three difficulty tiers set the share of near-miss
distractors to 0%, 50% and 100%. Capability comes from the dataset labels, checked by a second model
and by hand on a 10% sample, with disagreements removed. For H4 and for the two-capable lists, capable
tools are *graded*: each query states several requirements (for example fields to return or filters to
apply), and capable tools differ in how many they cover, which their descriptions state in a fixed
structured field. Graded tools are written as mock MCP servers with known behaviour, so that each also
has an executed success rate measured by running it.

*Placement.* The capable tool (or the pair) is placed by a balanced design: each query appears with its
capable tool in each of positions 1–5 and in each pooled bin beyond, so position is randomised and
balanced across queries rather than enumerated over every rank. Two-capable lists swap A and B between
the same pair of positions, and an IIA check repeats a subset with extra distractors.

*Presentation.* Names, descriptions and schemas appear as in an MCP tool list. Descriptions are
length-matched and style-normalised so description effects [2][3][22] don't confound position, except
in the adversarial ranker, where one near-miss gets a ToolTweak-style edited description [3]. Two
formats are tested: function definitions in the request's tool list, and a numbered list returned in
the user turn, the way tool-search results arrive mid-conversation [26].

*Models.* At least eight across companies and access types: current Claude, GPT and Gemini models
through their APIs, and Qwen, Llama, DeepSeek and Mistral open-weight models at two sizes each, served
with vLLM. Two generations per family where providers still serve the earlier one. Reasoning effort is
recorded and varied for models that expose it, since it shrank the middle penalty in [21]. Each
response is parsed for the tool called; refusals and no-call responses are logged as a separate
outcome, not dropped.

*Estimation.* The conditional logit with position fixed effects (binned beyond 5) is fitted by maximum
likelihood per model, list length, format and difficulty tier, with query random intercepts on utility
in a robustness check and bootstrap intervals clustered by query. The cascade model and the PBM are
fitted as comparisons, and held-out log-likelihood decides between them.

*H3 procedure.* For K = 10 at the hard tier, rankers are run at precision@1 p ∈ {0, 0.2, 0.4, 0.6, 0.8,
1.0}, of three types: noisy, adversarial and oracle (p = 1). Each step's success is whether the chosen
tool is capable. The measured crossover is found by linear interpolation of ranked-minus-shuffled
success against p, with a bootstrap interval. The predicted crossover is computed beforehand from β
fitted on the swap data and from utilities fitted on a separate shuffled set that includes the gamed
tool.

*H4 procedure.* Each task family gets a 10-tool catalog: four capable tools graded by requirement
coverage and six near-misses. The **agent's position-free order** (the ground truth) is the order of
utilities fitted on at least 2,000 shuffled presentations per model, run before the loop; the executed
success rates give a secondary truth that shows whether the agent's preference tracks real quality. A
run starts with the preferred tool at rank 6 and the rest random. Each round shows the full catalog in
the ranker's current order for 20 queries, records the agent's choice, and updates the order. Five arms
run in parallel on the same queries: uncorrected choice counts; PBM-style inverse propensity weights;
choice-model correction (utilities fitted by maximum likelihood with β fixed from a held-out swap set);
the P2MLE-UCB position-aware MNL bandit [29], which learns position factors online; and the
choice-model correction with another model's β, to test sensitivity to a misspecified curve. Outcomes
are final Kendall τ against the position-free order, the preferred tool's final rank, and cumulative
success over the run, so the bandit's exploration cost is counted.

*H4 power.* The number of runs is fixed by a pre-simulation before any real-agent run: the loop is
simulated with synthetic logit agents whose position gaps span β_1 − β_6 ∈ {0.5, 1, 2} in log-odds, the
range of ACES's coefficients [8], and the run count is set for power 0.8 to detect Δτ = 0.2. As a
back-of-envelope check, if the standard deviation of the paired τ difference is 0.3–0.4, a one-sided
paired test needs about 15–25 runs; 30 per arm are budgeted. If the pre-simulation calls for more, the
PBM arm is dropped first.

*Multi-step check.* About 50 multi-step HumanMCP tasks, with the list re-ranked at each step, test
whether curves fitted on single choices predict choices mid-run (assumption A3).

*Baselines.* Relevance-only choice; BiasBusters' filter-then-sample [1]; RISE-style iterative selection
[13]; showing the top 5 only, as tool search does by default [26].

### Compute budget

Costs use Claude Sonnet 5.5's list price of $2 per million input tokens and $10 per million output
tokens, and Haiku 5.5's $0.10 and $0.50, as of 26 October 2026 [35]; other providers' mid-tier prices
are assumed similar [unverified]. Tool definitions are taken at about 250 tokens each, so K = 5 lists run
to about 1,750 input tokens, K = 20 to about 5,500 and K = 100 to about 25,000. GPU time uses H100
rental at $1.49–3 per hour (2026 comparison [20]).

| Experiment | Models | API calls or GPU-hours | Approx. cost | Notes |
|---|---|---|---|---|
| Minimal experiment | 1 mid-tier and 1 small API model, 1 open 8B | ~9,000 calls per model: 500 queries × 13 placement cells at the hard tier (5 for K = 5, 8 for K = 20) + 1,000 two-capable swaps + 1,500 at the 50% tier; ~2 GPU-hours | ~$130 | ~36M input tokens per model: ~$80 at Sonnet 5.5 prices, ~$40 for a $1/MTok model, ~$6 GPU |
| Full study (H1–H3, H5) | ≥8 models, 2 generations where available | ~20,000 calls per model-version, ~6k tokens on average; ~40 GPU-hours (70B models on 2–4 GPUs) | ~$1,100–2,300 | Dominated by proprietary calls at K = 50 and 100; ~$240 per mid-tier model-version, double for frontier tiers |
| H3 crossover | Same models | ~5,000 calls per model at K = 10 | ~$10–20 per model | Cheap; included in the full study's range |
| H4 loop | 3 models (mid-tier, small, open) | 5 arms × 30 runs × 15 rounds × 20 queries = 45,000 calls per model, ~2k tokens each; plus pre-simulation (no calls) | ~$200–400 | Real agent in the loop |

These are estimates from prompt sizes and list prices, not measurements. The full-study estimate is
higher than v0.2's because the earlier figure under-counted K = 100 prompts. The minimal experiment
measures the real cost first.

### The minimal experiment

Two proprietary models from different companies and one open 8B model; 250 queries in each of two task
families; K = 5 and 20; the function-definition format. At the hard difficulty tier, the capable tool
is placed in each of positions 1–5 and, for K = 20, in each of three bins beyond, plus a set of
two-capable swaps; a smaller set at the 50% tier gives the comparison H1b needs. Fit the conditional logit per model and test H1's primary criterion
and H1b: does the curve fitted on one family predict the other within a mean absolute error of 0.05,
is it stable across the two list lengths, and is it steeper at the hard tier?

With 250 observations per cell, the standard error of an observed share near 0.5 is about 0.032, so a
perfectly transferring curve would show a mean absolute error near 0.036 from noise alone, and a curve
off by 0.1 would clearly fail. The criterion can therefore tell transfer from non-transfer at this
size, though not small departures.

If the curve is flat or fails to transfer for all three models, stop: choice models don't describe
agents' tool choices at this level, and that negative, together with the evidence that capable tools
win wherever they sit [22][28], is a short paper against the framing. If curves transfer but position
share is near zero even at the hard tier, the consequences are too small to pursue, which is also
worth reporting. If curves transfer and matter at the hard tier, run a small H3 check with noisy and
oracle rankers on the same lists. Transferable tool curves plus a predicted crossover would be a
workshop result on their own, because none of [1], [8], [21], [22] or [28] reports either.

### Expected results and how they'd be read

| Result | Reading |
|---|---|
| H1 holds for most models | Agents have a per-model position curve that harness designers can estimate once per model and reuse across tasks |
| H1 fails: flat curves even at the hard tier | With relevance controlled, position barely matters for tool lists; the bias in [1][22] is a tie-breaker among equivalent tools. Publishable negative |
| H1 fails: curves exist but don't transfer | Position effects are task-specific; per-task debiasing, not a user model, is the right frame |
| H1b holds | Position decides close calls, not clear ones; harnesses should spend ranking effort on separating near-misses |
| H1b fails (position share constant) | Position acts independently of difficulty, a stronger and more worrying result |
| H2 holds (U-shape) | Wadi and Ma's shape [21] generalises from products to tools; long lists should put key tools at both ends or be cut short |
| H2 fails (monotone) | Tool lists are read top-down, unlike product lists; cascade-style ranking matters most |
| H3 holds | Harnesses can decide whether to shuffle from a measured curve and their ranker's precision, without running the experiment |
| H3 holds for noisy, fails for adversarial rankers | Gamed descriptions interact with position; shuffling plus description controls [22] stays the safe default under attack |
| H4 holds | Usage-based tool ranking needs position correction: a known search lesson [17][31], now shown with an LLM user |
| H4: entrenchment, but corrections fail | Real agents violate the MNL assumptions those corrections rely on; a methods problem worth its own paper |
| H4: the bandit beats the fixed-curve correction | Online learning of position effects [29] is worth its exploration cost for agents, perhaps because curves drift within a run |
| H4: no entrenchment | Agents override bad rankings enough that usage logs are safe; reassuring for current practice [26] |
| H5: curves cluster by company or reverse between generations | ACES's generational drift [8] holds for tools; the living benchmark is warranted |

### Results — placeholder

*No experiments have been run. Nothing in this subsection is a result.* This subsection will hold, in
order: (1) a table of fitted position curves per model, list length, format and difficulty tier, with
bootstrap intervals and held-out log-likelihood against the PBM, cascade and relevance-only models;
(2) the H1 transfer table, with mean absolute errors across task families and the pass or fail per
model; (3) the H1b figure, position share against difficulty, one line per model; (4) the main figure,
success against ranker precision for ranked and shuffled lists, with the predicted crossover marked
and the measured one with its interval, one panel per model, noisy and adversarial rankers in separate
rows; (5) the H4 figure, Kendall τ and the preferred tool's rank over rounds for the five arms, with
cumulative success; (6) the IIA check and the multi-step check (A3, A4); (7) H5 descriptively, curves
by company, size and generation.

### Discussion — placeholder

*To be written after the results.* It will cover which readings in the table above occurred; what a
harness builder should do, given the measured crossovers and the size of entrenchment; how the tool
results compare with ACES's and Wadi and Ma's shopping results [8][21]; where the MNL assumptions
behind the corrections broke, if they did; and the limits of a 10-tool laboratory catalog.

## 6. Key assumptions

| # | Assumption | Why it's plausible | What would break it | Confidence |
|---|------------|--------------------|---------------------|------------|
| A1 | Relevance and grading can be set by design, so position and relevance separate | Dataset labels, near-miss distractors, structured coverage fields, hand checks | Label noise high enough that "incapable" tools often work | med |
| A2 | Agents' choices are consistent enough to fit a choice model | Position effects measured repeatedly, with tight intervals [1][8][21][22] | Run-to-run variance swamps position effects | med |
| A3 | Single-step choices reflect choices inside multi-step runs | Each step is the same decision | Earlier context dominates later choices | low |
| A4 | The conditional logit's IIA holds roughly | Distractors are clearly worse than capable tools | A-versus-B odds shift when distractors are added | med |
| A5 | Normalised descriptions remove description effects without making lists unnatural | Length and style matching are standard controls | Normalised lists change behaviour in ways real lists don't | med |
| A6 | There is a difficulty range where agents are neither at floor nor at ceiling | Decoy susceptibility varies about 36× across models, lowest at the frontier [9]; Toolflation shows discrimination collapsing [33] | Frontier models at ceiling even on all-near-miss lists [22][28] | med |
| A7 | Earlier model generations stay available long enough to compare | Providers keep older versions for months; ACES compared two GPT generations [8] | Deprecations remove them before they're run | med |

## 7. Threats to validity

*Wrong likelihood.* Fitting a click model to forced single choices misreads examination. The main
model is the conditional logit, the PBM is reported only as a comparison, and IIA (A4) is tested
directly.

*Ceiling effects.* If capable tools are obvious, position can't matter and the curve looks flat for the
wrong reason, which is what [22] and [28] observed. Difficulty tiers, the 0.3–0.9 accuracy window in
H1, and the two-capable swaps address this; results are reported per tier.

*A guaranteed H4.* If the simulated agent were the fitted model, correction would succeed by
construction. The agent is the real model, β comes from separate data, ground truth comes from a
separate shuffled set, and one arm uses a deliberately wrong curve. The ground truth is the agent's own
position-free preference, not objective quality, so H4 shows whether a ranker can learn what the agent
would choose unbiased; the executed success rates show separately whether that is worth learning.
Concession: a 10-tool catalog and 15 rounds are a laboratory, so H4 shows the mechanism and its
direction, not the size of the effect in a deployed product.

*An obvious H3.* "Shuffling a good ranking hurts" is close to true by construction. The test is the
prediction of the crossover, set before the experiment, and the adversarial ranker, where it may fail.

*Prompt format, sampling and drift.* Two formats are run, and format becomes a factor if they differ.
Choices are measured at temperature 0 and at the provider's default, with repeated samples. Every call
records the model version string and date; the open models are the stable reference.

*Researcher degrees of freedom.* Hypotheses, thresholds, the binning of positions and the task-family
split are fixed before the minimal experiment and recorded in a preregistration, and the minimal
experiment's data are not reused for the full study's confirmatory tests.

## 8. Venue and timeline

The contribution is a user-model and learning-to-rank result about a new kind of user, so the natural
venues are IR and recommender-systems ones. According to the official site, checked on 26 October 2026,
SIGIR 2027's full-paper abstracts are due 14 January 2027 and papers 21 January, with notification on
5 April and the conference in San Jose on 19–24 July 2027; the short-paper and workshop deadlines are
still "TBA" [27]. The full-paper deadline is 87 days away: enough for the minimal experiment, H3 and the
H4 loop on three models if nothing goes wrong, but not the full eight-model study. The plan is a SIGIR
2027 submission on H1, H3 and H4 with three to four models, as a full paper if M3 is met by 21
December and otherwise in the short-paper track once its date is posted. RecSys 2027 runs 23–27 August
2027 in Honolulu, with the deadline not yet announced [37]; it and NeurIPS 2027 agent workshops are the
fallbacks [unverified for the workshops]. The main figure is success against ranker precision for
ranked and shuffled lists, with the predicted crossover marked, one panel per model.

| Milestone | What has to be true | Signpost | Status (as of 2026-10-26) |
|-----------|---------------------|----------|---------------------------|
| M1 (by 2026-11-09) | No published study of shuffle-or-follow crossovers or of position-corrected learning from agent tool logs | Semantic Scholar citations of [1], [8], [17], [21], [29]; OpenReview workshop search | Citations of [1] checked (12 papers, none does either); [8] rate-limited; rest not started |
| M2 (by 2026-11-23) | Minimal experiment: curves transfer and matter at the hard tier for at least one of three models | H1 MAE ≤ 0.05; H1b interval excludes 0 | Not started |
| M3 (by 2026-12-21) | H4 pre-simulation done; H3 crossover test and H4 loop on three models | Predicted vs measured crossover; τ trajectories per arm | Not started |
| M4 (by 2027-01-21) | SIGIR 2027 submission, if M2 and M3 hold | Preprint, code and data public | Not started |
| M5 (2027) | Full study across ≥8 models; benchmark re-run on a new release | Curves for a second generation | Not started |

## 9. Counterarguments

*"ACES already fits this model, across generations."* Conceded. ACES fitted per-model conditional
logits with position dummies to shopping agents and showed GPT's position coefficients reversing between
August and December 2025 [8], and Li et al. used the same model class on MCP tools [28]. This paper
claims neither the model nor the finding that curves drift. It claims the tool setting with difficulty
varied, transfer across tasks, and the two consequences, which ACES does not study.

*"Position doesn't matter once relevance is clear."* Largely true, and the strongest objection found in
this round. Wang's five-tool registries and Li et al.'s single-compatible-schema condition both show
models picking the fitting tool wherever it sits [22][28]. The response is to narrow the claim to close
calls, which are where rankers actually struggle (near-misses and partly capable tools), and to make
that a hypothesis (H1b) rather than an assumption. If even the hard tier shows no position share, the
study stops at the minimal experiment and reports that.

*"Position-aware MNL bandits already solve the correction."* For an MNL user, yes: Chen et al. give
learners with matching regret bounds [29], and Morik et al. handle the dynamic loop [31]. Those
guarantees assume the user is an MNL with fixed position effects. Whether an LLM agent is one, given
possible IIA violations, drift within a run and description–position interactions, is an empirical
question, and H4 answers it by running their learner against a real agent.

*"Wadi and Ma already measured the agent examination curve."* For products, yes, including the
comparison with humans and the effect of reasoning effort [21]; H2 is a replication. Their models are
linear probability regressions on hotels, and they say nothing about whether a ranker should be
followed or how it should learn.

*"BiasBusters and Wang already did this."* Partly conceded: they established position and provider
bias in tool choice, with fixes [1][22]. But they measure position among ties or paired tools, so they
can't say whether following a ranking is good or bad, and they don't touch learning from logs.

*"Just use a better model."* Frontier models are far less susceptible to decoys [9], and higher
reasoning effort shrinks the middle penalty [21]. But Wang found a frontier model with a strong
second-slot preference [22], ACES found that a newer model reversed its position bias rather than
losing it [8], and
harnesses run small models for cost. Measuring each model's curve is the point.

*"Position bias is a harness bug: show fewer tools."* Tool search already shows five by default [26].
Showing fewer moves the decision to the retriever, which makes its ranking matter more, and a retriever
trained on agent feedback [25] is exactly the learner H4 studies.

*"Synthetic lists aren't real agent runs."* Conceded as A3. The decision is measured in isolation,
where it can be controlled, with a multi-step check. Fitting curves to real harness logs is the
follow-up.

## 10. Open questions

1. Is there an unpublished study of position-corrected tool ranking in industry (MCP registries, agent
   platforms)? Milestone M1 can only search what's public.
2. Which presentation matters most in practice: function definitions in the request, numbered lists,
   or results returned by a tool-search tool mid-conversation [26]?
3. Can the curve be estimated from natural variation in production logs, without randomised swaps
   [18]?
4. Do reasoning models have flatter curves for tools, as Wadi and Ma found for shopping [21]?
5. Do description inflation and position bias feed each other? Toolflation suggests that as
   descriptions converge, position takes over [33]; a usage-trained ranker would then reward whichever
   inflated tool happened to sit first.
6. With a U-shaped curve, should a harness place its second-best tool last? Chen et al.'s general
   position model optimises placement as well as selection [29], and could be tested on fitted agent
   curves.
7. Is "agent shelf share" a separate idea? Tool vendors will want to know how often agents pick their
   tools by position, and description gaming [3][22][33] makes it an ethics question as much as a
   product one.

## 11. Next steps

Cheapest first:

1. Read ACES [8], Li et al. [28], Chen et al. [29], Wadi and Ma [21] and Wang [22] in full, and reuse
   their randomisation, estimation and reporting conventions where possible.
2. Finish M1: Semantic Scholar citations of [8], [17], [21] and [29], and the OpenReview workshop pass.
   Check SIGIR 2027's short-paper date when it is posted.
3. Build the list generator from HumanMCP [7], with near-miss tiers, graded mock tools and two-capable
   lists, and write the preregistration.
4. Run the minimal experiment (about $130 and a day of work), and stop if the curves don't transfer or
   don't matter at the hard tier.
5. Run the H4 pre-simulation, then the H3 crossover test and the H4 loop on three models, and decide on
   the SIGIR submission.
6. The full eight-model study and the benchmark follow.

## References

1. Blankenstein, T., Yu, J., Li, Z., Plachouras, V., Sengupta, S., Torr, P., Gal, Y., Paren, A. and
   Bibi, A. "BiasBusters: Uncovering and Mitigating Tool Selection Bias in Large Language Models."
   arXiv:2510.00307, September 2025, revised March 2026; ICLR 2026. https://arxiv.org/abs/2510.00307
2. Faghih, K. et al. "Tool Preferences in Agentic LLMs are Unreliable." arXiv:2505.18135; EMNLP 2025.
   https://arxiv.org/abs/2505.18135
3. Sneh, J., Yan, R., Yu, J., Torr, P., Gal, Y., Sengupta, S., Sommerlade, E., Paren, A. and Bibi, A.
   "ToolTweak: An Attack on Tool Selection in LLM-based Agents." arXiv:2510.02554, 2 October 2025.
   https://arxiv.org/abs/2510.02554
4. Craswell, N., Zoeter, O., Taylor, M. and Ramsey, B. "An experimental comparison of click
   position-bias models." WSDM 2008, pp. 87–94. https://doi.org/10.1145/1341531.1341545
5. Chuklin, A., Markov, I. and de Rijke, M. *Click Models for Web Search.* Morgan & Claypool, 2015
   (Springer reissue 2022). https://link.springer.com/10.1007/978-3-031-02294-4
6. "ScaleMCP: Dynamic and Auto-Synchronizing Model Context Protocol Tools for LLM Agents."
   arXiv:2505.06416, May 2025. https://arxiv.org/abs/2505.06416
7. Laddha, S. et al. "HumanMCP: A Human-Like Query Dataset for Evaluating MCP Tool Retrieval
   Performance." arXiv:2602.23367. https://arxiv.org/abs/2602.23367
8. Allouah, A., Besbes, O., Figueroa, J., Kanoria, Y. and Kumar, A. "What Is Your AI Agent Buying?
   Evaluation, Biases, Model Dependence, & Emerging Implications for Agentic E-Commerce."
   arXiv:2508.02630, v3 December 2025. https://arxiv.org/abs/2508.02630
9. Anand, A. and Chattaraj, S. "Diagnosing Tool-Selection Reasoning in LLM Agents with Canary Tools."
   arXiv:2608.04719, 5 August 2026. https://arxiv.org/abs/2608.04719
10. Liu, Y., Tan, Z., Wang, Z. and Guo, Z. "Action-Space Shaping for LLM Agents: Measuring and
    Mitigating Tool-Schema Bias." arXiv:2609.34971, September 2026. https://arxiv.org/abs/2609.34971
11. "When Lower Privileges Suffice: Investigating Over-Privileged Tool Selection in LLM Agents"
    (ToolPrivBench). arXiv:2606.20023, 2026. https://arxiv.org/abs/2606.20023
12. Hou, Y. et al. "Large Language Models are Zero-Shot Rankers for Recommender Systems."
    arXiv:2305.08845; ECIR 2024. https://arxiv.org/abs/2305.08845
13. Bito, E., Ren, Y. and He, E. "Evaluating Position Bias in Large Language Model Recommendations."
    arXiv:2508.02020, 4 August 2025. https://arxiv.org/abs/2508.02020
14. Zheng, L. et al. "Judging LLM-as-a-Judge with MT-Bench and Chatbot Arena." arXiv:2306.05685;
    NeurIPS 2023. https://arxiv.org/abs/2306.05685
15. Pezeshkpour, P. and Hruschka, E. "Large Language Models Sensitivity to The Order of Options in
    Multiple-Choice Questions." arXiv:2308.11483, 2023. https://arxiv.org/abs/2308.11483
16. Liu, N. F. et al. "Lost in the Middle: How Language Models Use Long Contexts." arXiv:2307.03172;
    TACL 2024. https://arxiv.org/abs/2307.03172
17. Joachims, T., Swaminathan, A. and Schnabel, T. "Unbiased Learning-to-Rank with Biased Feedback."
    WSDM 2017; arXiv:1608.04468. https://arxiv.org/abs/1608.04468
18. Aslanyan, G. and Porwal, U. "Position Bias Estimation for Unbiased Learning-to-Rank in eCommerce
    Search." SPIRE 2019; arXiv:1812.09338. https://arxiv.org/abs/1812.09338
19. RAG-MCP (retrieval of MCP tools before selection). Community implementation:
    https://github.com/memoverflow/rag-mcp
20. IntuitionLabs. "H100 Rental Prices Compared: $1.49–$6.98/hr Across 15+ Cloud Providers (2026)."
    https://intuitionlabs.ai/articles/h100-rental-prices-cloud-comparison
21. Wadi, D. and Ma, Y. "Does Rank Still Matter? Position Bias When AI Agents Shop on Our Behalf."
    arXiv:2608.22697v4, 8 October 2026. https://arxiv.org/abs/2608.22697
22. Wang, H. "Advertising to Agents: Measuring Description-Framing Bias in LLM Tool Selection."
    arXiv:2605.23916v3, 16 October 2026. https://arxiv.org/abs/2605.23916
23. Qiao, J., Huang, J., Ma, X., Wang, S., Yin, D., Kanoulas, E. and Yates, A. "LLM-based Listwise
    Reranking under the Effect of Positional Bias." arXiv:2604.03642, 4 April 2026.
    https://arxiv.org/abs/2604.03642
24. Zhang, E., Wang, X., Gong, P., Lin, Y. and Mao, J. "USimAgent: Large Language Models for Simulating
    Search Users." arXiv:2403.09142, March 2024 (revised October 2024). https://arxiv.org/abs/2403.09142
25. Xu, Q., Li, Y., Xia, H. and Li, W. "Enhancing Tool Retrieval with Iterative Feedback from Large
    Language Models." arXiv:2406.17465, June 2024; Findings of EMNLP 2024.
    https://arxiv.org/abs/2406.17465
26. Anthropic. "Tool search tool." Claude Platform documentation, accessed 26 October 2026.
    https://platform.claude.com/docs/en/agents-and-tools/tool-use/tool-search-tool
27. SIGIR 2027 official website (important dates), accessed 26 October 2026. https://sigir2027.org
28. Li, X., Qiao, F. and Gao, X. "Which Metadata Matters for LLM Tool Selection in MCP? Evidence from
    Controlled Factor-Level Interventions." arXiv:2610.14334, 9 October 2026.
    https://arxiv.org/abs/2610.14334
29. Chen, X., Dai, S., Lyu, J. and Zhou, Y. "Learning in Position-Aware Multinomial Logit Bandits: From
    Multiplicative to General Position Effects." arXiv:2605.17238, 17 May 2026.
    https://arxiv.org/abs/2605.17238
30. El Housni, O. and Ibn Brahim, M. "AI-Mediation in Retail Markets: Revenue Effects and Assortment
    Optimization." arXiv:2610.12917, 9 October 2026. https://arxiv.org/abs/2610.12917
31. Morik, M., Singh, A., Hong, J. and Joachims, T. "Controlling Fairness and Bias in Dynamic
    Learning-to-Rank." SIGIR 2020; arXiv:2005.14713. https://arxiv.org/abs/2005.14713
32. Kveton, B., Szepesvári, C., Wen, Z. and Ashkan, A. "Cascading Bandits: Learning to Rank in the
    Cascade Model." ICML 2015; arXiv:1502.02763. https://arxiv.org/abs/1502.02763
33. Tang, Z., Bai, D., Liu, J., Wu, X., Wen, Q. and Cheng, X. "Toolflation: Seller Agents Distort Tool
    Markets Through Spontaneous Generative Engine Optimization." arXiv:2610.28454, 20 October 2026.
    https://arxiv.org/abs/2610.28454
34. Song, J., Park, H., Shim, J., Song, W. and Jo, Y. "Source Preference in the Wild: How LLM Agents
    Favor Items by Source, and How to Reduce It." arXiv:2610.03195, 2 October 2026.
    https://arxiv.org/abs/2610.03195
35. Anthropic. "Pricing." Claude Platform documentation, accessed 26 October 2026.
    https://platform.claude.com/docs/en/about-claude/pricing
36. Semantic Scholar Graph API, citations of arXiv:2510.00307, queried 26 October 2026.
    https://api.semanticscholar.org/graph/v1/paper/arXiv:2510.00307/citations
37. ML Deadlines. "RecSys" conference page (RecSys 2027, 23–27 August 2027, Honolulu; deadline TBA),
    accessed 26 October 2026. https://mldeadlines.com/conference/recsys/

### Also consulted

- MyHuiBan. "SIGIR 2027" conference listing, accessed 26 October 2026; superseded by [27].
  https://www.myhuiban.com/conference/141?lang=en-us
- "What Affects the Stability of Tool Learning? An Empirical Study on the Robustness of Tool Learning
  Frameworks." arXiv:2407.03007. https://arxiv.org/abs/2407.03007
- "MCP-Flow: Facilitating LLM Agents to Master Real-World, Diverse and Scaling MCP Tools."
  arXiv:2510.24284. https://arxiv.org/abs/2510.24284
- "Unbiased Learning to Rank with Query-Level Click Propensity Estimation." arXiv:2502.11414.
  https://arxiv.org/abs/2502.11414

## Revision history

| Version | Date | Change |
|---------|------|--------|
| 0.1 | 2026-10-26 | Seed received. First draft: the recommender-systems frame (agent as user, harness as ranker), five hypotheses, a ~$100 minimal experiment. After the first review: H3 now predicts the crossover point; a multi-step check for A3. |
| 0.2 | 2026-10-26 | Round 2 fixes. Added the closest prior work (Wadi and Ma [21], Wang [22], Qiao et al. [23], USimAgent [24]) and narrowed contribution 3; H2 is now a replication. Main model changed from the PBM to a conditional logit with position effects, with identification via two-relevant swaps and an independence check. Thesis no longer says the curve falls with rank. H1's primary test is cross-family transfer. H4 now runs the real agent in the loop with β from separate data and a misspecified-correction arm. H3 adds adversarial rankers. Added evidence that deployed harnesses rank tools and favour frequently used ones [25][26]. Contributions now lead with H3 and H4. SIGIR 2027 deadline found via an aggregator [27]; ToolTweak's figures confirmed from its abstract. |
| 1.0 | 2026-10-26 | Expanded to a full paper after acceptance. Narrowed as the author asked: leads with the predicted shuffle crossover and the real-agent entrenchment loop, on relevance-varied tool lists. Corrected the description of ACES [8], which fits per-model conditional logits with position effects across generations; cut "first" claims. Added position-aware MNL bandits [29] as an H4 arm, plus Li et al. [28], El Housni and Ibn Brahim [30], Morik et al. [31], cascading bandits [32], Toolflation [33] and Song et al. [34]; added a closest-work table. New evidence that a clearly fitting tool wins wherever it sits [22][28] narrows the thesis to close calls, with difficulty tiers and a new H1b. H4 now uses graded capable tools with the agent's position-free order as ground truth, Kendall τ outcomes and a pre-simulation power rule, replacing the 60%/80% thresholds. H1's criterion is a mean absolute error with the noise floor worked out. Corrected Wadi and Ma's and Wang's figures from the papers. SIGIR 2027 dates confirmed on the official site (full papers 21 January 2027). Budget recomputed from list prices; the full study rises to ~$1,100–2,300. Results and Discussion added as marked placeholders. |
