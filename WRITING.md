# Writing standard

Everything this project produces is read by someone: a rater, the author deciding whether to spend
money, a reviewer, a reader of the paper, or the next agent run. Work that is right but unclear fails
its reader. This page says how to write for them, and how to check before they see it.

## Before you write: name the reader and the task

Start with one line: *who reads this, and what must they be able to do after reading it?* For
example: "A rater who knows nothing about the project fills in three columns for 66 sentences without
asking a question." Everything in the file serves that task; anything that doesn't is cut. The line
goes at the top of the file's review record (see *The review* below), not in the file.

Readers this project has, and what they need:

| Reader | What they need |
|---|---|
| A rater or interviewee | What to do, step by step; every column and its allowed values; an example for every value; how to return the work. Nothing about the project, its versions or its history: the version sent to each person is recorded in the project's logs, not in the text they read. |
| The author, deciding | The decision in one sentence, what each option costs and leads to, your recommendation and why. Enough to decide from the page alone. |
| A reader of the paper or a post | The question, what was done, what was found, how sure we are. Terms defined before use. |
| The next agent run | Current state, what's next, and anything that would surprise it. Not a diary. |

## How to write it

- **Put the task or the answer first.** The first paragraph tells the reader what this is and what to
  do. Background comes after, and only if it helps.
- **Plain words.** Prefer the everyday word. Define a technical term once, the first time it's needed,
  or replace it.
- **Short sentences.** Aim for 15–20 words on average. Split any sentence over about 30 words.
- **No internal shorthand in anything a person reads.** Leave out request ids, version notes, commit
  hashes, file paths and variable names, unless the reader needs them to act: a decision request
  names its id, because the author approves by id.
- **Structure that follows the task.** Numbered steps for a procedure; a table for columns, options
  or costs; prose for reasoning. One idea per paragraph.
- **Examples wherever judgement is needed**, including the borderline cases. For instructions to
  people, every allowed value gets at least one example.
- **Complete, or not sent.** A file a person reads must be finished. A half-done section is worse
  than none.
- **Send it formatted.** A person gets a PDF or another formatted document, never raw Markdown: opened
  as plain text, its tables and emphasis are hard to read.

## Asking the author to decide

Requests live under `needs` in `STATUS.md`, whose *How this file works* section gives the fields.
Write the fields in plain words, so that together they answer four questions:

1. **The decision**, in one sentence ("Should the minimal experiment run as preregistered?").
2. **Why it's needed now**, in one or two sentences.
3. **The options**, each with its cost (money, people's hours, delay) and what it leads to.
4. **Your recommendation**, with the reason and the strongest argument against it.

Keep the full technical argument in a linked file; the request itself fits on a phone screen.

## Before a person sees it: the review

A file a person will read, such as instructions, a decision request, a paper section or a post, is
*released* when the author is asked to read it, decide on it or send it to someone. Commit drafts as
you go, but release a file only after this review:

1. **Read the exact file end to end** as it will be sent, in its final format. Check it is complete. A
   conversion can drop text without an error: pandoc once read dollar amounts as maths and deleted
   them. Count what a conversion is known to lose (dollar signs, tables, code) in the source and in
   the output.
2. **Run a fresh-reader test.** Copy the file (and, for instructions, the sheets) into an empty folder
   outside the repo. A reader there must see nothing but those files:
   - Preferred: a separate session started in that folder, for example
     `claude -p --restricted --tools Read "<prompt>"`, which loads no project instructions.
   - If that isn't available, a subagent. It will see this repo's `CLAUDE.md`, which holds rules but
     no hypotheses or intended answers. Tell it to read only the copied files.

   Give it this prompt, with the reader and task filled in:

   > You are [the reader, e.g. "a volunteer rater who has never heard of this project"]. The files in
   > this folder are everything you have. Read only these files; open nothing else. Do the task they
   > describe: [the task, e.g. "rate the first 30 rows"]. Don't write to any file; give your answers
   > in your reply and mark every answer you had to guess. Where the files ask for your own judgement
   > (choosing between neighbouring points on a rating scale, say), that choice is the task: mark only
   > guesses caused by a missing, unclear or contradictory instruction, and say which.
   >
   > Then report: (a) a score from 1 to 5 for how well the files let you do the task, with a reason;
   > (b) every point where you had to guess or could read them two ways, most serious first, with
   > where it is, why it confused you and a fix; (c) anything you didn't need; (d) any information
   > you could see besides these files. Don't soften your findings.

3. **Fix every problem it finds**, or say in the review record why a finding is wrong. Some
   requests must be declined: an example that would settle a case the study measures, for instance.
   Repeat the test after substantial changes. A file passes at 4 or 5, when no answer or action
   rested on a missing, unclear or contradictory instruction.
4. **Record the review** in `docs/reviews/<date>-<file name>.md` (for a request,
   `docs/reviews/<date>-request-<id>.md`): the reader line, how the test was run and what the reader could
   see, the score, what was found and what was changed. Then release the file.

A fresh-reader test by a model is not a test with a person. Instructions for people still get a
pilot with a person (`CLAUDE.md`, *People's time*).

## Status and logs

`STATUS.md` is read by the author on their phone and by the next run. Keep its *Now* section to five
plain sentences or fewer, and each entry in its *Log* to three sentences: what you did, what you
found, what's next. Details belong in the commits and, in a research project, `experiments/LOG.md`.
