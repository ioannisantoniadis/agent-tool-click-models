---
title: "One line on what happened, e.g. the daily run stopped at the usage limit mid-download"
date: 2026-01-31          # the day you write it; the file name starts with the same date
trigger: cut-off-run      # milestone · failed-run · cut-off-run · incident
milestone:                # for a milestone: its name in README.md
run:                      # for a failed or cut-off run: its run.started in STATUS.md
cost:                     # what it cost: money, people's hours, a lost run or days of delay
lessons:                  # what another project could use, one sentence each; [] if nothing
  - Export a pod's requirements from uv.lock when it starts, since a committed copy goes stale.
---

# Post-mortem: <the title>

<!-- Copy this file to docs/post-mortems/<date>-<slug>.md, for example
2026-11-18-run-cut-off-at-usage-limit.md. Fill in the front matter and the sections below, then delete
this comment. Keep it under a page. Describe causes, not culprits (CLAUDE.md, Post-mortems). -->

## What happened

The facts in order, with times and links to the commits, runs or logs.

## What it cost

Money, people's hours, a lost run, days of delay. Write "nothing" if it cost nothing.

## Why

The causes, as far as you can tell. Say which are certain and which are guesses.

## What went well

What limited the damage, or what to keep doing.

## What changed here

The fixes in this project, with their commits. Write "nothing yet" and why, if nothing changed.

## For other projects

What another project could use, or "nothing". The same sentences go under `lessons` above.
