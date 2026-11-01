# Plan: Agents Are Users Too: Click Models for How LLM Agents Pick Tools From a Ranked List

> **Goal.** A SIGIR 2027 submission (full paper due 21 January 2027 [1]) plus an open, re-runnable
> harness. Together they show harness builders when following a tool ranking beats shuffling it, and
> whether ranking tools by agents' past choices locks in the ranker's errors, on tool lists with relevance
> and difficulty varied.
>
> **First milestone.** By 23 November 2026: per-model position curves for three models on two task
> families, which show either that the curve transfers across families and matters on close calls, or
> that it doesn't. Either result decides whether the rest gets built.

## Scope

*Goals.* The SIGIR paper covers H1 and H1b (stable curves that matter on close calls), H3 (the shuffle
crossover, predicted before it is measured) and H4 (entrenchment with a real agent in the loop, with five
ranker arms). It uses three to four models. The harness, list generator and fitted curves go public with
the preprint.

*Non-goals.* No new learning-to-rank algorithm: H4 uses existing learners [7]. No claim that the
conditional logit is new (ACES [8] fitted it first). No production-log analysis.

*Left out of version 1.* The eight-model, two-generation study (H5), the K = 50 and K = 100 lists (and
with them H2, the U-shape replication), the multi-step check and the numbered-list presentation format.
All of these move to milestone M6 after submission. Leaving out K ≥ 50 cuts the most expensive prompts
and drops H2, which is a replication anyway.

## Approach

**Spin-off repository** `agent-click-models`, created from `spinoff-kit/` (STATUS.md, preregistration,
run log). Environment: Python 3.12 managed with `uv`, plus `vllm==0.32.0` (released 18 October 2026 [2])
and the official `anthropic`, `openai` and `google-genai` SDKs. Analysis uses `statsmodels`
(`ConditionalLogit` for checks), `scipy.optimize` for the custom maximum-likelihood fit with tool
utilities and position fixed effects, and `pandas` and `matplotlib`. The mock servers for graded tools
use the MCP Python SDK. Every call is logged as JSONL with the trial id, seed, model version string,
date, temperature, raw response and parsed tool.

**Models, pinned by version string on day 1.**

| Role | Model | Price (input/output per MTok) |
|---|---|---|
| Mid-tier API | Claude Sonnet 5.5 | $2 / $10; Batch API halves both [3] |
| Small API, pilot | Claude Haiku 5.5 | $0.10 / $0.50 [3] |
| Second company | GPT-5 mini | $0.25 / $2.00 (secondary source, Sept. 2026 [4]) |
| Third company (if budget allows) | Gemini 3.8 Flash | $0.75 input (secondary source [5]) |
| Open, stable reference | Qwen3-8B on vLLM | ~$2.69/h for an H100 [6]; Qwen3 has native tool calling [11] |

Varying the tool order breaks prompt-prefix caching, so the budget assumes no cache hits. Claude 4.7 and
later models produce about 30% more tokens for the same text [3], so Claude costs below include that
increase.

**Data.** BiasBusters' equivalent-API clusters (10 clusters × 5 APIs × 100 queries), with code on GitHub
[9][10]. For HumanMCP (2,800 tools, 308 servers [12]), neither the arXiv page nor a search shows a public
release. On day 1, check the paper's PDF and email the authors. The fallback is MCP-Zero, the tool corpus
HumanMCP was built from [12], with queries written for each tool by a model and checked by hand. Both the
license and availability have to be settled before the generator is written.

**Scripts, in order.**

1. `01_fetch.py` downloads the sources and pins commit hashes and checksums.
2. `02_catalog.py` splits the queries into task families before any fitting, labels capability
   (dataset label, a second-model check, a hand check on a 10% sample) and mines near-misses by
   same-server or same-category embedding similarity among tools that lack a needed capability.
3. `03_normalise.py` matches description length and style, and writes the ToolTweak-style gamed variant
   used only by the adversarial ranker.
4. `04_design.py` builds the balanced placement design: positions 1–5, three bins beyond position 5 for
   K = 20, two-capable A/B swaps and IIA repeats. It writes the trials as seeded JSONL.
5. `05_run.py` holds the provider adapters and the batch submission and retry logic.
6. `06_parse.py` records the chosen tool, with refusals and no-call responses kept as separate outcomes.
7. `10_fit.py` fits the conditional logit per model × K × tier, with bootstrap intervals clustered by
   query. It also fits the PBM and the cascade model, and reports held-out log-likelihood.
8. `11_transfer.py` computes the H1 mean absolute error across families and the H1b difficulty ×
   position spread (the planned `12_h1b.py` is folded into it).
9. `20_predict_crossover.py` writes the predicted crossover p̂* and commits its hash *before*
   `21_h3_run.py` runs the rankers.
10. `30_h4_presim.py` simulates the loop with synthetic logit agents (β₁ − β₆ ∈ {0.5, 1, 2}) to set the
    number of runs. It makes no API calls.
11. `31_mock_servers.py` builds the four graded capable tools and six near-misses per family, and
    measures each tool's executed success rate.
12. `32_h4_loop.py` runs the five arms: uncorrected counts, PBM-style IPS, choice-model correction,
    P2MLE-UCB [7], and the correction with another model's β. The 3,000 calls in each round are
    submitted as one batch.
13. `40_figures.py`.

**Figures and tables.** T1 gives fitted curves per model, K and tier. T2 gives H1 transfer, with MAE and
pass or fail per model. F1 plots position share against difficulty. F2, the main figure, plots success
against ranker precision for ranked and shuffled lists, with the predicted crossover marked, one panel per
model, and noisy and adversarial rankers in separate rows. F3 shows Kendall τ and the preferred tool's
rank over rounds, per arm, with cumulative success. T3 is the IIA check.

## Money

This is research, not a venture, and nobody pays for the result. The work is self-funded at about
**$700 to the SIGIR submission** (see Resources). It is cheap enough that grants aren't worth the delay.
Provider research-credit programs could cover the M6 full study (about $1,100–2,300 in the paper's
estimate). Apply after the preprint, when there is a result to point to. Commercial interest, such as
tool vendors wanting "agent shelf share" data, is a separate idea and is deliberately not pursued here.

## Riskiest assumption first

The riskiest assumption is A6 together with H1b. It says some difficulty tier exists at which agents are
neither at ceiling nor at floor, and that at that tier position moves choice. Wang [13] and Li et al.
[14] found models picking the fitting tool wherever it sat. If that holds even when all distractors are
near-misses, nothing downstream matters.

*Test (week 1, about $15).* Take 100 queries from one family and use K = 5 and K = 20 with every
distractor a near-miss. Place the capable tool in positions 1–5 and in the three bins, giving 1,300 calls
per model, on Haiku 5.5, Sonnet 5.5 and Qwen3-8B. Report shuffled-list accuracy and β₁ − β_k with
bootstrap intervals.

*Stop* if, for all three models, accuracy is ≥ 0.95 at every position, or the β spread over positions
1–5 is under 0.2 log-odds with intervals that include 0. In that case, try one harder variant (m = 2
capable tools with close requirement coverage). If that is also flat, write the short negative paper:
position is only a tie-breaker in tool lists. *Proceed* if at least one model has accuracy between 0.3
and 0.9 with a spread whose interval excludes 0.

## Milestones

| # | Milestone (date) | Proves | Effort | Cost |
|---|---|---|---|---|
| M0 | Repo, environment, data and license settled, pilot run (2 Nov) | The riskiest assumption holds or kills the study | 4 days | ~$15 + ~$5 GPU |
| M1 | Literature check: Semantic Scholar citations of ACES, Wadi and Ma, Joachims et al. and Chen et al., plus OpenReview workshops (9 Nov) | The crossover and the real-agent loop are still unpublished | 2 days | $0 |
| M2 | Minimal experiment: 3 models, 2 families, K = 5 and 20, hard and 50% tiers, ~9,000 calls per model; preregistration posted on OSF (23 Nov) | Curves transfer (MAE ≤ 0.05) and matter on close calls (H1b) | 7 days | ~$130 |
| M3 | Confirmatory H1/H1b on fresh queries; H3 at K = 10 with noisy, adversarial and oracle rankers (7 Dec) | Crossover predicted within ±0.1 | 6 days | ~$100 |
| M4 | H4 pre-simulation, mock servers, 2,000 shuffled presentations per model for ground truth, then the loop on 3 models (21 Dec) | Whether usage ranking entrenches, and which correction recovers | 8 days | ~$350 |
| M5 | Writing, figures, public code and data; abstract 14 Jan, paper 21 Jan 2027 [1] | A submittable paper | 12 days | $0 |
| M6 | After submission: 8 models, K = 50/100, H2, H5, multi-step, re-run on a new release | The living benchmark | — | ~$1,100–2,300 |

M2 is the decision point. If H1 fails for all three models, stop and write up the negative result for a
workshop. If curves transfer but position share is near zero at the hard tier, report that and stop. The
minimal experiment's data are exploratory: they fix the preregistration (bins, family split,
thresholds). The confirmatory tests use fresh queries in M3 and M4. The 22 December–3 January holiday
gap is the schedule's slack. If M4 slips past 21 December, submit H1/H3 as a SIGIR short paper (date
still TBA [1]) or to RecSys 2027 (deadline TBA [15]).

## Resources

*People.* The author, about 0.6 FTE for 12 weeks, needs Python, discrete-choice estimation and IR
evaluation. A second person spends about 8 hours on the 10% capability hand check, so labels don't rest
on one judgement. Someone fluent in learning to rank should read the H4 arms before M4 starts.

*Compute, to the SIGIR submission.* These are list prices with batch discounts where calls can be
batched.

| Step | Calls | Cost |
|---|---|---|
| Pilot (M0) | ~3,900 | ~$20 |
| Minimal (M2) | ~27,000 | ~$130 (Sonnet ~$50 batched; GPT-5 mini ~$15; Qwen ~$6 GPU; the rest is reruns and parse failures) |
| Confirmatory H1 + H3 (M3) | ~25,000 | ~$100 |
| H4 ground truth + loop (M4) | ~140,000 at ~2.5k tokens | ~$350 (Sonnet ~$270 batched dominates) |
| Contingency, 15% | — | ~$90 |
| **Total** | | **~$700** |

*Free services.* OSF for the preregistration, GitHub, and Zenodo for a DOI on the data.

## Risks and kill criteria

- **HumanMCP is unavailable or licensed restrictively.** Fall back to MCP-Zero plus generated queries;
  the paper then reports query generation as a limitation. Decide by 2 November.
- **Near-miss labels are noisy (A1).** If the hand check disagrees with the labels on more than 15% of
  the sample, tighten the near-miss definition before M2 rather than fit on noise.
- **H4 needs more runs than budgeted.** If the pre-simulation calls for more than 50 runs per arm, drop
  the PBM arm and then Gemini. If it calls for more than 100, run H4 on Sonnet and Qwen only.
- **Model drift mid-study.** Pin version strings. Qwen3-8B is the stable reference. A deprecated API
  model is reported, not replaced silently.
- **Scooping.** M1 repeats the citation search at M3. If a published paper predicts the crossover, lead
  with H4.
- **Harm.** The fitted curves and the adversarial-description arm are a playbook for tool vendors
  gaming agents, the risk Wang and Toolflation document [13][16]. Release the curves, but not optimised
  descriptions beyond ToolTweak's published technique. Send each provider its model's results before
  the preprint.
- **Kill criteria in one place.** The pilot is flat for all models. H1 fails for all three models at M2.
  The hand-check disagreement can't be brought under 15%. **Pivot:** curves exist but don't transfer;
  write it up as task-specific debiasing. **Push on:** H1 holds for at least one model and H1b's interval
  excludes 0.

## Open decisions for the author

1. **Full paper or short?** Full needs M4 by 21 December. Short needs only H1 and H3, but its deadline is
   unannounced. *Recommendation:* plan for full, and decide on 21 December.
2. **Which third company?** GPT-5 mini alone gives two companies; adding Gemini 3.8 Flash adds about $80
   and a third curve. *Recommendation:* add it at M3 if M2 passes, since cross-company differences are
   what make per-model curves worth publishing.
3. **Temperature.** The paper plans both temperature 0 and the default setting, which doubles the cost.
   *Recommendation:* use the default for everything and temperature 0 on a 20% subset.
4. **Including Claude models.** The study measures the models of the company whose tool-search
   documentation motivates it [3]. *Recommendation:* include them, state the motivation openly, and use
   identical procedures for every provider.

## References

1. SIGIR 2027, important dates, accessed 26 October 2026. https://sigir2027.org
2. vLLM release notes (v0.31.0, 5 October 2026; v0.32.0, 18 October 2026), via search on 26 October 2026.
   https://toolnavs.com/fr/article/2674-vllm-v0320-released-low-precision-kv-cache-reaches-older-gpus-safer-defaults
3. Anthropic, "Pricing", accessed 26 October 2026 (Sonnet 5.5, Haiku 5.5, 50% batch discount, tokenizer
   note). https://platform.claude.com/docs/en/about-claude/pricing
4. "GPT-5 mini Pricing", AnotherWrapper, as of 15 September 2026 (secondary source).
   https://anotherwrapper.com/llm-pricing/gpt-5-mini-2025-08-07
5. "Gemini 3.8 Flash Pricing", AnotherWrapper, as of 11 October 2026 (secondary source).
   https://anotherwrapper.com/llm-pricing/gemini-3.8-flash
6. "H100 on RunPod: Pricing, Specs, and How to Rent", DeployBase, 2026.
   https://deploybase.ai/articles/h100-on-runpod-pricing-specs-and-how-to-rent
7. Chen, X., Dai, S., Lyu, J. and Zhou, Y. "Learning in Position-Aware Multinomial Logit Bandits."
   arXiv:2605.17238, May 2026. https://arxiv.org/abs/2605.17238
8. Allouah, A. et al. "What Is Your AI Agent Buying?" (ACES). arXiv:2508.02630.
   https://arxiv.org/abs/2508.02630
9. Blankenstein, T. et al. "BiasBusters." arXiv:2510.00307; ICLR 2026. https://arxiv.org/html/2510.00307v2
10. BiasBusters code and benchmark. https://github.com/thierry123454/tool-selection-bias
11. "Meta Llama 3.1 8B Instruct vs Qwen3 8B", SiliconFlow (tool-calling support).
    https://www.siliconflow.com/zh/models/compare/meta-llama-3-1-8b-instruct-vs-qwen3-8b
12. Laddha, S. et al. "HumanMCP." arXiv:2602.23367. https://arxiv.org/abs/2602.23367
13. Wang, H. "Advertising to Agents." arXiv:2605.23916. https://arxiv.org/abs/2605.23916
14. Li, X., Qiao, F. and Gao, X. "Which Metadata Matters for LLM Tool Selection in MCP?"
    arXiv:2610.14334. https://arxiv.org/abs/2610.14334
15. ML Deadlines, RecSys page, accessed 26 October 2026. https://mldeadlines.com/conference/recsys/
16. Tang, Z. et al. "Toolflation." arXiv:2610.28454. https://arxiv.org/abs/2610.28454

---

Spun off from [Agents Are Users Too: Click Models for How LLM Agents Pick Tools From a Ranked List](https://github.com/ioannisantoniadis/idea-garden/tree/main/ideas/human/2026-10-26-position-bias-agent-tool-selection) in the idea garden. The full paper is in [`docs/paper.md`](docs/paper.md); `STATUS.md` is how the garden follows this project.
