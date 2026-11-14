# Methods audit, 2026-11-14

*An independent check, by Claude in a session at the author's request, of `PREREGISTRATION.md`, its
deviations and `paper/short.md`, against standard practice and rule 6 (argue, reference, test and
challenge every method before it reaches the author). It decides nothing; **decision** items go to the
author.*

## Summary

The most carefully documented of the five projects. The choice model (conditional logit, PBM and cascade
as comparison models, held-out likelihood) follows the click-model literature; every change was dated
and written before the run it governs; and the agents tested their own decision rules on synthetic agents
before any call, then tightened them when the tests showed a flat agent passing too often. That is the
argue-test-challenge loop working as intended. The paper reports the null honestly and lists its
limitations. What remains is mostly calibration of claims to the evidence.

## Findings, most serious first

1. **Some conclusions are stronger than the evidence.** The data are two models and two families in E1,
   with limited power for mild effects (`data/e1_h1_check.json`: a mild shared curve supports H1 in 67% of
   draws) and a pooled test that the paper itself says may hide opposite effects. Statements to soften:
   - the abstract's "argues against per-model click-model corrections" → "gives no support for" them;
   - §4's "suggests more data alone would not rescue transfer" → label as a conjecture;
   - §5's "a fairness concern for tool providers more than a reliability concern for users" → label as
     interpretation, not a finding.
   No new analysis is needed. **Decision** only in that the author approves the wording.
2. **H1 was restated after E0 and E0b data, before E1.** This is documented and defensible (E0 showed one
   capable tool is at ceiling), and the paper says so. Reviewers will still read it as a redesign after
   seeing data; the paper should say in one sentence that E0b's data motivated the design but that E1's
   rule, level and stop rule were fixed and checked on synthetic agents before E1's first call, with the
   commit.
3. **The E0b effect comes from the pilot family only.** It is labelled exploratory, but the abstract
   reports its p-values beside the confirmatory null; mark it in the abstract as a pilot finding on one
   family.
4. **Labels by one person.** The near-miss check was done by the first author alone (stated). For a
   blog post this is fine; for a paper, a second rater on a sample (with Cohen's kappa) would be the
   standard fix. **Decision**, only if the author later submits.
5. **Lost per-call logs for E0 and E0b.** Stated, with their hashes. Nothing more to do; the
   write-up already lists it among the things that went wrong.

## For the blog post

Both documents are sound to publish once finding 1 is applied. The "how this was done" write-up is built
from the repository's records and already lists the errors (including the lost logs and the agent
sizing E1 for the full plan).
