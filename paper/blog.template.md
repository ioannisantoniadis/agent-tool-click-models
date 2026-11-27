<!--
Template of the draft blog post. `scripts/20_blog.py` renders it to `paper/blog.md`, filling every
double-brace placeholder from `paper/numbers.json` (the short paper's values, read from `results/`)
and `paper/how_numbers.json` (the account's values, read from the records up to 10 November 2026);
`pct.<key>` is a two-decimal share as a percentage. Never type a number here: tests/test_blog.py
lints this file. Edit this file, not blog.md. Written in the author's voice for the author to edit;
every statement about the author comes from the records in paper/how-this-was-done.md.
-->
# AI agents ran a small research study for {{spend.total}}. The answer was no.

Over {{span.days}} days in late 2026, AI agents (Claude, mostly as a scheduled daily routine) ran a
small preregistered study for me. They wrote
the code, made {{calls.total}} paid model calls (plus a few smoke-test calls not counted here) for {{spend.total}} in API fees, analysed the results
and drafted the paper. The question was whether the position of a tool in a list sways which tool an
AI agent picks, in a way you could measure once and correct for. The answer was no: position
sometimes tipped the choice, but no position effect carried over from one kind of tool to another.
This is one small, cheap study with a null result, run by one person's agents. Read it as one worked
example of agents doing research under supervision, not as evidence about how well that works in
general.

## The question

When an AI agent has many tools available, a component often hands it a ranked shortlist: a tool
search, a registry, a retriever's top results. The agent then picks one, much as a person picks a
result on a search page.

In web search, people click the top result more often partly because it is on top. *Click models*
estimate how much of a click is due to position alone, so that search engines can correct for it.
If agents had a stable position effect of their own, the same toolkit would carry
over: measure a model's *position curve* once (how much each slot in the list raises or lowers the
chance a tool is picked, all else equal), then correct for it.

The study tested the first step of that idea, with two hypotheses. First, a position curve fitted on
one family of tools (say, weather services) predicts an agent's choices on another (say, news
services). Second, position matters more when the other tools in the list look more like the right
ones. Each experiment's hypotheses, decision rules and stopping rule were committed before its first
call.

## What it found

The tools came from BiasBusters, a public benchmark built on the ToolBench collection of real APIs,
which groups tools into families of five that can all do the same job. The capable tools in each
list came from one family. Each trial gave a model one
user request and a list of five or twenty tools, and recorded which tool it called. The other tools
were *near-misses* drawn from the wider collection: tools that look relevant but cannot do the job. The tool being measured was placed in each slot in turn; where a list held a
second capable tool, it went in a random other slot.

**With one capable tool, models never chose wrong, so position had nothing to decide.** Three models
(Haiku 5.5, Sonnet 5.5 and the open Qwen3.5-9B) made {{e0.out.wrong}} wrong-tool choices in
{{e0.out.trials}} trials; the only misses were {{e0.out.haiku-5.5.no_call}} replies by Haiku 5.5 in
plain text, with no tool call.

**With two equally capable tools, position sometimes decided which one was used.** In a pilot on one
family (IP geolocation), two of the three models showed a position effect by the preregistered
test: Sonnet 5.5 with lists of both lengths, Qwen3.5-9B only with twenty tools. With twenty tools,
Sonnet 5.5 took the earlier-listed of the two capable tools in {{pct.e0b.sonnet-5.5.K20.share}} of
its choices between them, and Qwen3.5-9B in {{pct.e0b.qwen3.5-9b.K20.share}}; no preference would
give half. This
pilot was not repeated on another family.

**The preregistered main test found no portable curve.** It used two other families (news headlines
and weather forecasts) and, to keep costs down, only the two cheaper models, Haiku 5.5 and
Qwen3.5-9B, with {{calls.e1}} calls between them. It crossed the two models, the two list lengths and
two kinds of list: *hard* lists, all near-misses as before, and *easier* lists, where about half
the near-misses were swapped for unrelated tools. Two checks were made in each of these {{e1.n_cells}}
combinations. First, was there any position effect at all? With both families pooled, no model's
curve passed the preregistered likelihood-ratio test, at a threshold corrected for the
{{e1.n_cells}} comparisons. Second, does a curve carry over? A curve fitted on one family was used to
predict how often the measured tool was chosen in each of the first five slots on the other, scored
by the average error. It beat simply assuming no position effect in only
{{e1.mae_below_flat_cells}} of the {{e1.n_cells}}, by at most {{e1.max_mae_gain}}, and never where a curve had passed the first test. And with five tools, the comparison the preregistration named, position did not
matter more in hard lists than in easier ones. Neither hypothesis reached the bar the preregistration set, which it calls
"refuted", and the stop rule (stop if no curve beats ignoring position) ended the study.

"Refuted" here means not supported, not proof that position has no effect. A slight preference for the earlier tool remained:
Haiku 5.5, for example, took it in {{pct.e1.haiku-5.5.K20.50.share}} of its choices between the two capable tools
in one condition, and
the test was not designed to rule out effects that small. And in an exploratory comparison, not one
of the preregistered tests, the two families' curves differed at some slot in
{{e1.n_famdiff_excl0}} of the {{e1.n_cells}} combinations. Effects running in opposite directions in
the two families may have partly cancelled in the pooled check. Wrong-tool choices stayed
rare: {{e1.out.haiku-5.5.wrong}} of the {{e1.out.haiku-5.5.chosen}} trials that ended in a tool call
for Haiku 5.5, and {{e1.out.qwen3.5-9b.wrong}} of {{e1.out.qwen3.5-9b.chosen}} for Qwen3.5-9B.

The practical reading is modest. In these lists, position changed *which* adequate tool got used,
not *whether* the job got done. My interpretation, not something the study tested, is that this is
more a fairness question for the companies whose tools compete in a list than a reliability question
for users.

How far does this go? Not far beyond its own conditions. The main test had two models. Sonnet 5.5,
the only model with a pilot effect at both list lengths, was left out to save money, so the test
says nothing about whether its effect carries over. Lists had at most twenty tools,
each request was a single turn, and all tools came from one benchmark, with their descriptions
trimmed to a common form. The short paper gives the full design, every test and its limitations.

## How the agents ran it

**The setup.** The main worker was a scheduled routine: Claude Code, running once a day in
Anthropic's cloud, on my Claude subscription. Each day it read a rules file in the repository, did
the next step of the plan that needed no approval, asked for anything that did, and pushed its work.

The rules file set a few hard lines. Preregister before any experiment. Every result comes from code,
never typed in. Log every run. Anything that costs money, and any decision about the study, becomes
a written request that only I can approve. All models were called through OpenRouter, a service that
reaches many providers with one key. The key sat behind the cloud environment's network proxy, so the
agent could use it but never see it, and it had a credit limit of {{limit.pilot}}.

**Who did what.** Two kinds of Claude session did the work: the scheduled routine, and interactive
sessions I ran, mostly to record my decisions. Between them they wrote all the code
({{code.py_files}} Python files, {{code.tests}} tests), from the data pipeline and the call harness
with its spending cap to the statistical fits and the paper's figures. The question and hypotheses
came from a research proposal written before the study began; the agents turned it into an exact
preregistration, ran every experiment after dry runs on mock models, proposed each change of design,
and drafted the paper. The scheduled routine made {{commits.agent}} of the {{commits.total}} commits
({{commits.agent_other}} of those carrying work, the rest automatic checkpoints and run-journal
updates);
the other {{commits.author}} carry my name, and Claude made {{commits.author_session}} of those in my
sessions.

I set the rules, set up the environment and the key, and made every decision. My one piece of
hands-on research was a hand check of the pool of {{handcheck.rows}} near-miss tools, one by one, to
make sure none of them could in fact do the job; the few that might were replaced.

**The decisions.** There were {{gates.count}} requests in all: {{gates.paid}} to spend money and
{{gates.free}} free decisions, such as which data source to use or whether to continue after a
result. I decided {{gates.same_day}} of them on the day they were asked. Each approval
was written either by me or by Claude in a session I was running; the scheduled agent never wrote
one. Every paid run enforced its limit in code.

| Step | Calls | Spent |
|---|---|---|
| A second model (GPT-5 mini) checks that each request's capable tools can do it | {{calls.label}} | {{spend.label}} |
| First experiment: one capable tool per list, three models | {{calls.e0}} | {{spend.e0}} |
| Pilot: two capable tools per list, one family, three models | {{calls.e0b}} | {{spend.e0b}} |
| Main test: two capable tools per list, two families, two models | {{calls.e1}} | {{spend.e1}} |
| **Total** | **{{calls.total}}** | **{{spend.total}}** |

Most of the cost of the first experiment and the pilot was Sonnet 5.5, the priciest model. The code's
own count was {{spend.total}}; the provider's meter for the key showed a little less,
{{spend.key}}, and the records do not say why.

**The records.** Every run, failed starts included, went into a log of {{log.rows}} entries. Each of
the {{prereg.deviations}} changes to the preregistration was added as a dated entry before any look at
the outcomes it could affect. The largest was the main test's redesign, prompted by the data of the
first experiment and the pilot but written down before the main test's first call; the stop rule
above was written with it. No result is typed into the paper: a script
fills each one in from the result files, and a test fails if a number is typed into its source by
hand. This post was made the same way.

## What went wrong

The records show five problems worth knowing about.

1. **A model that did not exist.** The harness named Qwen3-8B as the open model, but OpenRouter did
   not offer it, which came out when I checked the key, before any paid call. The agent then added a
   check that compares every model name, provider and price with the provider's live list before any
   paid call, and refuses on a mismatch.
2. **A preregistered step nearly skipped.** The check that each request's capable tools really could
   answer it was in the preregistration from the start, but was never built. The agent noticed while
   preparing the first paid run, and built and ran it first.
3. **A first experiment that was too easy.** It followed the plan, but the models almost never chose a
   wrong tool, so position had nothing to decide. That was a flaw in the plan, not the code. The agent
   proposed the pilot with two capable tools, and found on simulated agents, before any call of the
   pilot, that the old decision rule gave wrong verdicts for it, so the pilot got a rule of its own.
4. **Raw logs lost.** The per-call logs of the first experiment and the pilot stayed on the cloud
   container's disk and vanished with it. Those two analyses, the pilot's result included, cannot be
   re-run without new calls; their summary results and checksums of the logs remain. In the main test,
   the agent saved every log to the repository as it went.
5. **Plans sized for the full study.** The agent kept planning the main test with every model in the
   plan, Sonnet 5.5 the biggest cost. I cut it to the two cheapest models under a small cap and set
   the stop rule before it ran. It cost {{spend.e1}} of its {{limit.e1}} limit.

The first three had cheap fixes: check the plan against something outside it (the provider's live
model list, the preregistration read step by step), and try a few dozen calls to see whether the
task is hard enough before running it in full.

## What the numbers leave out

{{spend.total}} is the API bill, not the cost. The agents ran on my Claude subscription, and the
records do not measure that usage. Nobody logged hours, mine or the agents', so I can give calendar
days and commits but not effort. The paper's prose has also had less human review than a paper
usually gets, though every number in it comes from the results by code.

## What I take from it

In my reading, the rules did what they were for: every dollar went through a written request, and
when the stop rule fired, the study stopped. They did not prevent the five problems above, but each
is on the record and led to a new check or rule. The decisions that mattered most were short written choices: cutting
the main test to cheap models, and fixing the stop rule before its data came in. And a negative result
reached the page as a negative result.
