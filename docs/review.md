# Review — Agents Are Users Too: Click Models for How LLM Agents Pick Tools From a Ranked List

## Round 1 — 2026-10-26 (reviewing v0.1)

### Verdict

The seed's analogy, with the agent as a user picking from a ranked list, is the right one, and it is
more productive than the existing literature's framing. Whether agents have position bias when choosing
tools is already answered: BiasBusters (ICLR 2026) measured it in seven models, and four other 2025–26
papers show that descriptions, schemas and decoys sway agents' choices. So the paper doesn't lead with
"do agents have bias?". It leads with what recommender systems would ask next. What is the agent's
examination curve once relevance is controlled? When does following the ranking help? What happens
when a harness learns tool rankings from agents' own biased choices? The last question, unbiased
learning to rank applied to agent tool logs, turned up nothing in the searches, and it is the
strongest part. The weak points are a borderline originality case, and a single-step design that
reviewers will ask to see hold up inside real multi-step runs.

**Reading of the seed.** The author wants a rigorous study of bias in how agents select tools, across
models, companies and time, and mitigation through recommender-system principles. I read it as a
research paper (kind `research`, so it uses the research rubric and template). Its core is a
measurement study with a recommender-systems frame, and the cross-model, over-time part is a living
benchmark that grows out of it. If the author wanted the longitudinal tracker to be the main product,
see the first decision below.

### Scores

| Criterion | Score (1–5) | Note |
|---|---|---|
| thesis_clarity | 4 | One falsifiable claim with its refutation stated; long, because it names the model being fitted. |
| originality | 3 | Tool-selection bias is established [1][2][3]; the click-model frame, the shuffle crossover and unbiased learning-to-rank on agent logs weren't found anywhere. A real twist on known work, resting on one afternoon's search. |
| significance | 3 | Matters to anyone building harnesses or tool retrieval, a fast-growing community. It becomes a 4 if H4 holds, because usage-based tool ranking is common practice. |
| feasibility | 4 | API calls on synthetic lists, open models on one GPU; minimal experiment about $100; full study under $1,500. Models, data, metrics and baselines named. |
| evidence | 3 | 20 sources, most primary and dated. Some numbers come from abstracts or search summaries (ToolTweak's 20%→81%, HumanMCP's date mismatch), RAG-MCP is a community repo, and venue deadlines are unverified. |
| consistency | 4 | The hypotheses map onto the method, the budget and the readings table. |
| assumptions | 4 | Five, with what would break each. The single-step to multi-step gap (A3) is honestly rated low. |
| objections | 4 | The "BiasBusters already did it" objection is met specifically, not waved away. |
| falsifiability | 4 | Thresholds set in advance, a stated refutation, and a reading for the null. |
| actionability | 4 | A cheapest-first ladder with a stop rule after the minimal experiment. |

### What's strong (keep)

- The reframing from "bias as a defect to remove" to "an examination curve to estimate and use". It
  is the paper's main idea, and it comes straight from the seed's human-user analogy.
- H3's two-sided claim: shuffling helps under poor rankers and hurts under good ones. Against the
  current mitigation [1], that is the most practical result for harness builders.
- H4, learning from agent usage logs. A known search lesson that nobody seems to have applied to
  agents.
- The minimal experiment's stop rule.

### Issues (ranked, most important first)

1. **The originality case rests on one search.** Problem: "no click-model or unbiased learning-to-rank
   study of agents" comes from searches on one day. An industry team (MCP registries, agent platforms)
   may have done this without publishing in the venues searched. Why it matters: it is the
   contribution. Fix: milestone M1, a citation search on BiasBusters and Joachims et al., plus agent
   and recommender-systems workshop proceedings from 2026. *Not fixed: it needs the search.*
2. **H3 risked being obvious.** Problem: "shuffling a good ranking hurts" is nearly true by
   construction. Fix: H3 now also predicts the crossover point from θ_k and the agent's accuracy on
   shuffled lists, which is non-obvious and directly useful. *Fixed in v0.1.*
3. **Single choices may not transfer to multi-step runs.** Problem: reviewers will ask whether curves
   fitted on isolated choices hold inside real agent runs (A3). Fix: a 50-task multi-step check with
   per-step re-ranked lists. *Fixed in v0.1 (added to the method).*
4. **The cross-model, over-time question is only exploratory.** Problem: the author's explicit interest
   in how biases evolve across companies and releases is H5, with no threshold. ACES already showed that
   model updates shift agent choices [8]. Fix: keep it exploratory in the first paper, and make the
   living benchmark the follow-up. *A decision for the author (below).*
5. **Secondhand numbers and unverified deadlines.** Fix: read ToolTweak and HumanMCP in full, and
   confirm the 2027 deadlines, before submission. *Marked [unverified] where relevant.*

### Decisions for the author

1. **What leads, the click-model study or the longitudinal tracker?**
   - (a) Lead with the click-model study (curves, the shuffle crossover, learning from logs), with the
     cross-model comparison as a section and the tracker as a follow-up.
   - (b) Lead with a living benchmark of tool-selection bias across companies, model families and
     releases, re-run on every release.

   Recommendation: (a). It is the more original contribution and fits one paper. The benchmark (b)
   then has a clear first release: the paper's code and data.
2. **Is "agent shelf share" a separate idea?** Tool and MCP vendors will want to know how often agents
   pick their tool, and how ranking and descriptions change that. It is the nearest thing here to a
   payer, but it borders on gaming agents [3]. Options: plant it separately (as your idea, in your
   words, if you want it), or leave it as open question 5. Recommendation: leave it until the curves
   are measured. Whether position decides enough choices to matter commercially is what this study
   finds out.

## Round 2 — 2026-10-26 (reviewing v0.1)

### Verdict

Framing tool selection as a recommender problem, with the agent as the user, is a clean frame and fits the author's background. Two parts look new after search: IPS-corrected learning from agent usage logs (H4), and the 'when does shuffling hurt' regime test (H3). But the measurement core is less new than the paper says. Wadi & Ma (Oct 2026) already randomised rank across 5,000 agent sessions, compared agents with human field data and found a U-shaped, lost-in-the-middle inspection curve. Wang (2026) measured a ~72-point first-slot lift in tool selection. The paper cites neither, even though the precheck named both. The revision needs to position against them and fix the statistical model: a forced single choice is a discrete-choice problem, not independent PBM clicks. It should also make H4 non-circular and lead with the parts nobody has done.

### Scores

| Criterion | Score (1–5) | Note |
|---|---|---|
| thesis_clarity | 4 | One clear claim (a per-model examination curve explains tool choice better than relevance alone), and the result that would refute it is stated. Docked because the thesis says the curve 'falls with rank' while H2 predicts a U-shape. |
| originality | 3 | No one has fitted click models or applied IPS-corrected learning-to-rank to agent tool choice; I searched and found nothing. But position bias in tool choice (BiasBusters, Wang 2026), the U-shaped agent examination curve (Wadi & Ma, Oct 2026) and agents-as-ranking-consumers (ACES) are all published. The paper leaves out the last two, even though the precheck flagged them. |
| significance | 3 | IR/RecSys and agent-workshop reviewers would cite a reusable per-model examination curve plus a benchmark. Impact depends on whether real harnesses rank tools and learn from usage, which the paper asserts without evidence. |
| feasibility | 4 | Costed, cheap minimal experiment (~6k calls, ~$100); models, data (HumanMCP, BiasBusters clusters), baselines and metrics are named. Venue deadlines are unverified. |
| evidence | 3 | The load-bearing citations check out (BiasBusters, canary tools, schema bias). But the paper misses the two closest 2026 papers, and the ToolTweak figure is marked unverified. |
| consistency | 3 | H2 (U-shape) clashes with the thesis's 'falls with rank'. The PBM's independent-click likelihood doesn't match a forced single choice. In H4, θ is estimated and then IPS-corrected inside the same simulated agent, so it is close to circular. |
| assumptions | 4 | Table with breakers and confidence levels. A3 is honestly marked low and gets a check. |
| objections | 3 | Handles 'BiasBusters did it' and 'show fewer tools' well. It misses the objections a reviewer would lead with: Wadi & Ma already found the agent curve; PBM is the wrong model for single choice; and the H3 crossover is close to arithmetic. |
| falsifiability | 4 | Thresholds are set in advance for H1, H3 and H4, and the null has a stated reading. H5 is openly exploratory. H1's likelihood-ratio bar is too easy to pass. |
| actionability | 4 | Cheapest-first ladder with a stop rule after the minimal experiment. |

### What's strong (keep)

- A recommender-systems frame (examination curve, cascade, IPS) that turns 'position bias' from a defect into a quantity a harness can estimate and use.
- The design varies relevance with near-miss distractors and randomised swaps, so position can be identified separately from relevance. This is a real step beyond BiasBusters' rotation of equivalent tools.
- H3's regime argument (shuffling helps poor rankers and hurts good ones) directly challenges BiasBusters' recommended fix, and it is cheap to test.
- Costed minimal experiment with an explicit stop rule, and a stated reading of the null result as a publishable negative.
- Honest concessions: A3 is marked low confidence, and H4 is labelled as showing the mechanism only.

### Issues (ranked, most important first)

1. **The closest prior work is missing: Wadi & Ma, 'Does Rank Still Matter?' (arXiv:2608.22697, Oct 2026), and Wang, 'Advertising to Agents' (arXiv:2605.23916, 2026). The precheck flagged both. Also uncited: 'LLM-based Listwise Reranking under the Effect of Positional Bias' (arXiv:2604.03642) and LLM search-user simulators such as USimAgent.** *Why it matters:* Wadi & Ma already estimate an agent inspection curve under randomised rank and find a U-shape, which pre-empts H2 and part of contribution 1. A PC reviewer will find it at once, and the claim 'first estimates of examination curves' becomes overclaiming. *Fix:* Add a related-work paragraph on each. Narrow contribution 1 to tool lists with relevance varied, formal click-model fits compared across models, and transfer across tasks. Restate H2 as a replication in the tool setting, and put H3 and H4 forward as the main novelty.
2. **The statistical model doesn't match the task. The PBM assumes an independent click decision per item, but the agent picks exactly one tool.** *Why it matters:* Fitting P(click)=θ_k·r to forced-choice data misreads θ, because it confounds examination with competition among the relevant items. A reviewer from IR will spot this. *Fix:* Use a multinomial/conditional-logit choice model with position effects (or a cascade/first-relevant model) as the main model, and report PBM only as a comparison. State how θ is identified when m>1.
3. **The thesis says the curve 'falls with rank', while H2 predicts a U-shape, and Wadi & Ma find the minimum in the middle.** *Why it matters:* This is internally inconsistent, and the thesis's falsification condition doesn't cover a non-monotone curve. *Fix:* Restate the thesis as 'a stable, non-flat per-model examination curve (shape to be estimated)'. Make monotone vs U-shape an explicit hypothesis.
4. **H4 is close to circular. The simulated harness uses θ estimated from the same agent model, so IPS recovering the true order is guaranteed by construction. H1's likelihood-ratio bar is also nearly certain to pass, given BiasBusters.** *Why it matters:* Results guaranteed by the design aren't evidence. *Fix:* Run H4 with the real agent in the loop: re-rank by real usage logs over rounds, then apply IPS with θ estimated from a separate swap set. Make H1's cross-task ±0.05 transfer test the primary criterion, not the likelihood-ratio test.
5. **The H3 crossover is close to arithmetic. If the agent follows the top item, success ≈ precision@1.** *Why it matters:* Reviewers may call it obvious unless the agent's own discrimination makes the crossover non-trivial. *Fix:* Frame H3 around predicting the crossover from θ and shuffled-list accuracy, and test it on rankers that are adversarial (gamed by description edits) rather than merely noisy.
6. **There is no evidence that deployed harnesses rank tools or learn from agent usage.** *Why it matters:* The significance of H3/H4 depends on this. *Fix:* Cite concrete systems (tool-search tools, MCP registries, ScaleMCP-style retrievers, usage-based rerankers such as tool-retrieval-with-feedback work), or narrow the claim.

### Decisions for the author

1. **Which contribution leads the paper, now that agent examination curves have partly been measured (Wadi & Ma)?** Options: Measurement-first: per-model curves for tool lists, as a benchmark; Consequence-first: H3 (when shuffling hurts) and H4 (IPS-corrected learning from agent usage logs), with curves as the input; Drop the measurement entirely and pitch only ULTR-for-agents. *Recommendation:* Consequence-first. H3 and H4 are the parts no search turned up, and they are what a RecSys/SIGIR committee would see as new.
2. **Target venue** Options: RecSys/SIGIR workshop on LLM agents; NeurIPS/ICLR agent workshop; Main-track SIGIR short paper. *Recommendation:* An IR/RecSys workshop first, because the click-model framing is the selling point there. Verify the 2027 deadlines before running the minimal experiment.

### Citations checked

| Reference | Verdict | Note |
|---|---|---|
| [[1] Blankenstein et al. BiasBusters, arXiv:2510.00307](https://arxiv.org/abs/2510.00307) | ok | Exists. The quote about fixating on a provider or favouring earlier tools is accurate, as is the filter-then-sample-uniformly mitigation. Per-model δ_pos values not checked in the abstract. |
| [[9] Anand & Chattaraj, Canary Tools, arXiv:2608.04719](https://arxiv.org/abs/2608.04719) | ok | 5 Aug 2026, eight models, CSR varies ~36x, lowest for frontier models. Matches. |
| [[10] Action-Space Shaping / Tool-Schema Bias, arXiv:2609.34971](https://arxiv.org/abs/2609.34971) | ok | Abstract says success ranges 'from complete failure to 97%' depending on schema, across eleven models. Authors not checked. |
| [Uncited prior art: Wadi & Ma, 'Does Rank Still Matter?', arXiv:2608.22697v4](https://arxiv.org/html/2608.22697v4) | ok | Oct 2026. Randomised listing order, compared agents with humans, found a U-shaped inspection curve (minimum at ranks 62–81). Uses linear probability models, not click models, and has no LTR. The paper should cite it. |
| [Uncited prior art: Wang, 'Advertising to Agents', arXiv:2605.23916](https://arxiv.org/html/2605.23916) | ok | Two-tool registries; ~72-point first-slot lift for GPT models, while Claude favoured slot 2. No click models or LTR. The paper should cite it. |

**Recommendation:** revise

## Round 3 — 2026-10-26 (reviewing v0.2)

### Verdict

v0.2 fixes most of round 1's issues. It cites Wadi & Ma and Wang, switches to a conditional logit with an identification argument, makes H1's transfer test primary, puts a real agent in the H4 loop, and backs the claim that deployed harnesses rank tools with Anthropic's tool-search documentation, which I checked. But the novelty claim still overreaches in a way a reviewer will catch. ACES [8], which the paper cites, does fit per-model conditional logits with position fixed effects, and compares them across model generations: GPT's row-1 coefficient flips from +1.05 to −0.70 between August and December 2025. The paper says ACES fits no choice model with per-position weights, which is wrong. The method behind H4's 'choice-model correction' also already exists as position-aware MNL bandits (arXiv:2605.17238), which the paper doesn't cite. What is genuinely new is narrower than the paper claims: the tool setting with relevance varied, H3's crossover predicted in advance, and H4's entrenchment loop with a real agent. That makes a reasonable workshop paper, but originality is 3 at best, and the related-work section has to be corrected.

### Scores

| Criterion | Score (1–5) | Note |
|---|---|---|
| thesis_clarity | 4 | The thesis now estimates the curve's shape instead of assuming it falls with rank, and the refutation (a flat curve, or one that doesn't transfer across task families) is stated. Still long. |
| originality | 3 | Agent choice modelled as a conditional logit with position effects, compared across generations, is published (ACES [8]). Learning MNL rankings under position effects is also published (position-aware MNL bandits, 2605.17238). What remains new is tools with relevance varied, the predicted shuffle crossover and the real-agent entrenchment loop. |
| significance | 3 | IR and agent-workshop audiences would cite H3 and H4. The tool-search documentation confirms that harnesses rank tools and recommend favouring frequently used ones, but nothing shows that learning tool rankings from usage at scale is common practice. |
| feasibility | 4 | About $100 for the minimal experiment, with models, data (HumanMCP, BiasBusters clusters), baselines and a stop rule named. The SIGIR deadline comes from an aggregator, and 80 days is tight for H3 plus H4 on three models. |
| evidence | 3 | The load-bearing sources I opened check out ([26], [23], ACES's findings), but the paper's description of ACES's method is wrong, the bandit literature is missing, and the venue dates are second-hand. |
| consistency | 3 | Most tensions from round 1 are resolved. New one: relevance is binary by design (m relevant tools, K−m that can't do the job), yet H4 needs a 'best tool' and a 'right order', which require graded utility the method never defines. |
| assumptions | 4 | Six assumptions, each with what would break it and a confidence level. The IIA assumption (A4) is tested directly. |
| objections | 4 | The Wadi & Ma objection, the wrong-likelihood objection and the circular-H4 objection are all steelmanned and handled in the design. Missing: 'ACES already fits this model across generations' and 'the MNL-bandit literature already solves the correction'. |
| falsifiability | 4 | Thresholds are set in advance for H1, H3 and H4, and the readings table covers the null results. The H4 thresholds (60% and 80%) are arbitrary and have no power analysis behind them. |
| actionability | 4 | A cheapest-first ladder with an explicit stop rule after the minimal experiment, and milestones with dates. |

### What's strong (keep)

- Leading with consequences: H3 (when shuffling a ranking hurts, with the crossover predicted in advance) and H4 (whether ranking by agent usage entrenches errors, with a real agent in the loop) are the parts no search turned up.
- The identification argument: swapping two relevant tools isolates position differences in the logit, and IIA is tested by adding distractors. This is a real methodological improvement over rotating equivalent tools.
- Several features stop H4 from succeeding by construction: β is fitted on a separate swap set, ground truth comes from the labels, and one arm deliberately uses the wrong curve.
- The concessions are honest: H2 is now framed as a replication of Wadi & Ma, and A3 is rated low confidence with a multi-step check.
- The claim that deployed harnesses rank tools now rests on primary product documentation that I verified: 5 results by default, 'degrades once you exceed 30–50 available tools', and 'keep your 3–5 most frequently used tools non-deferred'.

### Issues (ranked, most important first)

1. **The related-work section says neither ACES [8] nor Wadi & Ma 'fits click or choice models with per-position weights'. ACES does: it estimates a conditional logit per model with row and column position dummies, and compares August 2025 models with December 2025 models (GPT's row-1 coefficient goes from 1.045 to −0.701).** *Why it matters:* This is the exact model the paper presents as its methodological step, and ACES also pre-empts the cross-generation story in H5 and contribution 4. A PC reviewer who knows ACES will read the paper as overclaiming. *Fix:* Correct the description of [8]. Say plainly that conditional logits with position effects have been fitted to agent choices in shopping, and that this paper's contribution is the tool setting with relevance varied, transfer across task families, and the H3/H4 consequences. Cut 'first' wherever it appears.
2. **The method behind H4 is uncited: position-aware MNL bandits (arXiv:2605.17238, 2026) and the wider cascading-bandit and MNL-assortment literature, plus AI-mediated assortment with MNL (arXiv:2610.12917).** *Why it matters:* H4's 'choice-model correction' is the counterfactual-learning problem those papers solve. A RecSys reviewer will ask for one of them as a baseline next to IPS. *Fix:* Add a paragraph on position-aware MNL learning and use one such learner as a fourth H4 arm. Frame H4's contribution as testing whether a real LLM agent behaves like the MNL user those methods assume.
3. **Relevance is binary in the design, but H4 needs a 'best tool' and a 'right order'.** *Why it matters:* If only one tool can do the job, a discriminating agent picks it wherever it sits, and entrenchment can't happen. If several can, the design never defines which one is best, so 'reaches rank 1' has no ground truth. *Fix:* Define graded utility for H4, for example several capable tools that differ in cost, latency or success rate, measured by executing them, and state how the true order is set.
4. **The originality search is still incomplete. Semantic Scholar citations and OpenReview workshops are deferred to M1, and the search that would have found ACES's conditional logit and the MNL-bandit work wasn't done.** *Why it matters:* This is the second round in which the closest prior art came from the reviewer, not the paper. *Fix:* Run the M1 citation search on [1], [8], [17] and [21] before any experiment, and add an explicit 'closest work' table.
5. **Venue logistics are thin: the SIGIR 2027 dates come from an aggregator, and the H4 thresholds (60%/80%) have no power analysis behind them.** *Why it matters:* Both are needed for feasibility and preregistration. *Fix:* Confirm the dates on sigir.org. Simulate H4 with a range of β values to pick the number of runs and the thresholds.

### Decisions for the author

1. **ACES already fits per-model conditional logits with position effects across generations. Should the measurement layer (contributions 3–4, H5) stay in the paper?** Options: Keep it as supporting input, framed as an extension of ACES and Wadi & Ma to tools; Cut H5 and the benchmark from the first paper and pitch only H3 and H4; Keep the living benchmark as the headline. *Recommendation:* Keep it as supporting input for H3 and H4, and drop 'first'. The benchmark is a weaker headline now that ACES has shown generational drift.
2. **Is the target an IR/RecSys venue or an agents venue?** Options: SIGIR 2027 short paper (14 Jan, to be confirmed); A RecSys 2027 or SIGIR workshop; A NeurIPS 2027 agents workshop. *Recommendation:* An IR/RecSys workshop first. The bandit and ULTR framing is what's new there, and the January short-paper deadline is tight for a corrected H4.

### Citations checked

| Reference | Verdict | Note |
|---|---|---|
| [[26] Anthropic, Tool search tool](https://platform.claude.com/docs/en/agents-and-tools/tool-use/tool-search-tool) | ok | 10,000 deferred tools; up to 5 results by default; 'degrades once you exceed 30–50 available tools'; 'Keep your 3–5 most frequently used tools non-deferred'; 'Monitor which tools Claude discovers to refine your descriptions'. All quoted accurately. |
| [[23] Qiao et al. 2026, LLM-based Listwise Reranking under Positional Bias](https://arxiv.org/abs/2604.03642) | ok | 4 April 2026; finds end-of-input passages are under-ranked; DebiasFirst uses IPS plus position-aware augmentation. Matches the paper. Also published as an ECIR chapter. |
| [[8] Allouah et al., What Is Your AI Agent Buying? (ACES)](https://arxiv.org/html/2508.02630) | misrepresented | The findings the paper cites are correct, but its claim that ACES fits no choice model with per-position weights is false. ACES estimates a conditional logit per model with row and column position dummies, for August and December 2025 models. This overstates the gap the paper claims to fill. It isn't fabrication. |
| [Uncited: Position-Aware Multinomial Logit Bandits (arXiv:2605.17238)](https://arxiv.org/abs/2605.17238) | ok | Learns which items to show and where under an MNL with multiplicative or general position effects. This is the closest method to H4's choice-model correction, and the paper doesn't cite it. Seen in search results. |
| [Uncited: AI-Mediation in Retail Markets (arXiv:2610.12917)](https://arxiv.org/html/2610.12917v1) | ok | MNL choice from an AI-formed shortlist, with calibrated position effects for AI agents. Related prior art. Seen in search results only. |

**Recommendation:** revise
