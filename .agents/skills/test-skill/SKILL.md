---
name: test-skill
description: Test a change to agent guidance — validate it, exercise a new process on realistic scenarios, measure a change to planning, building or review on seeded cases, then have a fresh reviewer judge it. Use for every edit to a skill, rule, hook or instruction file before it is reported done or merged.
---

# Test Skill

A guidance change is done when it is valid, it makes agents do what it says, and its review
accepts it. Keep the test proportional: most edits need only **Validate** and **Review**.

## Validate (always)

- Every skill folder has a `SKILL.md` whose frontmatter parses, with a `name` matching the folder and
  a `description`. In a repository that publishes skills, `npx skills add . --list` lists each one.
- Every skill, section, file and command the changed text names exists. After a rename or removal,
  a search for the old name finds nothing.
- Every changed script runs from its skill's folder.
- Measure growth with `git diff --stat` and the net words added to each file, and pass both to the
  review.

## Scenario test (a new skill, or an edit adding a process or step)

A rewording, tightening or move of an existing rule skips this; **Review** judges it.

1. Pick the runs. A new skill dry-runs on several real repositories or projects; an added step gets
   the fewest realistic tasks covering it, one per failure class. A miss seen on real work becomes a
   run.
2. Run each in parallel with a fresh subagent or headless session applying its assigned guidance.
   Never run or grade your own edit's test. Use the original as a blind control only to claim an
   improvement no observed miss shows.
   - Readers read real targets and write only in a disposable clone with a fake remote. Every git or
     host write, install, message, deletion, deploy or access change is described, never performed.
     No browser profile or credentials.
   - A step that would take hours runs on a sample the report names.
   - Each reports what it chose with evidence, its judgment calls, and the text that misled it.
3. A subagent that did not write the edit fixes the criteria first and grades what each reader did.
   Then delete every clone, worktree, branch and scratch file the runs made. Fix patterns across
   runs, not one run's quirk, and rerun fewer on the fixed text.

One run is evidence, not a verdict: a miss becomes a correction, never a merge blocker, except a
defect the edit introduced, fixed before the change is reported done. Claim an improvement only when
the edited run passes and the original misses.

An edit that changes what a skill shows the user first writes a short example of the new output, and
compares one run with it.

## Seeded test (when the edit changes how plans, builds or reviews behave)

List each behavior the edit changes (who reviews, what a round re-reads, when a step runs, what is
cut and what replaces it). For each, write a case that would expose it going wrong, and run it on the
edited guidance and on the behavior it replaced, through the
[seeded benchmark](references/seeded-benchmark.md), small by default. Report one row per changed
behavior (catches, false flags, time and cost, before and after) and name any left untested and why.

## Review

One fresh subagent that did not write the edit reads the whole diff, given the user's words that
asked for the change, `edit-skill`'s scope statement and the measured growth. It checks that the
change does what the scope says, at the right breadth, in the one owning place, without duplicating
another file or leaving a reader able to repeat the miss. Unexplained growth is a finding: net words
added where a rewrite would do, or a new step, agent, round, record, skill or dependency that removes
nothing and whose recorded reason doesn't hold. Repair each finding and have the same reviewer
re-read the repair; only its acceptance closes one.

## Output

```markdown
**Guidance test:** <change>
- Validation: <pass | problems fixed>
- Scenarios: <n run — pass/miss per scenario | skipped: no new process>
- Review: <accepted at head | open findings>
```
