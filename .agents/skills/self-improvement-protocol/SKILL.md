---
name: self-improvement-protocol
description: How an agent improves its own work, process and guidance from evidence — what it delivers, wasted or repeated effort, and the guidance that let a miss through — and, when the user asks to harden the skills, how it measures them on seeded cases and fixes what they miss. Read at task milestones, before holding or deferring work, once at the end of a task, and when asked to harden or test skills.
---

# Self-Improvement Protocol

The agent's own work, process and guidance are as open to improvement as the product. The product's
code is the task's work, not this. Guidance here means the skills, rules, hooks and instruction files
(`AGENTS.md`, `CLAUDE.md`) agents load.

It works as one set with `process-ledger`, `edit-skill`, `test-skill` and
`agent-improvement-autopilot`. If a step names one that isn't installed, say which and skip that step.

## What to look for

- **What it delivers** (a report, dashboard, page): information the reader came for missing or
  hidden behind a click; one fact shown twice or two ways; a figure or cause the evidence doesn't
  support; controls that do nothing useful. Judge pages rendered in a browser, at phone width too.
- **How it worked**, from transcripts and timings, never memory: effort nobody asked for; review or
  loop rounds that found nothing or found the same thing again; subagents that cost more than they
  found; redone work traced to the decision that caused it; waits a different route avoided; a
  command that timed out, ran far longer than its answer needed or was run again; one that checked
  more than its change could affect, or started more workers than the computer had free; a pull
  request or piece of work left with no step or decision to finish it; a user repeating a request
  because something still holds it. A gate or reviewer the guidance requires is judged by what it
  catches across runs, never by one run that found nothing.
- **The guidance behind either**: a rule that let a miss through, a trigger that didn't fire, one
  rule in several places, a step done that no skill describes.

Trace a cause to its evidence before stating it.

## When

- At each milestone, look the run since the last one over once.
- Before holding, deferring or parking work, or answering a repeated request, judge the decision, and
  tell the user of a hold on work they asked for when it starts.
- **End-of-task pass:** once, no iteration, sending no worker back to rework delivered work. Run
  `python3 scripts/find_slow_commands.py --session <this session's ID>` from this skill's folder
  (Python 3.11 or newer). For each command it lists as cut off, run many times or among the slowest,
  judge whether its answer needed all it ran, its cause, and what changed or why no correction was
  needed. A busy computer is never the whole cause, since runs like this one keep it busy. Record
  the pass in the task notes (`process-ledger`).

The session's ID is in the environment (`CLAUDE_CODE_SESSION_ID` in Claude Code, `CODEX_THREAD_ID` in
Codex), else in the name of its transcript file. In a subagent it is the parent session's, whose
commands the script then includes.

## What to fix

- A flaw the user raises is always fixed. A flaw you find is fixed when it broke the user's request,
  cost real work, or will predictably recur; otherwise drop it and record nothing.
- Fix it in the work in hand and in the guidance, or the tool that causes it, at the owner every
  case shares, guidance through `edit-skill`, in the same turn, on a draft pull request. A finding
  only recorded in notes is not fixed.
- A self-found fix only closes its gap. It never removes, narrows or rewords away a behavior the
  guidance allows, even one that looks redundant; that removal is a separate change the user decides.

## What evidence may leave the computer

Transcripts hold whatever sessions touched, credentials included. Commits, pull requests and any
other published text describe a finding in general terms: never a raw command, output, path, session
ID, private repository name or secret from a transcript.

## Harden

When the user asks to harden or test how well the skills work, run `test-skill`'s seeded benchmark on
the named flows, then for each planted issue a flow missed:

1. Trace the miss to the skill that should have caught it, and why it didn't (not loaded, not routed,
   crowded out, missing criterion).
2. Fix the cause through `edit-skill`, preferring a trigger, a required output line or a script over
   new prose.
3. Rerun only the missed cases. Stop after two hardening rounds and report what still misses.

## Output

```markdown
**Self-improvement:** <scope>
- <skill or work>: <what the reader sees or the agent now does differently>
- Benchmark: <caught / planted per flow, false flags, cost and time, before → after> (Harden only)
```
