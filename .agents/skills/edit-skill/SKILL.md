---
name: edit-skill
description: Add or change agent guidance in any repository — a skill, rule, agent definition, hook, harness setting or instruction file — including when the user points out a mistake in how an agent worked or questions where guidance lives, and when you notice a gap in guidance yourself. Fixes the underlying guidance at the breadth the user meant, writes it short, and has it tested.
---

# Edit Skill

Guidance exists to change what an agent does. Every word costs attention on every run that loads it,
and an over-specified rule makes capable models worse. Write the least text that reliably produces
the behavior. Read [writing guidance](references/writing.md) before editing.

## When it runs

- The user asks for a guidance change, or points out how an agent worked ("why did you…", "don't do
  that again"): fix the work and draft the guidance correction at its owner.
- You notice a gap yourself: `self-improvement-protocol` decides whether it is worth fixing. One-off
  slips, and anything the model does well unprompted, get no text.
- A request to encode a new process (workflow, tool or route) waits until that process has worked on
  real work; write the guidance from what ran, never from a failed attempt or workaround. Every
  other correction is written now.

## Where the source is

Edit a skill in the repository that owns it, never its installed copy, which the next update
overwrites. An installed skill may be a link into its source; otherwise the `skills` CLI's lock file
names the repository it came from: `skills-lock.json` in a project, or for a global install
`~/.agents/.skill-lock.json` (`$XDG_STATE_HOME/skills/.skill-lock.json` when that is set). A fix to
a skill someone else publishes goes in the user's own guidance, or upstream when the user asks.

## Workflow

1. **Check the premise.** Confirm the user's reading of what happened against the conversation and
   the code. If the existing guidance says the right thing and the agent missed it, find out why
   (wrong trigger, buried, contradicted) and fix that — never add a second copy. If nothing was
   missed, say so and stop. Read every fact the change rests on at its source. Search history for
   rules since dropped (`git log -S '<subject words>'` over the guidance folders). **Reversing a
   past rule is always a question**, however clear the new words, unless they name it. Ask in plain
   bullets: what happens today, what would change, no guidance text.
2. **Name the class.** If the user could mean the decision or its detection, ask which before
   editing. State the rejected outcome and the invariant preventing it. Cover the next instance, and
   get approval for policy beyond the request.
3. **Find the one owner.** Put the requirement in the skill that runs when it applies. Use a rule or
   instruction file only for what holds where no skill runs, or must bind before any skill loads.
   Search by subject and read what the owner and its loaded files already say.
4. **Edit by replacing.** Change the existing sentence rather than appending a clause; delete what
   the change makes redundant. A correction leaves the file no longer where possible, never by
   cutting or narrowing what agents may or must do beyond the request. Remove any other copy. Before
   renaming or removing a skill, or changing how it is invoked, search every repository and schedule
   that names it and update each.
5. **Stay inside the complexity budget.** Adding a mandatory step, subagent launch, review round,
   record, new skill, or dependency of one skill on another should remove something of the same
   kind. When it can't, add it only for a predictable miss no lighter fix prevents, and record why
   in the Growth line. Prefer, in order: a trigger or description fix, rewording, a script or check,
   then new text.
6. **Compare the cases.** Write what an agent following the text literally does before and after, in
   the reported case, a larger one (several parts or workers) and a neighbor. An outcome that
   changes in a case the user's words don't name is a question too, never your assumption. Reword
   until the rest comes out as they want. Then show the scope statement.
7. **Push now, deliver later.** Push the correction, without any part that waits on an answer, to a
   draft pull request, queue it in the task notes (`process-ledger`), follow it for the rest of this
   task, and return to the work. Its `test-skill` run waits until the task settles.

## Creating skills

A new skill is the last resort: each one's name and description load every turn. First fold the
subject into an existing skill, or broaden one.

## Output

```markdown
**Scope:** <the class of failure, in one line>
- Changes: <file — what now holds>
- History: <each rule dropped on the subject: untouched, restored or asked>
- Cases: <reported, larger, neighbor: what an agent does before → after>
- Growth: <net words; steps, agents, records or references added and what each replaced>
- Waiting on you: <questions asked, or nothing>
```
