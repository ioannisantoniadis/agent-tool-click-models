---
title: "The minimal experiment ran in three cheap steps and stopped the study by its own rule"
date: 2026-11-20
trigger: milestone
milestone: "M2: minimal experiment (with M0's pilot, which it absorbed)"
run:
cost: "$18.47 of API calls against $30 approved and about $150 planned; E0's and E0b's raw call logs lost; the author's hours not recorded"
lessons:
  - Before running a minimal experiment in full, check on a few dozen calls that the task is hard enough for the effect to show, since a task at ceiling measures nothing.
  - Check every model id, provider and price against the provider's live list in code before the first paid call, because a plausible id may not exist.
  - Test each preregistered decision rule on synthetic data from the exact design it will judge, since a rule written for one design can misjudge its variant.
  - Map every preregistered step to the script that runs it before the first paid call, so a required step cannot be skipped unnoticed.
  - Let the stop rule name the cheapest models that can answer the question, and add a frontier model only after a cheap run shows a signal.
---

# Post-mortem: the minimal experiment and the stop

Written on 2026-11-20, twelve days after the milestone, because the kit's post-mortem rule arrived
later. The facts come from `docs/history.md`, `BUDGET.md`, `experiments/LOG.md` and
`paper/how-this-was-done.md`.

## What happened

- **2026-10-27.** Preregistered. The plan put the pilot (M0) at 2 November for about $20, and the
  minimal experiment (M2) at 23 November for about $130.
- **2026-10-28 to 11-05.** Harness, analyses and checks built and dry-run at $0. The first paid run
  waited on the author's hand check of 90 near-miss tools (done 11-04) and on the key. The planned
  open model's id did not exist on the provider (found 11-03). A preregistered capability check had
  never been built (found 11-05, before any paid call).
- **2026-11-06, E0** ($7.08 with the label check). All three models sat at ceiling: 0 wrong-tool
  choices in 3,900 trials, so position could not show. Two harness failures were fixed on the way.
- **2026-11-07, E0b** ($7.00). The harder variant, two capable tools per list, found a position
  effect for two of three models. Testing its decision rule on synthetic agents first showed that
  E0's rule would have misjudged it, so E0b got its own rule as a dated deviation.
- **2026-11-08, E1** ($4.39 of $10). The author cut E1 to two cheap models. No position curve learned
  on one tool family predicted another better than ignoring position. H1 and H1b were refuted, and the
  author's stop rule ended the study. *(Corrected 2026-11-28: in one of the 8 cells, a curve that
  was not itself positional predicted slightly better than ignoring position, by 0.001 in mean
  absolute error; no cell met the stop rule's condition, so the conclusion stands.)*
- **2026-11-09 to 11-11.** Short paper and the account of how agents ran the study, at $0.

## What it cost

$18.47 of API calls, logged by the code, against $30 approved. No limit was exceeded. E0's and
E0b's per-call logs were never saved outside their containers. Their analyses cannot be re-run
without new calls; only the logs' hashes remain. People's hours were not logged.

## Why

- *Certain:* the plan assumed accuracy between 0.3 and 0.9 with one capable tool per list. Current
  models are near perfect at that, which only a run could show. A short difficulty check first
  (a few dozen calls a model, under $1 at E0's cost a call) would have shown it before the $6.22 run.
- *Certain:* raw logs stayed on the container's disk because no step saved them. The interruption
  rules (11-06) covered resuming, not keeping outputs; the agent built the checkpoint script only for
  E1.
- *Likely:* the nonexistent model id and the nearly skipped check share one cause. Both were taken
  from the plan without checking them against something outside it: the provider's live list, and
  the preregistration step by step.

## What went well

Spending limits were enforced in code, and every approval came from the author. Decision rules were
tested on synthetic agents before the data, which caught E0b's rule problem. The cheap-first cut
answered the question for $4.39 instead of a planned $130. The stop rule, fixed in advance, ended the
study on 8 November, fifteen days before M2's date, with nulls reported as nulls.

## What changed here

`scripts/08_check_models.py` checks ids, providers and prices before any paid call (`ae24068`).
`scripts/09_label_check.py` built the skipped check (`dedee61`). `scripts/14_e0b_decision_check.py`
tests a decision rule on synthetic agents (`115a12f`). `scripts/16_checkpoint.py` pushes paid logs
every 10 minutes (`bacbe17`). The cheapest-first spending rule entered `CLAUDE.md` (`4a35aab`). The
kit has since added "raw outputs outlive the machine", which covers the lost logs.

## For other projects

The five sentences under `lessons` above.
