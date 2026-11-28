---
title: "The write-up finished at $0, but waiting for decisions took longer than writing, and one miscount reached the paper"
date: 2026-11-28
trigger: milestone
milestone: "Project close: the short paper written (M5's write-up, for the negative result M2 allows); M3, M4 and M6 not run, by the stop rule"
run:
cost: "$0 of API calls after the stop on 2026-11-08; about eight daily runs that only checked for input; the author's hours not recorded"
lessons:
  - Name each count in the number file after the exact claim the text makes, and test it against that claim, because a count named for one rule was printed as if it measured another.
  - A fresh-reader test of prose cannot catch a wrong number; check each headline number against the result file it comes from before release.
  - When a project waits only on the author, offer a dated default (close on date X unless told otherwise) so daily runs do not idle for weeks.
---

# Post-mortem: writing up and closing the project

## What happened

- **2026-11-08.** E1 refuted both hypotheses, and the preregistered stop rule ended the study.
- **2026-11-09 to 11-11.** The short paper (`paper/short.md`) and the account of how agents ran
  the study (`paper/how-this-was-done.md`) were written. Every number in them is filled in by a
  script from the result files.
- **2026-11-14.** The author's methods audit led to three wording changes, approved and merged.
- **2026-11-12 to 11-26.** About eight daily runs found nothing new and only checked inputs, while
  the decision on a blog post waited. It was filed as a formal request only on 11-20, when the kit
  asked for it.
- **2026-11-27.** The blog post was drafted and tested; the author chose not to publish it. The
  same day, a fresh reader of the project's web page noticed that the paper said a transferred curve
  beat the flat one in 0 of 8 cells. The true figure is 1 of 8. The author had it fixed (`96d3dc6`).
- **2026-11-28.** This run fixed the same claim in `STATUS.md`, `results/README.md` and the
  experiment log, and closed the project.

## What it cost

No money. Two weeks of light daily runs on the author's subscription. The miscount stood in the
paper from 2026-11-09 (`1ce69fd`) and in the findings line the garden shows from 2026-11-11
(`d19a08e`) until 11-27 and 11-28. No decision rested on it.

## Why

- *Certain:* the number file had one count, `beats_flat_cells`, meaning "positional **and** below
  the flat error", the stop rule's condition. The text printed it as "below the flat error". No test
  compared the sentence with the per-cell values. The 2026-11-08 log entry made the same slip by hand.
- *Certain:* the fresh-reader tests of the paper and the post saw only the prose, not the data, so
  they could not catch it.
- *Likely:* the idle runs came from an open decision with no default and no deadline.

## What went well

Numbers came only from code, so the fix was one new key and a re-render. The conclusion did not
change: the one cell had no positional curve. The stop rule held; nothing beyond the minimal
experiment was spent.

## What changed here

`96d3dc6` added the counts `e1.mae_below_flat_cells` and `e1.max_mae_gain` and corrected the paper
and the post. This run corrected the remaining records. No further change, since the project is
closed.

## For other projects

The three sentences under `lessons` above.
