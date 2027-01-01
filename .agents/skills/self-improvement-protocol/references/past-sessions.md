# Past Sessions

Look back over every session of a period, the past day unless the user names another, instead of the
task in hand. What the sessions built is judged only for what it shows about the agents' process and
skills.

## Survey

1. From this skill's folder, run `python3 scripts/find_slow_commands.py --exclude <this session's ID>
   --hours <length of the period, rounded up>`. It shows, for what Claude Code and Codex ran on this
   computer over that time, what each program took, the slowest commands, those cut off, and how many
   long ones overlapped. A message running several programs charges each its whole time, so a
   program's own cost lies between its `minutes alone` and its `minutes`. A Claude command moved to
   the background counts only until then, and a Codex command is never marked cut off. `--match
   <pattern>` counts one command across sessions; run it for each suspect.
2. Read what holds the computer now, changing nothing: CPU load, memory use, and the top processes by
   CPU and memory, grouped by the session or checkout that started them.
3. Find the skills that ran: in the whole transcript of each session active in the period, since a
   skill may have started before it, search for calls to the `Skill` tool, reads of a `SKILL.md` and
   the user asking for a skill by name, leaving out this session's. A session that edited, reviewed
   or listed a skill didn't use it, and a resumed session stored under two IDs is one. For each skill
   that shaped delivered work, read what the user asked for, what the skill set out to do, what came
   out, and what the user said next. Start where the user corrected, repeated or questioned
   something, then where one skill ran in several sessions.
4. Read the task notes (`process-ledger` says where they live) for `look_back` and the `causes`
   earlier look-backs judged, and in the transcripts the user's corrections and repeated requests,
   the subagents launched, failed and relaunched, finished replies a hook sent back, and calls
   failing the same way in several sessions. Many turns in a transcript's user role are another
   agent's brief or a notice.

Transcripts live in `projects/` under `$CLAUDE_CONFIG_DIR` (default `~/.claude`) for Claude Code and
`sessions/` and `archived_sessions/` under `$CODEX_HOME` (default `~/.codex`) for Codex. When the
survey counts nothing for a harness in use, find its real folder and run the survey again with that
variable set. Transcripts can run to hundreds of megabytes: search them and read around the hits,
never whole. **Trust** and **What evidence may leave the computer** in this skill cover everything read
here. Leave a session still running, and its branches, alone; a cause it is already fixing is its
own.

## Find the causes

Judge what the survey shows by **What to look for**. Group it by cause across sessions, since one
session's slip is often every session's habit. For each cause, state from the evidence:

- what the agents ran or did, in how many sessions, and what it cost: time, or what the user didn't
  get;
- what was needed: the cheapest run that would have given the same answer, or the result the skill is
  for;
- why: the guidance line, project instruction or tool default that led there, the case a skill leaves
  out, or the rule that forbids it and why it didn't take hold.

## Choose

- Rank by what was lost across sessions (a result the user asked for, time, repeated work, computer
  load) and how surely it recurs. Fix every cause worth it that you can finish, costliest first,
  related or not: one finished fix never ends the work while another is left. A cause isn't worth it
  when it won't recur or its fix would save less than it costs every later run to read; fix none when
  none is.
- Never trade correctness for speed: a cheaper run must still catch what the full one is there to
  catch, with the full one kept where it decides, such as CI.
- Skip a cause a fix has reached since those sessions ran, an open pull request fixes, or a closed
  unmerged one proposed; look in the repository that owns it. Skip one an earlier look-back judged
  not worth fixing or left to the user, unless its cost has grown; one it had no room for stays a
  candidate. A cause that came back after its fix merged is a new one: the fix failed. What a fix
  leaves counts as its own cause, at its own cost.

## Fix

1. Fix each chosen cause at the owner every case shares, as **What to fix** says. Work in a fresh
   worktree of the freshly fetched default branch.
2. Measure the fixed run against the old one, and rerun a skill that fell short on the case that
   showed it, describing what it would send, publish, deploy or change outside the worktree instead
   of doing it, or say in the pull request why that can't be done. Run the repository's own checks.
3. Have a fresh subagent that didn't write the change review the whole diff, and repair what it finds
   before opening the pull request.

In the task notes, record each cause judged under `causes`, for the next look-back.

## Report

```markdown
**Past sessions:** <sessions read, time they spent in commands, or "nothing worth fixing">
- Fixed: <per cause: what agents did, sessions and what it cost, what happens instead, before → after>
- Pull requests: <links>
- Computer: <the busiest moment and what ran then, and what holds CPU and memory now>
- Judgment calls: <each choice the user would otherwise have made, and why>
- Left alone: <every other loss the survey showed, its cost, and why it wasn't fixed>
```
