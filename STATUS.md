---
stage: scaffolding       # where the project is now; see the list below
next_checkpoint: 2026-11-03   # the date of the next decision point (YYYY-MM-DD)
outcome: open            # "open" while running; then one line on what happened
updated: 2026-10-27
needs:                   # requests waiting for the author's approval (see "Gates" below)
  - id: pilot-api
    what: >-
      E0 pilot (README "Riskiest assumption first"; PREREGISTRATION.md E0) - 1,300 tool-choice calls
      per model on Claude Haiku 5.5, Claude Sonnet 5.5 and Qwen3-8B (served via OpenRouter, provider
      pinned), 3,900 calls in all. Needs an OpenRouter key for this project in OPENROUTER_API_KEY. Runs
      only once the list generator and harness are built and dry-run on mocks (target 2 Nov).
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
approved: []             # the author's approvals: the id of a request, its hard limit, the date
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

## Log

- 2026-10-27: spun off from the idea garden (https://github.com/ioannisantoniadis/idea-garden/tree/main/ideas/human/2026-10-26-position-bias-agent-tool-selection).
- 2026-10-27: gates added (`needs`/`approved`); first checkpoint moved to 2026-11-03; an execution agent now works on this repo daily.
- 2026-10-27: PREREGISTRATION.md completed from docs/paper.md §5 and committed (H1, H1b, H3, H4 with
  exact thresholds; H2/H5 deferred to M6). Conditional-logit fitting code (`src/clickmodels/`) with 12
  passing tests on synthetic agents, checked against statsmodels. Gate `pilot-api` (~$21, limit $30)
  requested. Next: settle the data source (HumanMCP release vs MCP-Zero fallback) and license, then
  the list generator and the harness with a mocked-provider dry run. Author: please confirm open
  decision 3 (default temperature, temperature 0 on a 20% subset) before E0 runs.
