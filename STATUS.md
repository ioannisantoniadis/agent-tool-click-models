---
stage: scaffolding       # where the project is now; see the list below
next_checkpoint: 2026-11-03   # the date of the next decision point (YYYY-MM-DD)
outcome: open            # "open" while running; then one line on what happened
updated: 2026-10-27
needs: []                # requests waiting for the author's approval (see "Gates" below)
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
