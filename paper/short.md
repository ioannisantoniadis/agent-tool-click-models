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
position cannot move a choice that is never close. With two equally capable tools per list, position
decided which one was taken for Sonnet 5.5 and Qwen3.5-9B in one family (likelihood-ratio
p = 3.6 × 10^-12 and 3.5 × 10^-14 at K = 20). In the preregistered minimal
experiment on two further families, however, no curve of Haiku 5.5 or Qwen3.5-9B was positional at the
corrected level (smallest p = 0.009), and in none of 8 model × condition cells did
a transferred position curve predict choices better than a flat one. Harder distractors did not
steepen the curve. Both hypotheses are refuted and, by the stop rule we set before the run, the study
ends here. In our data, position effects among capable tools exist but are family-specific and mostly small,
which argues
against per-model click-model corrections for tool lists of this kind.

## 1. Introduction

A harness that shows an agent a ranked list of tools (a tool-search result [26], a registry, a
retriever's top-K) sits where a search engine sits for a human user. Agents are known to be sensitive
to the order and wording of options [1][2][15][16][22], and in shopping, choice models with position
effects have been fitted per model [8][21]. If an agent's position curve were stable, the click-model
toolkit [4][5] and unbiased learning-to-rank [17] would carry over: estimate the curve once, then
correct logged choices or decide when to shuffle a ranking.

We asked whether that first step holds. Our preregistered hypotheses were that a position curve fitted
on one task family predicts choices on another (H1), and that the curve is steeper when distractors are
harder to tell from the capable tool (H1b). The study ran in three stages, each decided by a rule
written before its first call: a pilot with one capable tool per list (E0), a harder variant with two
(E0b), and the minimal experiment on two held-out families (E1). The answer is no, for the two models
tested in E1. We report it as a null with its design, because the conditions under which position does
and does not matter are themselves useful to anyone building tool search.

## 2. Setup

**Tools and queries.** BiasBusters [1] groups ToolBench endpoints into clusters of five functionally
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

## 3. Results

**E0: no close calls.** With one capable tool per list, the three models made 0
wrong-tool choices in 3,900 trials. Sonnet 5.5 and Qwen3.5-9B chose the capable tool in
every trial; Haiku 5.5's misses (42) were all text replies with no call. With
no wrong choice the logit's likelihood does not depend on β, so no position curve was measured; the
preregistered rule returned `author_decides`. This agrees with reports that a clearly fitting tool is
picked wherever it sits [22][28].

**E0b: position decides between equals, in one family.** Table 1 gives the per-model tests. Again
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

**E1: no positional curve, no transfer.** Table 2 gives every cell. Neither Haiku 5.5 nor Qwen3.5-9B
had a positional curve in any of the 8 cells at the corrected level; the smallest p was
0.009 (Haiku 5.5, K = 20, 50% tier). No K was therefore testable and neither model supports H1, so H1 is
**refuted**. The transfer test fails on its own terms as well: the curve transferred from the
other family predicted tool A's share better than a flat curve in 0 of
8 cells. H1b is **refuted**: the hard tier was not steeper (Δ spread = -0.11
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

**Exploratory (not preregistered tests).** Three patterns help read the null. (i) *A small primacy
remains.* Haiku 5.5's earlier-tool share was 0.54
[0.52, 0.57] at K = 20 (50% tier), and in 6 of
8 cells of Table 2 the interval lies above one half: a few points of preference for the earlier tool, too small for the corrected test and far
from the E0b effect in c4. (ii) *The curves differ between families.* In 6 of
8 cells, the per-family difference β_c3 − β_c10 has an interval
excluding zero at some position. For Haiku 5.5 at K = 5, hard tier, at position 5 it was
0.55 [0.21, 0.90]; for Qwen3.5-9B at K = 20,
50% tier, it was -0.92 [-1.47, -0.41] in the
last bin. Where a curve can be seen, its shape depends on the family, which suggests more data alone
would not rescue transfer.
(iii) *Not simply primacy.* In E0b, Sonnet 5.5 took tool A at position 1 in only
0.29 of capable choices at K = 20, while preferring the earlier tool
overall (0.60): its curve peaks after the first slot. At temperature 0, the repeats chose the same position as their
default-temperature twins in between 0.81 and 0.96 of cases
across models and cells, so choices are largely, not fully, deterministic.

## 4. Discussion

*What the null says.* For tool lists like these, a per-model position curve is not a portable object.
When one tool fits, models find it anywhere in a list of 20. When several fit, position can tip the
choice, strongly for some model and family pairs (Sonnet 5.5 and Qwen3.5-9B in c4), weakly or not at
all in others (both E1 models in c3 and c10), and the shape changes with the family. A harness that
estimated a model's curve on one tool family and corrected rankings on another would get no support
from these data.
The practical upshot is modest: position bias here changes which of several adequate tools is used,
not whether the job gets done, so it is a fairness concern for tool providers more than a reliability
concern for users.

*What it does not say.* E1 tested two models; Sonnet 5.5, the model with the clearest E0b effect, was
deferred by design (cheapest step first) and not run in E1. The stop rule we committed to before E1
ends the study rather than adding it. At E0b's size, a position effect smaller than about ten points of
the choices between two capable tools could not be told from none (`data/e0b_decision_check.json`);
E1, though larger, did not set out to bound small effects. Longer lists (K ≥ 50, where lost-in-the-middle
effects [16] would show) and other formats (numbered text lists, multi-step agents) were not tested.
Families came from one benchmark with normalised descriptions and empty schemas; in the wild,
descriptions and schemas differ, and wording is known to move tool choice [2][22][28].

*Deviations.* E1 was rebuilt on two-capable lists after E0 showed ceiling accuracy, and H1 was
restated for that design (transfer of tool A's share, a likelihood-ratio criterion and a flat
baseline in place of the accuracy window). Every change was written into `PREREGISTRATION.md`, dated,
before the first call of the run it governs; none was made after seeing that run's data.

## 5. Reproducibility

Code, trial designs, ids, seeds and every result file are in the repository; `experiments/LOG.md`
records each run with its commit, and `BUDGET.md` its spend. E1's per-call records (trial ids, costs
and called positions, without dataset text) are in `data/runs/e1/`, from which its parsed outcomes can
be restored (`scripts/16_checkpoint.py`). E0's and E0b's per-call logs were kept only in the run
containers, which no longer exist; their result files record each log's SHA-256, but those two
analyses cannot be re-run from the repository without new calls. The source data are rebuilt from
BiasBusters at a pinned commit by `scripts/01_fetch.py`.

## References

1. Blankenstein, T. et al. "BiasBusters: Uncovering and Mitigating Tool Selection Bias in Large
   Language Models." arXiv:2510.00307; ICLR 2026.
2. Faghih, K. et al. "Tool Preferences in Agentic LLMs are Unreliable." arXiv:2505.18135; EMNLP 2025.
4. Craswell, N., Zoeter, O., Taylor, M. and Ramsey, B. "An experimental comparison of click
   position-bias models." WSDM 2008.
5. Chuklin, A., Markov, I. and de Rijke, M. *Click Models for Web Search.* Morgan & Claypool, 2015.
8. Allouah, A. et al. "What Is Your AI Agent Buying? Evaluation, Biases, Model Dependence, & Emerging
   Implications for Agentic E-Commerce." arXiv:2508.02630.
15. Pezeshkpour, P. and Hruschka, E. "Large Language Models Sensitivity to The Order of Options in
    Multiple-Choice Questions." arXiv:2308.11483.
16. Liu, N. F. et al. "Lost in the Middle: How Language Models Use Long Contexts." TACL 2024.
17. Joachims, T., Swaminathan, A. and Schnabel, T. "Unbiased Learning-to-Rank with Biased Feedback."
    WSDM 2017.
21. Wadi, D. and Ma, Y. "Does Rank Still Matter? Position Bias When AI Agents Shop on Our Behalf."
    arXiv:2608.22697.
22. Wang, H. "Advertising to Agents: Measuring Description-Framing Bias in LLM Tool Selection."
    arXiv:2605.23916.
26. Anthropic. "Tool search tool." Claude Platform documentation, accessed 26 October 2026.
28. Li, X., Qiao, F. and Gao, X. "Which Metadata Matters for LLM Tool Selection in MCP? Evidence from
    Controlled Factor-Level Interventions." arXiv:2610.14334.

*Reference numbers follow `docs/paper.md`; they will be renumbered for submission.*
