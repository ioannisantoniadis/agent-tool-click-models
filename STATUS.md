---
stage: writing       # where the project is now; see the list below
next_checkpoint: 2026-12-04   # the date of the next decision point (YYYY-MM-DD)
outcome: open            # "open" while running; then one line on what happened
findings: "When an agent picks between equally capable tools in a ranked list, position sometimes decides which one it takes, but the effect is specific to the tool family and mostly small: in the preregistered experiment no position curve learned on one family predicted choices on another better than ignoring position (0 of 8 model \u00d7 condition cells). Both hypotheses were refuted and the study stopped by its own rule on 2026-11-08. With one capable tool per list, models never picked a wrong tool (0 errors in 3,900 trials)."
outputs:
  - {title: "Short paper (draft, not submitted)", path: paper/short.md}
  - {title: "How this study was run by AI agents", path: paper/how-this-was-done.md}
  - {title: "Blog post on how AI agents ran the study (draft, not published)", path: paper/blog.md}
  - {title: "Preregistration", path: PREREGISTRATION.md}
spent: "$18.47 API (of $30 approved)"
updated: 2026-11-27
needs:                   # requests waiting for the author's approval (see "Gates" below)
  - id: blog-publish
    decision: Will you publish the drafted blog post after editing it, ask for changes, or close the project without it?
    why_now: "The post you asked for on 27 November (option (a) of blog-post) is drafted and tested. Publishing it, or deciding not to, is the last step before the project closes."
    cost: "$0 in money. Your time: about 1-2 hours to read, edit and publish (an estimate)."
    recommended_limit: $0
    options: "(a) Publish, on any blog you like. Edits are optional polish; no errors are known. The paper exists only in this private repository, so either put a copy somewhere public (a PDF on your site, say) and link the sentence that sends readers to it ('The short paper gives the full design, every test and its limitations.'), or cut that sentence. (b) Changes: write what to change in the choice text; the next run revises and retests the draft. (c) Close without publishing: the draft stays in the repository."
    output: "(a) one public post; (b) a revised draft; (c) nothing public. After (a) or (c), the next daily run closes the project: it writes the project's one-line outcome and sets the stage to stopped. Once its log entry says the project is closed, pause the routine at the link in the Execution agent section of STATUS.md (the agent can't pause it)."
    recommendation: "(a). The draft opens with the study's size and its null result, and passed five tests in which a separate Claude session that had never seen the project read it and listed what was unclear; each scored 4 of 5, the pass mark. Against it: at about 2,100 words it is longer than the 1,500 planned, and a skeptical reader wanted more statistics than a post can carry. To answer, add this line under approved in STATUS.md, with the day you decide, your option and, for (a), the post's link: - {id: blog-publish, limit: $0, date: YYYY-MM-DD, choice: \"(a) <link>\"}"
    details: paper/blog.md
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
  - {id: blog-post, limit: $0, date: 2026-11-27, choice: "(a) blog post: the next run drafts it from the two documents and tests it on a fresh session; the author edits and publishes it, then the project closes"}
  - {id: blog-publish, limit: $0, date: 2026-11-27, choice: "(c) close without publishing; the draft stays in the repository"}
declined: []             # requests the author turned down: {id, date, note}
ladder: {rung: written-up, reached: {preregistered: 2026-10-27, minimal-experiment-run: 2026-11-08, written-up: 2026-11-10}}   # the output ladder: the rung reached, and the date of each (CLAUDE.md, How to work)
run: {started: 2026-11-28T03:08:00Z, step: "closing the project (blog-publish (c)); correcting the 0-of-8 claim outside the paper ($0)", finished: null}   # the execution agent's run journal (CLAUDE.md, Interruptions)
---

# Status: Agents Are Users Too: Click Models for How LLM Agents Pick Tools From a Ranked List

## Now

The draft blog post on how AI agents ran the study is ready for you to edit: `paper/blog.md`. It
passed five fresh-reader tests and a code review; it is about 2,100 words and has no links yet,
since the repository is private. One decision is yours, filed as `blog-publish`: publish it after
editing, ask for changes, or close without it. Nothing will run or be spent until you decide.

## Waiting for the author

- `blog-publish` ($0; about 1-2 hours of your time): publish the drafted post after editing, ask for
  changes, or close without it. Recommended: publish.

## Log

Newest last. Each entry: the date and at most three plain sentences (what was done, what was found,
what's next). Details are in the commits and `experiments/LOG.md`; older entries are in `docs/history.md`.

- 2026-11-15 (Claude, in a session with the author): the garden's kit was updated (idea-garden #99), so this repo has a new `CLAUDE.md`, a new `WRITING.md` and a daily test workflow; read both files before working. Before other work, the next run brings this file to the template in `STATUS.template.md` (Now, Waiting for the author, the last ten log entries with older ones moved to `docs/history.md`, Execution agent, How this file works), keeping everything in the front matter, then deletes the template. If the test workflow fails, making it pass is the next deliverable.
- 2026-11-16: brought this file to the kit's template (older log entries and the two author's notes
  moved verbatim to `docs/history.md`), set `ladder`, and made the cleanup pass: removed the superseded
  methods draft and the code of the old one-capable E1 design and E2's never-run swap trials ($0, no
  calls). E0's, E0b's and E1's trials still rebuild byte-identical to their logged hashes, and the
  tests pass. Nothing new is waiting for you; the blog-post decision is still yours.
- 2026-11-17: made the layout pass the garden asked for ($0, no calls). Nothing needed moving: there
  are no requirements files, and `BUDGET.md` stays at the root because the preregistration cites it by
  path (the garden's note listed it as moved to `docs/`, but it never was). Tests pass, and the paper,
  its figures and `paper/how-this-was-done.md` regenerate byte-identical; the blog-post decision is
  still yours.
- 2026-11-18: no new commits, issues or author input since yesterday, and yesterday's scheduled test
  run passed, so nothing to do ($0, no calls); the oldest log entry moved to `docs/history.md`. The
  project is still waiting for your decision on the blog post; nothing is waiting for approval.
- 2026-11-19: no new commits, issues or author input since yesterday, and yesterday's scheduled test
  run passed, so nothing to do ($0, no calls); the pre-push check reran the tests (176 pass, 1
  skipped on this shallow clone). The project is still waiting for your decision on the blog post;
  nothing is waiting for approval.
- 2026-11-20: finished the kit update ($0, no calls). A leftover merge conflict in `CLAUDE.md` is
  resolved (`BUDGET.md` stays at the root), and the blog-post choice is now the request `blog-post`,
  as the kit requires, after two fresh-reader tests (4/5 each). Wrote the post-mortem the kit now asks
  for after the minimal experiment, with five lessons for the garden; the blog-post decision is yours.
- 2026-11-24: no new commits, issues, returns or author input since 20 November, and the daily
  test runs of 21–23 November passed, so nothing to do ($0, no calls); the pre-push check reran the
  tests (176 pass, 1 skipped on this shallow clone). The `blog-post` decision is still yours; the next
  checkpoint moves to 1 December as a reminder.
- 2026-11-25: checked inputs after your kit v1.1.1 merge ($0, no calls). Its three test-workflow
  runs failed without starting (no runner was assigned and 0 minutes were billed), which fits the
  Actions minutes being used up, as the kit's own note says; nothing in the repo can fix that, and
  the suite passes here (176 pass, 1 skipped on this shallow clone). The `blog-post` decision is still yours.
- 2026-11-26: no new commits, issues, pull requests, returns or author input since yesterday ($0, no
  calls); no scheduled test-workflow run appears after the failed runs of 25 November, consistent
  with the Actions minutes still being used up. The pre-push check reran the suite here (176 pass, 1
  skipped on this shallow clone). The `blog-post` decision is still yours.
- 2026-11-27: you approved `blog-post` (a), so this run drafted the post ($0, no API calls), with
  every number filled in by a tested script from the paper's and the account's number files. It
  passed five fresh-reader rounds (4/5 each) and a code review whose findings were fixed. The draft
  waits for you under `blog-publish`.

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
