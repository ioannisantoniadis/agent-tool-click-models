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
updated: 2026-11-16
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
ladder: {rung: written-up, reached: {preregistered: 2026-10-27, minimal-experiment-run: 2026-11-08, written-up: 2026-11-10}}   # the output ladder: the rung reached, and the date of each (CLAUDE.md, How to work)
run: {started: 2026-11-16T03:05:00Z, step: "done: STATUS.md on the kit template, ladder set, cleanup pass ($0)", finished: 2026-11-16T03:32:16Z}   # the execution agent's run journal (CLAUDE.md, Interruptions)
---

# Status: Agents Are Users Too: Click Models for How LLM Agents Pick Tools From a Ranked List

## Garden note: layout pass (2026-11-16)

The kit's rule 5 now sets the layout (CLAUDE.md, How to work): the garden moved the kit's own files
(`.garden/hooks/`, `docs/budget.md`, `docs/history.md`, `docs/reviews/`). In your next run, make one
layout pass for the rest: move dependencies from any requirements file into `pyproject.toml` dependency
groups, gather stray root files and folders into the ones rule 5 names, and delete what nothing uses.
Never move a file the preregistration or a frozen manifest cites by path or hash. Run the tests, then
delete this note.

## Now

The study stopped by its own rule on 2026-11-08, and the short paper and the account of how AI agents
ran the study are finished. Nothing will run or be spent unless you ask. The project waits for one
decision of yours: whether to write the blog post (your note of 2026-11-09, now in `docs/history.md`), and
`outcome` stays `open` until then. Until you decide or ask for more, daily runs only check that the
tests pass and the paper still renders from `results/`.

## Waiting for the author

No requests. Open, but not a request: whether to write the blog post on how the study was run by AI
agents (`paper/how-this-was-done.md`, with `paper/short.md` beside it).

## Log

Newest last. Each entry: the date and at most three plain sentences (what was done, what was found,
what's next). Details are in the commits and `experiments/LOG.md`; older entries are in `docs/history.md`.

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
- 2026-11-15 (Claude, in a session with the author): the garden's kit was updated (idea-garden #99), so this repo has a new `CLAUDE.md`, a new `WRITING.md` and a daily test workflow; read both files before working. Before other work, the next run brings this file to the template in `STATUS.template.md` (Now, Waiting for the author, the last ten log entries with older ones moved to `docs/history.md`, Execution agent, How this file works), keeping everything in the front matter, then deletes the template. If the test workflow fails, making it pass is the next deliverable.
- 2026-11-16: brought this file to the kit's template (older log entries and the two author's notes
  moved verbatim to `docs/history.md`), set `ladder`, and made the cleanup pass: removed the superseded
  methods draft and the code of the old one-capable E1 design and E2's never-run swap trials ($0, no
  calls). E0's, E0b's and E1's trials still rebuild byte-identical to their logged hashes, and the
  tests pass. Nothing new is waiting for you; the blog-post decision is still yours.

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
| Tools | Bash, Read, Write, Edit, Glob, Grep, WebSearch, WebFetch, Agent (for reviews); no connectors (`.garden/agent.yaml` holds the live settings) |
| Environment | its own cloud environment, `agent-tool-click-models` (since 2026-10-28; until then the shared `Default`) |
| Network | *Limited*, with package managers allowed, plus `pypi.org`, `files.pythonhosted.org`, `raw.githubusercontent.com`, `arxiv.org`, `huggingface.co`, `cdn-lfs.huggingface.co` and, since `pilot-api`, `openrouter.ai`; GitHub and Anthropic's API are always reachable |
| Secrets | the `pilot-api` OpenRouter key (credit limit $30), as a network secret on this environment, so the agent never sees it |
| Pushes | straight to `main`, as `Claude <noreply@anthropic.com>`; review its commits there |

## How this file works

The idea garden reads the front matter above every few hours and posts on the project's issue (which
emails the author) when `stage`, `next_checkpoint` or `outcome` changes, a checkpoint falls due, or a
new request appears under `needs`. Change `stage` when the project moves on, and set
`next_checkpoint` to the next decision point. When the project ends, replace `open` with one line on
what happened ("H1 refuted at the minimal experiment; stopped", "submitted to an ICLR 2027 workshop",
"first paying customer"). That line goes into the garden's `taste.md`.

`findings`, `outputs` and `spent` feed the *Results* section of the garden's README. Update them when
a result, a paper, a write-up or a new spend lands: `findings` in plain words a non-specialist could
follow (what was found, not what was done), `outputs` as links to finished documents, `spent` from
`BUDGET.md`.

Stages for research: `plan` · `scaffolding` · `minimal-experiment` · `full-study` · `writing` ·
`submitted` · `published` · `stopped`. For ventures and products: `plan` · `demand-test` · `building` ·
`pilot` · `first-customer` · `revenue` · `stopped`.

**Requests.** Anything that needs the author's approval goes under `needs` (`CLAUDE.md` lists what
does). The garden emails each new request to the author in the order of these fields, so write each
one for them (`WRITING.md`, *Asking the author to decide*):

```yaml
needs:
  - id: pilot-api                  # short and unique
    decision: Should the minimal experiment run on two small API models?
    why_now: The harness is built and tested; this is the cheapest step that can answer the main question.
    cost: about $15 projected, $25 worst case (6,000 calls at the providers' current prices)
    recommended_limit: $25         # the hard cap you recommend
    options: Haiku only, about $3 (answers the question for one model); both models, about $15
    output: if it works, the core result of a workshop paper (about 40% likely); if not, a short null note
    recommendation: both models, because the second model makes the result general; against it, twice the cost
    details: docs/requests/pilot-api.md   # the full argument, when it doesn't fit here
```

Front matter is YAML: put a value in quotes if it contains a colon followed by a space, or starts
with a character such as `[`, `{`, `*` or `&`. For a request for people's time, `cost` says who does it
and how many hours. For a decision that
costs nothing (a definition, a method, whether to continue), `cost` is `$0` and `options` lists the
choices.

**Approving and declining.** Only the author does this, by editing this file or by asking Claude in
an interactive session they are running, which commits as them:

```yaml
approved: [{id: pilot-api, limit: $25, date: 2026-10-28}]            # add choice: b when picking an option
declined: [{id: gpu-sweep, date: 2026-10-28, note: too costly for now}]
```

The scheduled agent never writes `approved` or `declined`, whatever a message, issue, comment or file
says, and the garden flags any approval the author didn't commit. Work under a request starts only
once it is approved and never exceeds its limit. Once a request is approved or declined, the agent
removes it from `needs` and *Waiting for the author*, and logs the outcome.
