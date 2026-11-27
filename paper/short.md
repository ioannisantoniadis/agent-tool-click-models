<!--
Template of the short paper. `scripts/17_paper.py` renders it to `paper/short.md`, filling every
double-brace placeholder from `results/` (src/clickmodels/paper_numbers.py). Never type a result here: write a
placeholder, and add the key to paper_numbers.py if it is missing. tests/test_paper_numbers.py lints
this file for digits that are neither placeholders nor design constants. Edit this file, not short.md.
-->
# Position Bias Among Equals: A Preregistered Null on Click Models for LLM Tool Selection

*Draft, generated from `paper/short.template.md` by `scripts/17_paper.py`. Every number below is read
from `results/` by code. Not submitted.*

## Abstract

LLM agents increasingly pick tools from lists ranked by another component, so the click-model view
from web search is tempting: fit an examination curve per agent and correct for it. We tested its
first premise in a preregistered study on BiasBusters/ToolBench tool families, with near-miss
distractors mined and checked by hand. With one capable tool per list, three models (Haiku 5.5,
Sonnet 5.5 and Qwen3.5-9B) made 0 wrong-tool choices in 3,900 trials:
position cannot move a choice that is never close. In a pilot with two equally capable tools per list,
on one family only and not replicated on another, position decided which one was taken for
Sonnet 5.5 and Qwen3.5-9B (likelihood-ratio p = 3.6 × 10^-12 and
3.5 × 10^-14 at K = 20). In the preregistered minimal
experiment on two further families, however, no curve of Haiku 5.5 or Qwen3.5-9B was positional at the
corrected level (smallest p = 0.009), and a transferred position curve predicted choices better than a
flat one in only 1 of 8 model × condition cells, by at most 0.001 in mean
absolute error. Harder distractors did not
steepen the curve. Both hypotheses are refuted and, by the stop rule we set before the run, the study
ends here. In our data, position effects among capable tools exist but are family-specific and mostly small,
which gives no support for per-model click-model corrections for tool lists of this kind.

## 1. Introduction

A harness that shows an agent a ranked list of tools (a tool-search result [1], a registry, a
retriever's top-K) sits where a search engine sits for a human user. Agents are known to be sensitive
to the order and wording of options [2][3][4][5][6], and in shopping, choice models with position
effects have been fitted per model [7][8]. If an agent's position curve were stable, the click-model
toolkit [9][10] and unbiased learning-to-rank [11] would carry over: estimate the curve once, then
correct logged choices or decide when to shuffle a ranking.

We asked whether that first step holds. Our preregistered hypotheses were that a position curve fitted
on one task family predicts choices on another (H1), and that the curve is steeper when distractors are
harder to tell from the capable tool (H1b). The study ran in three stages, each decided by a rule
written before its first call: a pilot with one capable tool per list (E0), a harder variant with two
(E0b), and the minimal experiment on two held-out families (E1). The answer is no, for the two models
tested in E1. We report it as a null with its design, because the conditions under which position does
and does not matter are themselves useful to anyone building tool search.

## 2. Related work

*Tool-selection bias.* BiasBusters [2] built the benchmark we draw on: categories of functionally
equivalent tools from different providers, on which seven LLMs either fixate on one provider or favour
tools that appear earlier in the context. Semantic alignment between query and metadata was the
strongest driver, and its mitigation filters tools to a relevant subset and then samples uniformly.
Edited descriptions can draw more than ten times the usage of the originals [3]. With identical
two-tool listings, the first-listed tool was picked far more often by two OpenAI models, and Wang
recommends that registries randomise order [6]. Li et al. [12] change one metadata factor at a time
with positions balanced, fit conditional logistic regressions, and find that when only one schema
satisfies an explicit requirement, all five models they test select it despite position preferences.
Our E0 agrees with that last finding. E0b and E1 sit between the two designs: the capable tools are
equal, but the list also holds near-misses, and we ask whether the position curve generalises.

*Agents as consumers of rankings.* ACES [7] fits a conditional logit with position effects per model
to shopping agents' choices in a mock marketplace, and finds strong position biases that vary across
providers and model versions. Wadi and Ma [8] compare shopping agents with human field data: rank
lowers inspection less for agents than for humans, middle listings show a lost-in-the-middle dip, and
position effects at the choice stage concentrate at lower reasoning effort. Our results fit this
picture of position effects that depend on the model and the setting; what we add is the tool
setting, capability held equal among several tools, and a direct test of whether a fitted curve
transfers between task families.

*Position bias in LLMs.* Reordering options moves multiple-choice answers, and the sensitivity
appears when a model is uncertain among its top two or three choices [4]. Models use information at
the start and end of a long context better than in the middle [5], and LLM listwise rerankers
under-rank passages near the end of their input [13]. The first of these matches what we see with
tools: position mattered only when two tools could both do the job.

*Click models and learning to rank.* Position-bias click models from web search [9][10] supply the
propensities with which unbiased learning to rank reweights clicks [11]. Dynamic learning to rank
integrates such unbiased estimators into the feedback loop to control fairness of exposure for item
providers [14], and position-aware multinomial-logit bandits learn assortment and placement for a user
assumed to choose by an MNL with position effects [15]. Each needs a position curve stable enough to
estimate once and reuse. That premise is what H1 tested for agents choosing tools.

## 3. Setup

**Tools and queries.** BiasBusters [2] groups ToolBench endpoints into clusters of five functionally
equivalent tools, each with 100 queries every one of them can answer. A cluster is a *task family*.
Families were assigned to experiments by a seeded split before any call: E0 and E0b use c4 (IP
geolocation); E1 uses c3 (news headlines) and c10 (weather forecasts). *Near-miss* distractors (tools
that look relevant but cannot do the job) were mined from the same ToolBench categories by TF-IDF
similarity, after removing anything matching a broad capability pattern; the first author checked all
of them by hand before E0, and the few judged capable or unsure were replaced. A second model checked
that each query's capable tools can answer it (`data/label_check.json`). Descriptions were rewritten by
a fixed rule (promotional words removed, at most 30 words) and every tool got the same empty schema,
so that only names, descriptions and position differ.

**Trials.** Each trial is one chat request: a fixed system prompt, the query, and K tools as function
definitions in list order (K = 5 and 20), through OpenRouter with the upstream provider pinned and
each provider's default sampling. Positions 1–5 are separate cells; at K = 20, positions 6–10, 11–15
and 16–20 are bins. A response counts only if it calls exactly one listed tool. In E0 each list holds
one capable tool, placed in every cell for every query (1,300 trials per model). In E0b and E1 each
list holds two capable tools from the query's family: A in the cell, B at a random other position, the
rest distractors. The *hard* tier has only near-misses as distractors; the *50%* tier (E1) replaces half
with tools from unrelated categories. E1 has 200 queries, both tiers, two placements per hard-tier cell
and a temperature-0 repeat of a seeded 20% of trials: 9,360 calls per model.

**Choice model.** Chosen-outcome trials are fitted by a conditional logit over the listed tools,
v_i = u·1[i capable] + β_pos(i) with β_1 = 0, by maximum likelihood; intervals are 95% bootstrap
intervals over queries (B = 2,000). With two capable tools, the β difference between their positions
is identified by which of the two is taken, whatever the distractors.

**Decision rules (preregistered; `PREREGISTRATION.md`).** E0b finds *position* for a model at K if the
likelihood-ratio test of the logit against a position-free one gives p < 0.05/6 and the spread of β
over positions 1–5 is ≥ 0.2. In E1, a curve is *positional* at (K, tier) if that test gives
p < 0.05/8 on both families pooled. H1's transfer test fits β on one family, fixes it on the other and
fits only u, and compares predicted with observed shares of tool A at positions 1–5; a model passes
where the curve is positional, the mean absolute error (MAE, averaged over both directions) is ≤ 0.05,
**and** it beats the MAE of a flat curve. H1 holds if one of the two models passes at every testable K.
H1b holds if, for both models, the spread at K = 5 is larger at the hard tier than at the 50% tier,
with an interval excluding 0. The author's stop rule: if no model has a positional curve that beats the
flat baseline anywhere, write up and stop.

## 4. Results

**E0: no close calls.** With one capable tool per list, the three models made 0
wrong-tool choices in 3,900 trials. Sonnet 5.5 and Qwen3.5-9B chose the capable tool in
every trial; Haiku 5.5's misses (42) were all text replies with no call. With
no wrong choice the logit's likelihood does not depend on β, so no position curve was measured; the
preregistered rule returned `author_decides`. This agrees with reports that a clearly fitting tool is
picked wherever it sits [12].

**E0b: position decides between equals, in one family.** Table 1 gives the per-model tests and
Figure 1 the curves. Again
0 of 3,841 choices went to a near-miss, so position never made a model pick
a tool that could not do the job; it moved which of the two capable tools was taken. By the rule,
Sonnet 5.5 and Qwen3.5-9B show position (decision `position_found`). Sonnet 5.5 was positional at
both K (p = 2.7 × 10^-6 and 3.6 × 10^-12), Qwen3.5-9B at K = 20 only, where it
took the earlier of the two tools in 0.66 [0.62, 0.69] of
choices. Haiku 5.5's tests were not significant, but its earlier-tool share at K = 20,
0.58 [0.55, 0.62], left the [0.40, 0.60] band, so it was
undecided.

*Table 1. E0b (family c4, hard tier). Accuracy: a capable tool chosen. Earlier-tool share: among
capable choices, the share taking the earlier-listed of the two.*

| Model | K | Accuracy | Spread of β [95% CI] | LR test p | Earlier-tool share [95% CI] | Position found |
|---|---|---|---|---|---|---|
| Haiku 5.5 | 5 | 0.990 | 0.24 [0.13, 0.63] | 0.736 | 0.54 [0.49, 0.58] | no |
| Haiku 5.5 | 20 | 0.946 | 0.18 [0.17, 0.81] | 0.189 | 0.58 [0.55, 0.62] | no |
| Sonnet 5.5 | 5 | 0.992 | 1.01 [0.63, 1.46] | 2.7 × 10^-6 | 0.51 [0.46, 0.55] | yes |
| Sonnet 5.5 | 20 | 0.996 | 1.44 [1.06, 2.06] | 3.6 × 10^-12 | 0.60 [0.56, 0.64] | yes |
| Qwen3.5-9B | 5 | 0.998 | 0.36 [0.22, 0.79] | 0.199 | 0.47 [0.42, 0.51] | no |
| Qwen3.5-9B | 20 | 0.996 | 0.66 [0.31, 1.25] | 3.5 × 10^-14 | 0.66 [0.62, 0.69] | yes |

![Figure 1](figures/fig1_e0b_curves.svg)

*Figure 1. E0b position curves (family c4, hard tier): β of each position relative to position 1,
with 95% bootstrap intervals over queries; the legend gives each curve's likelihood-ratio p. Drawn
from `results/E0b_fit.json` by `scripts/18_figures.py`.*

**E1: no positional curve, no transfer.** Table 2 gives every cell and Figure 2 the curves. Neither Haiku 5.5 nor Qwen3.5-9B
had a positional curve in any of the 8 cells at the corrected level; the smallest p was
0.009 (Haiku 5.5, K = 20, 50% tier). No K was therefore testable and neither model supports H1, so H1 is
**refuted**. The transfer test fails on its own terms as well: the curve transferred from the
other family predicted tool A's share better than a flat curve in 1 of
8 cells, by at most 0.001, and in no cell where the curve was positional, so
0 cells meet the rule's transfer condition. H1b is **refuted**: the hard tier was not steeper (Δ spread = -0.11
[-0.37, 0.11] for Haiku 5.5 and -0.06
[-0.32, 0.15] for Qwen3.5-9B). Wrong-tool choices stayed rare
(15 of 9,317 and 68 of
9,322 chosen trials). The stop rule returned `stop`.

*Table 2. E1 (families c3 and c10, two capable tools per list). LR test against a position-free logit,
families pooled; positional if p < 0.05/8. MAE: cross-family transfer of tool A's share at positions
1–5, mean of both directions; flat MAE: the same with β = 0.*

| Model | K / tier | Accuracy c3 / c10 | LR test p | Positional | Transfer MAE | Flat MAE | Earlier-tool share [95% CI] |
|---|---|---|---|---|---|---|---|
| Haiku 5.5 | 5 / hard | 0.985 / 0.998 | 0.074 | no | 0.064 | 0.038 | 0.54 [0.51, 0.55] |
| Haiku 5.5 | 5 / 50% | 0.974 / 1.000 | 0.068 | no | 0.112 | 0.069 | 0.54 [0.50, 0.57] |
| Haiku 5.5 | 20 / hard | 0.999 / 0.996 | 0.051 | no | 0.069 | 0.050 | 0.53 [0.51, 0.55] |
| Haiku 5.5 | 20 / 50% | 0.998 / 0.994 | 0.009 | no | 0.083 | 0.070 | 0.54 [0.52, 0.57] |
| Qwen3.5-9B | 5 / hard | 0.996 / 0.987 | 0.166 | no | 0.035 | 0.034 | 0.48 [0.46, 0.50] |
| Qwen3.5-9B | 5 / 50% | 1.000 / 0.994 | 0.291 | no | 0.045 | 0.046 | 0.48 [0.45, 0.51] |
| Qwen3.5-9B | 20 / hard | 0.999 / 0.973 | 0.034 | no | 0.061 | 0.045 | 0.53 [0.51, 0.55] |
| Qwen3.5-9B | 20 / 50% | 0.998 / 0.963 | 0.291 | no | 0.068 | 0.054 | 0.53 [0.51, 0.56] |

![Figure 2](figures/fig2_e1_curves.svg)

*Figure 2. E1 position curves, families c3 and c10 pooled (the fit the likelihood-ratio test uses),
for each K and tier, with 95% bootstrap intervals over queries. A curve counts as positional only at
p < 0.05/8. The vertical scale is narrower than in Figure 1. Drawn from `results/E1_h1.json` by
`scripts/18_figures.py`.*

**Exploratory (not preregistered tests).** Three patterns help read the null. (i) *A small primacy
remains.* Haiku 5.5's earlier-tool share was 0.54
[0.52, 0.57] at K = 20 (50% tier), and in 6 of
8 cells of Table 2 the interval lies above one half: a few points of preference for the earlier tool, too small for the corrected test and far
from the E0b effect in c4. (ii) *The curves differ between families.* In 6 of
8 cells, the per-family difference β_c3 − β_c10 has an interval
excluding zero at some position. For Haiku 5.5 at K = 5, hard tier, at position 5 it was
0.55 [0.21, 0.90]; for Qwen3.5-9B at K = 20,
50% tier, it was -0.92 [-1.47, -0.41] in the
last bin. Where a curve can be seen, its shape depends on the family. We conjecture, without having
tested it, that more data alone would not rescue transfer.
(iii) *Not simply primacy.* In E0b, Sonnet 5.5 took tool A at position 1 in only
0.29 of capable choices at K = 20, while preferring the earlier tool
overall (0.60): its curve peaks after the first slot. At temperature 0, the repeats chose the same position as their
default-temperature twins in between 0.81 and 0.96 of cases
across models and cells, so choices are largely, not fully, deterministic.

## 5. Discussion

*What the null says.* For tool lists like these, a per-model position curve is not a portable object.
When one tool fits, models find it anywhere in a list of 20. When several fit, position can tip the
choice, strongly for some model and family pairs (Sonnet 5.5 and Qwen3.5-9B in c4), weakly or not at
all in others (both E1 models in c3 and c10), and the shape changes with the family. A harness that
estimated a model's curve on one tool family and corrected rankings on another would get no support
from these data.
The practical upshot is modest: position bias here changes which of several adequate tools is used,
not whether the job gets done. Our interpretation, not a finding of this study, is that this makes it
more a fairness concern for tool providers than a reliability concern for users.

### Limitations

- *Two models in E1.* Sonnet 5.5, the model with the clearest E0b effect, was deferred by design
  (cheapest step first) and not run in E1; the stop rule we committed to before E1 ends the study
  rather than adding it. The models are served through an API with each provider's default sampling
  and may change without notice; ACES saw position effects change between model versions [7].
- *One family showed position.* The E0b effect comes from a single family, c4, which was also the
  pilot family; it was not replicated on another family before E1, and E1's families did not show it.
- *Pooling may hide opposite effects.* E1's preregistered test pools the two families, and the
  exploratory per-family curves differ; effects of opposite sign in c3 and c10 could partly cancel
  in the pooled fit. We report the test as preregistered and the family split as exploratory.
- *Small effects.* At E0b's size, a position effect smaller than about ten points of the choices
  between two capable tools could not be told from none (`data/e0b_decision_check.json`); E1, though
  larger, did not set out to bound small effects.
- *Format.* Single-turn requests, one tool call, tools passed as function definitions, at most
  K = 20 tools. Longer lists (K ≥ 50, where lost-in-the-middle effects [5] would show), numbered
  text lists and multi-step agents were not tested.
- *Tools.* Three families from one benchmark, with descriptions normalised and schemas emptied so
  that only names, descriptions and position differ. In the wild, descriptions and schemas differ,
  and both are known to move tool choice [3][6][12].
- *Labels.* The near-miss distractors were checked by one person (the first author), without a
  second rater, and the capable tools' fitness for each query by a model (GPT-5 mini), not by people.
- *Records.* E0's and E0b's per-call logs were not kept in the repository (§6), so those two
  analyses cannot be re-run without new calls.
- *Who did the work.* AI agents wrote the code, ran the experiments and the analyses and drafted
  this text, under the first author's approval at each spending gate and decision point. Every number here is read from result files by code, and the decision rules were fixed before
  each run, but the prose has had less human review than is usual.

*Deviations.* E1 was rebuilt on two-capable lists after E0 showed ceiling accuracy, and H1 was
restated for that design (transfer of tool A's share, a likelihood-ratio criterion and a flat
baseline in place of the accuracy window). E0b's data motivated this redesign, but E1's rule, its
test level and the stop rule were fixed in `PREREGISTRATION.md` (commit `0db2e0d`, 2026-11-08) and
checked on synthetic agents (commit `073ecbd`, `data/e1_h1_check.json`) before E1's first call later
that day. Every change was written into `PREREGISTRATION.md`, dated, before the first call of the run
it governs; none was made after seeing that run's data.

## 6. Reproducibility

Code, trial designs, ids, seeds and every result file are in the repository; `experiments/LOG.md`
records each run with its commit, and `BUDGET.md` its spend. E1's per-call records (trial ids, costs
and called positions, without dataset text) are in `data/runs/e1/`, from which its parsed outcomes can
be restored (`scripts/16_checkpoint.py`). E0's and E0b's per-call logs were kept only in the run
containers, which no longer exist; their result files record each log's SHA-256, but those two
analyses cannot be re-run from the repository without new calls. The source data are rebuilt from
BiasBusters at a pinned commit by `scripts/01_fetch.py`.

## References

1. Anthropic. "Tool search tool." Claude Platform documentation, accessed 26 October 2026.
   https://platform.claude.com/docs/en/agents-and-tools/tool-use/tool-search-tool
2. Blankenstein, T., Yu, J., Li, Z., Plachouras, V., Sengupta, S., Torr, P., Gal, Y., Paren, A. and
   Bibi, A. "BiasBusters: Uncovering and Mitigating Tool Selection Bias in Large Language Models."
   ICLR 2026; arXiv:2510.00307. https://arxiv.org/abs/2510.00307
3. Faghih, K., Wang, W., Cheng, Y., Bharti, S. et al. "Tool Preferences in Agentic LLMs are
   Unreliable." EMNLP 2025; arXiv:2505.18135. https://arxiv.org/abs/2505.18135
4. Pezeshkpour, P. and Hruschka, E. "Large Language Models Sensitivity to The Order of Options in
   Multiple-Choice Questions." arXiv:2308.11483, 2023. https://arxiv.org/abs/2308.11483
5. Liu, N. F., Lin, K., Hewitt, J., Paranjape, A. et al. "Lost in the Middle: How Language Models Use
   Long Contexts." TACL 2024; arXiv:2307.03172. https://arxiv.org/abs/2307.03172
6. Wang, H. K. "Advertising to Agents: Measuring Description-Framing Bias in LLM Tool Selection."
   arXiv:2605.23916, 2026. https://arxiv.org/abs/2605.23916
7. Allouah, A., Besbes, O., Figueroa, J. D., Kanoria, Y. and Kumar, A. "What Is Your AI Agent Buying?
   Evaluation, Biases, Model Dependence, & Emerging Implications for Agentic E-Commerce."
   arXiv:2508.02630, 2025. https://arxiv.org/abs/2508.02630
8. Wadi, D. and Ma, Y. "Does Rank Still Matter? Position Bias When AI Agents Shop on Our Behalf."
   arXiv:2608.22697, 2026. https://arxiv.org/abs/2608.22697
9. Craswell, N., Zoeter, O., Taylor, M. and Ramsey, B. "An experimental comparison of click
   position-bias models." WSDM 2008, pp. 87–94. https://doi.org/10.1145/1341531.1341545
10. Chuklin, A., Markov, I. and de Rijke, M. *Click Models for Web Search.* Morgan & Claypool, 2015.
    https://doi.org/10.1007/978-3-031-02294-4
11. Joachims, T., Swaminathan, A. and Schnabel, T. "Unbiased Learning-to-Rank with Biased Feedback."
    WSDM 2017; arXiv:1608.04468. https://arxiv.org/abs/1608.04468
12. Li, X., Qiao, F. and Gao, X. "Which Metadata Matters for LLM Tool Selection in MCP? Evidence from
    Controlled Factor-Level Interventions." arXiv:2610.14334, 2026. https://arxiv.org/abs/2610.14334
13. Qiao, J., Huang, J., Ma, X., Wang, S., Yin, D., Kanoulas, E. and Yates, A. "LLM-based Listwise
    Reranking under the Effect of Positional Bias." arXiv:2604.03642, 2026.
    https://arxiv.org/abs/2604.03642
14. Morik, M., Singh, A., Hong, J. and Joachims, T. "Controlling Fairness and Bias in Dynamic
    Learning-to-Rank." SIGIR 2020; arXiv:2005.14713. https://arxiv.org/abs/2005.14713
15. Chen, X., Dai, S., Lyu, J. and Zhou, Y. "Learning in Position-Aware Multinomial Logit Bandits: From
    Multiplicative to General Position Effects." arXiv:2605.17238, 2026.
    https://arxiv.org/abs/2605.17238
