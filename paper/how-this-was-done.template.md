<!-- records-until: 1029dba -->
<!--
Template for paper/how-this-was-done.md. Edit this file, never the rendered one, and re-render with
`uv run python scripts/19_howto.py`. Every number is a {{placeholder}} filled by
`src/clickmodels/howto_records.py` from the repository's records as they stood at the commit named in
the records-until line above (git history, STATUS.md, BUDGET.md, PREREGISTRATION.md,
experiments/LOG.md, results/, data/). The lint refuses any other digit, except dates, commit hashes,
code spans and the design names allowed for the paper. Move the cut-off forward on purpose, then
re-read the prose: it describes the records up to that commit.
-->
# How this study was run: AI agents with light human supervision

*Material for a possible blog post, as the author asked on 2026-11-09. Built from the repository's
own records up to commit `{{cutoff}}` ({{cutoff.day}}). Nothing here is estimated from memory: every
number is read from those records by `scripts/19_howto.py`, and the dates and quotations come from
the git history and the dated log in `STATUS.md`.*

The study asked whether LLM agents choosing a tool from a ranked list behave like the users of click
models in web search, with a position effect that a model fitted on one tool family can predict for
another. It ran from {{span.first}} to {{span.last}}, and the short paper (`paper/short.md`) reports
the answer: no transferable position curve was found, and wrong-tool choices were rare. This
document is about how that answer was produced.

## At a glance

| | |
|---|---|
| Calendar time | {{span.first}} to {{span.last}}: {{span.days}} days; the agent committed on {{commits.agent_days}} of them |
| Commits | {{commits.total}} in all. The execution agent: {{commits.agent}} (of them {{commits.agent_checkpoint}} automatic E1 checkpoints and {{commits.agent_journal}} run-journal updates, so {{commits.agent_other}} carrying work). The author: {{commits.author}} ({{commits.author_session}} made by Claude in an interactive session at the author's instruction, {{commits.author_direct}} the author's own edits) |
| Decisions and approvals | {{gates.count}} gates, every one approved in a commit by the author ({{gates.approved_by_agent}} by the agent); {{gates.paid}} allowed spending, {{gates.free}} were $0 decisions; {{gates.same_day}} were decided the day they were asked |
| Money | {{spend.total}} of API calls logged by the code ({{spend.key}} by the OpenRouter key's own count), for {{calls.total}} paid model calls |
| Code | {{code.py_files}} Python files, {{code.py_lines}} lines, {{code.tests}} test functions, {{code.scripts}} numbered scripts |
| Records | {{log.rows}} rows in `experiments/LOG.md` (every run, dry runs and failed starts included); {{prereg.deviations}} dated deviations in `PREREGISTRATION.md` |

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
  anything that costs money), and changed it in {{commits.claude_md_by_author}} later commits: the
  gates themselves and that only the author may approve (both 2026-10-27), interruption rules and the run journal (2026-11-06), and "cheapest
  informative step first" for spending (2026-11-07). The last two were written by Claude in sessions
  the author directed; the execution agent itself made {{commits.claude_md_by_agent}} commits to
  `CLAUDE.md`;
- set up the environment: the agent's own cloud environment, its network access, and the OpenRouter
  key as a network secret the agent never sees, then checked the key with free requests (2026-11-03);
- deferred every paid gate on 2026-10-29 and released them on 2026-11-03;
- made every decision in the table below: mostly the agent's recommended option, once
  (`e0b-decision`) a narrower and cheaper version of it;
- did the one piece of hands-on research work: the catalogue hand check, {{handcheck.rows}} near-miss
  tools labelled one by one (2026-11-04);
- cut E1 to two cheap models under a small cap, deferred the frontier model, and set the stop rule in
  advance (2026-11-07); then, when the stop rule fired, asked for the paper to be finished and this
  document written, with no submission decided (2026-11-09).

## The gates

Each row is one decision the agent could not take alone. "Requested" is the commit that added the
request to `STATUS.md`; "approved" is the author's entry under `approved`.

{{table.gates}}

`pilot-api` waited longest ({{gates.max_wait}} days) because the author had deferred all paid work
while the free work went on. The spending under the paid gates, from `BUDGET.md`:

| Experiment | Gate (limit) | Spent |
|---|---|---|
| Label check (second-model capability check) | `label-check`, inside `pilot-api` | {{spend.label}} |
| E0, with its smoke test | `pilot-api` ({{limit.pilot}}) | {{spend.e0}} |
| E0b, E0's harder variant | `e0b` ({{limit.e0b}}) | {{spend.e0b}} |
| E1, the minimal transfer experiment | `e1` ({{limit.e1}}) | {{spend.e1}} |
| **Total** | | **{{spend.total}}** |

Paid calls, from the result files: E0 {{calls.e0}}, E0b {{calls.e0b}}, E1 {{calls.e1}}, the label
check {{calls.label}}, plus a few smoke-test calls counted only in the log.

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
   ({{prereg.first_deviation}}). The label check needed two restarts.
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
   cost {{spend.e1}} against its {{limit.e1}} limit and settled the question.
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

`scripts/19_howto.py` reads the records at commit `{{cutoff}}` with `src/clickmodels/howto_records.py`
and fills this template (`paper/how-this-was-done.template.md`); `--check` fails if the rendered file
is stale or the template carries a typed-in number. It needs the full git history (`git fetch
--unshallow` in a shallow clone).
