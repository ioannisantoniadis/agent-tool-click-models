# Review: request `blog-publish` (2026-11-27)

**Reader and task.** The author, away from the project for a few days, decides from the request alone
(on a phone, as the garden emails it) whether to publish the drafted post, ask for changes, or close
without it, and knows what to do next.

**How the test was run.** The request's fields, in the order the garden emails them, were copied into
`request.md` in an empty folder in the scratchpad, with the draft at `paper/blog.md` beside it as the
linked details. A separate session read them (`claude -p --restricted --tools Read`) with the prompt
from `WRITING.md`. It could see only those two files, plus the date, the folder path, the account's
email address (not used) and model names from the session context.

## Round 1: 3/5

The author could not have acted from the request alone. Changes: it now says the paper exists only in
the private repository, and gives the two ways to handle the sentence that points to it. Pausing the
routine now waits for the closing run's log entry. The request says where and how to answer, with the
exact line, and that edits are optional polish. The fresh-reader tests are explained in a clause,
"lessons in the garden" is replaced by what closing does, and the date is made explicit. Three small
points in the post were fixed: the smoke-test calls, why the hard-list comparison uses five tools, and
a repeated sentence on approvals.

## Round 2: 4/5 (passes)

Fixed after it: `STATUS.md` is now named where the request refers to its *approved* section and its
*Execution agent* link. The reader found neither, because the test showed the request without the
rest of the file. The sentence to link or cut is now quoted, the date to enter is the day of the
decision, the approval's date is given, and the post's commit sentence now says "of those". Not
changed: `recommended_limit` repeats `cost`, but it is a required field.
