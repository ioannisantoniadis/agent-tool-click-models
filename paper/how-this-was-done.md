# How this study was run: AI agents with light human supervision

*Material for a possible blog post, as the author asked on 2026-11-09. Built from the repository's
own records up to commit `1029dba` (2026-11-10). Nothing here is estimated from memory: every
number is read from those records by `scripts/19_howto.py`, and the dates and quotations come from
the git history and the dated log in `STATUS.md`.*

The study asked whether LLM agents choosing a tool from a ranked list behave like the users of click
models in web search, with a position effect that a model fitted on one tool family can predict for
another. It ran from 2026-10-27 to 2026-11-10, and the short paper (`paper/short.md`) reports
the answer: no transferable position curve was found, and wrong-tool choices were rare. This
document is about how that answer was produced.

## At a glance

| | |
|---|---|
| Calendar time | 2026-10-27 to 2026-11-10: 15 days; the agent committed on 15 of them |
| Commits | 137 in all. The execution agent: 118 (of them 44 automatic E1 checkpoints and 20 run-journal updates, so 54 carrying work). The author: 19 (13 made by Claude in an interactive session at the author's instruction, 6 the author's own edits) |
| Decisions and approvals | 10 gates, every one approved in a commit by the author (0 by the agent); 4 allowed spending, 6 were $0 decisions; 7 were decided the day they were asked |
| Money | $18.47 of API calls logged by the code ($17.53 by the OpenRouter key's own count), for 26,820 paid model calls |
| Code | 51 Python files, 6,927 lines, 152 test functions, 18 numbered scripts |
| Records | 76 rows in `experiments/LOG.md` (every run, dry runs and failed starts included); 4 dated deviations in `PREREGISTRATION.md` |

The money is API spend only. The agents ran on the author's Claude subscription, whose usage the
records do not measure, and neither the agents' hours nor the author's time were logged.

## Who did what

**The agents.** Two kinds of Claude session wrote to the repository. The *execution agent* is a
scheduled routine: Claude Code in Anthropic's cloud, on the author's Claude subscription,, started daily at 03:00 UTC with
the instruction to read `CLAUDE.md`, do the next step that needs no approval, ask for anything that
does, and push (`STATUS.md`, "Execution agent"). The author also opened *interactive sessions* with
Claude to record decisions; those commits carry the author's name and a Claude co-author line. Between
them the agents:

- completed the preregistration from the proposal on the first day, and wrote every later change to it
  as a dated deviation;
- wrote all the code: the data pipeline (`01_fetch.py` to `04_design.py`), the call harness with its
  spending limit in code (`05_run.py`), the parser, the choice-model fits and comparison models, the
  preregistered analyses with bootstrap intervals, the checks of decision rules on synthetic agents,
  the checkpointing of paid runs, and the paper's renderer and figures;
- ran every experiment, dry runs on mocked models first, and logged each one;
- wrote each gate request with its cost worked out, a recommended hard limit and cheaper options;
- proposed the design changes after each result (the harder variant E0b, the identification guard, E1
  rebuilt on lists with two capable tools) and calibrated the new decision rules on synthetic agents
  before any paid call;
- wrote the short paper, its related-work section checked against each source's abstract page, and
  this document.

**The author.** The idea came from the author's idea garden, and the plan, proposal and reviews
arrived with the first commit; this document does not cover how they were made. In this repository
the author:

- set the rules: `CLAUDE.md` (preregister first, results only from code, log every run, gates for
  anything that costs money), and changed it in 4 later commits: the
  gates themselves and that only the author may approve (both 2026-10-27), interruption rules and the run journal (2026-11-06), and "cheapest
  informative step first" for spending (2026-11-07). The last two were written by Claude in sessions
  the author directed; the execution agent itself made 0 commits to
  `CLAUDE.md`;
- set up the environment: the agent's own cloud environment, its network access, and the OpenRouter
  key as a network secret the agent never sees, then checked the key with free requests (2026-11-03);
- deferred every paid gate on 2026-10-29 and released them on 2026-11-03;
- made every decision in the table below: mostly the agent's recommended option, once
  (`e0b-decision`) a narrower and cheaper version of it;
- did the one piece of hands-on research work: the catalogue hand check, 90 near-miss
  tools labelled one by one (2026-11-04);
- cut E1 to two cheap models under a small cap, deferred the frontier model, and set the stop rule in
  advance (2026-11-07); then, when the stop rule fired, asked for the paper to be finished and this
  document written, with no submission decided (2026-11-09).

## The gates

Each row is one decision the agent could not take alone. "Requested" is the commit that added the
request to `STATUS.md`; "approved" is the author's entry under `approved`.

| Gate | Requested by the agent | Approved | Committed by | Days waiting | Limit |
|---|---|---|---|---|---|
| `data-source` | 2026-10-28 (`2246b52`) | 2026-10-28 (`65d158c`) | the author | 0 | $0 |
| `catalog-design` | 2026-10-28 (`7410aaf`) | 2026-10-29 (`4aaf5e4`) | the author, via Claude in a session | 1 | $0 |
| `e1-power` | 2026-10-31 (`4ea59ca`) | 2026-11-03 (`270a1b2`) | the author, via Claude in a session | 3 | $0 |
| `pilot-api` | 2026-10-27 (`ab73264`) | 2026-11-03 (`270a1b2`) | the author, via Claude in a session | 7 | $30 |
| `open-model` | 2026-11-04 (`7d583a8`) | 2026-11-04 (`df19ebd`) | the author, via Claude in a session | 0 | $0 |
| `label-check` | 2026-11-05 (`d75eb4f`) | 2026-11-05 (`c2e8cba`) | the author, via Claude in a session | 0 | $3 |
| `e0-decision` | 2026-11-06 (`ec825bb`) | 2026-11-06 (`05e135b`) | the author, via Claude in a session | 0 | $0 |
| `e0b` | 2026-11-07 (`c239c7a`) | 2026-11-07 (`7b578c2`) | the author, via Claude in a session | 0 | $21 |
| `e0b-decision` | 2026-11-07 (`aec5160`) | 2026-11-07 (`4a35aab`) | the author, via Claude in a session | 0 | $0 |
| `e1` | 2026-11-08 (`49436ab`) | 2026-11-08 (`425ec38`) | the author, via Claude in a session | 0 | $10 |

`pilot-api` waited longest (7 days) because the author had deferred all paid work
while the free work went on. The spending under the paid gates, from `BUDGET.md`:

| Experiment | Gate (limit) | Spent |
|---|---|---|
| Label check (second-model capability check) | `label-check`, inside `pilot-api` | $0.84 |
| E0, with its smoke test | `pilot-api` ($30.00) | $6.24 |
| E0b, E0's harder variant | `e0b` ($21.00) | $7.00 |
| E1, the minimal transfer experiment | `e1` ($10.00) | $4.39 |
| **Total** | | **$18.47** |

Paid calls, from the result files: E0 3,900, E0b 3,900, E1 18,720, the label
check 300, plus a few smoke-test calls counted only in the log.

## Timeline

- **2026-10-27.** Spun off from the garden. The author added the gates. The agent completed the
  preregistration, wrote the conditional-logit fitting code with tests, and asked for `pilot-api`.
- **2026-10-28 to 2026-11-02.** Free work only. The agent audited the data sources (the planned ones
  were unreachable or unlicensed) and asked the author to choose; built the catalogue with mined
  near-miss tools, the trial designs, the call harness with mock dry runs, description normalisation,
  a power simulation that showed E1 was underpowered (gate `e1-power`), and the preregistered
  analyses and comparison models. The author deferred paid gates (2026-10-29).
- **2026-11-03 and 2026-11-04.** The author approved `pilot-api` and `e1-power` and checked the key;
  the agent added a free pre-call check of model ids and prices. The author did the hand check.
- **2026-11-05.** The agent applied the hand check and found the preregistered label check had never
  been run, so it did not start E0; it built the check and asked for `label-check`.
- **2026-11-06.** The label check, then E0. E0's preregistered rule said the author should decide; in
  substance it measured nothing about position, because the models were at ceiling.
- **2026-11-07.** The agent built E0b at $0, asked for `e0b`, ran it the same day once approved:
  a position effect for two of the three models. The author chose the cheap path for E1.
- **2026-11-08.** E1 rebuilt, approved and run in one day, with checkpoints pushed every ten minutes so
  the slow open-model run would survive a lost container. Result: H1 and H1b refuted; the stop rule
  fired.
- **2026-11-09 and 2026-11-10.** The short paper, rendered from `results/` by code, with figures,
  checked related work and limitations.

## Where the agents went wrong or needed correcting

From the log, the commits and the deviations, in order:

1. **A model id that did not exist.** The harness named `qwen/qwen3-8b`, at a price marked
   unverified. When the author checked the key on 2026-11-03, the id was not on OpenRouter. The agent
   then added `08_check_models.py`, which checks ids, pinned providers and prices before any paid call
   and refuses on a mismatch, and the open model became Qwen3.5-9B through the `open-model` decision.
2. **Assumptions about keys and network.** The first `pilot-api` request expected the key in an
   environment variable. The author set up keys as network secrets instead (2026-10-28), and the agent
   later found that the provider's host was blocked by the network policy and added that to the
   request (2026-10-29).
3. **A preregistered step nearly skipped.** The second-model capability check was in the
   preregistration from the start but was not built until the agent noticed, while preparing E0 on
   2026-11-05, that it had to run first. It was caught before any paid call.
4. **Harness failures on the first paid runs** (2026-11-06). A cut-off response crashed the transport;
   OpenRouter's rate limit for new accounts made one trial go missing. Both were fixed, the trial was
   re-run, and the new rate-limit handling went into the preregistration as its first dated deviation
   (2026-11-06). The label check needed two restarts.
5. **A minimal experiment that was too easy.** E0 followed the plan, but the models almost never
   picked a wrong tool, so position could not show. This was a flaw in the plan rather than the code;
   the agent proposed the harder variant, and found on synthetic agents, before any E0b call, that
   E0's decision rule would misjudge it, so E0b got its own rule as a deviation.
6. **Per-call logs lost.** The raw call logs of E0 and E0b were never saved outside the containers
   they ran in. The agent found this on 2026-11-09 while writing the paper: those two analyses cannot
   be re-run without new calls, and only their SHA-256 hashes remain in the result files. This
   happened even though the author had added interruption rules on 2026-11-06, before E0b. From E1 on,
   `16_checkpoint.py` saved every paid log to the repository as the run went.
7. **Designs sized for the full plan.** The agent kept planning E1 at the size of the full design:
   its `e0b-decision` request cited E1's worst-case bound for four models, the frontier model the
   largest cost among them. The author's decision under `e0b-decision` cut E1 to two cheap
   models and a small cap, and added the "cheapest informative step first" rule to `CLAUDE.md`. E1
   cost $4.39 against its $10.00 limit and settled the question.
8. **Small record errors**, fixed in the log rather than silently: a tool count typed wrongly on
   2026-10-28 and corrected the next day, and abandoned starts of two analysis scripts, all logged.

The execution agent never wrote an approval, and no spending went over an approved limit; every paid
run enforced its limit in code.

## What the records leave out

- Time: neither the agents' hours nor the author's are recorded, so this document gives calendar
  days and commits, not effort.
- The garden stage: how the idea, proposal and reviews were made before the first commit.
- Commit authorship is the evidence for who did what. A commit by the author with a Claude co-author
  line is counted as Claude in a session. One approval, `data-source`, is described in the log as
  recorded by Claude in a session but its commit has no such line, so it counts as the author's own
  edit; the split between the two is therefore approximate.
- The raw call logs of E0 and E0b (see above).

## How this document was made

`scripts/19_howto.py` reads the records at commit `1029dba` with `src/clickmodels/howto_records.py`
and fills this template (`paper/how-this-was-done.template.md`); `--check` fails if the rendered file
is stale or the template carries a typed-in number. It needs the full git history (`git fetch
--unshallow` in a shallow clone).
