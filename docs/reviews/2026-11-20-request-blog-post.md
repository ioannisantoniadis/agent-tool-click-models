# Review: request `blog-post` (2026-11-20)

**Reader and task.** The author, who has not looked at the project for ten days, decides from the
request alone (on a phone) whether to end the study with a blog post, close it, or keep it open.

**How the test was run.** The request's fields were copied, in the order the garden emails them,
into `request.md` in an empty folder in the scratchpad, with `how-this-was-done.md` beside it as the
linked details. A separate session read them: `claude -p --restricted --tools Read`, started in that
folder, with the prompt from `WRITING.md` (reader: the author; task: decide the request). It could
see only those two files, plus the folder's path, today's date and the account's email address,
which the session context adds (it said so and did not use it).

## Round 1: score 4/5

Findings, and what was changed:

1. No way to answer given. Added "add blog-post with your choice under approved in STATUS.md".
2. Who pauses the daily routine, and when, was unclear. Now: the author pauses it after the project
   closes, since the agent can't.
3. "Closes" was defined only for (b). The closing steps are now stated once, for (a) and (b).
4. The fresh-reader test might cost API money. Now: the cost line says drafting and testing use the
   subscription, no API calls.
5. The named risk (readers over-generalising) had no plan. Option (a) now says the draft opens with the
   study's size and its null result.
6. The details path did not match the test folder. Not changed: the path is right in the repository;
   the second round put the file at that path.
7. "Fresh reader" and "outcome line" were undefined. Both are now spelled out.
8. The two finishing dates seemed to clash. The request now says the account was finished on 11
   November from records up to 10 November.
9. A typo ("subscription,,") in the account. Fixed in `paper/how-this-was-done.template.md` and the
   rendered file; `scripts/19_howto.py --check` passes on a full clone.

## Round 2: score 4/5

1. The order of events after choosing (a) was unclear. Option (a) is now written as steps: draft,
   test, file for the author, the author publishes and says so in the log, the next run closes.
2. "The draft says so" read as if a draft existed. Now "would say".
3. The file to answer in was not named. Now STATUS.md.
4. Who the fresh reader is. Now: a fresh Claude session.
5. Where the post is published. Not changed: that is the author's choice, and the draft's format can
   follow it.
6. and 7. Two minor points in the account (smoke-test calls counted apart from the 26,820 paid calls;
   "the last two" CLAUDE.md commits). Not changed: they do not affect this decision, and the account
   is a released document whose numbers come from code; they will be fixed in the template if (a) is
   chosen and the post draws on those passages.

The request passed at 4 in both rounds; after round 2 no answer rested on a missing instruction
except where to publish, which is the author's to choose. Released by filing it under `needs`.
