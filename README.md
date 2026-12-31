# Agentic Self-Improvement

[![skills.sh](https://skills.sh/b/julien777z/agentic-self-improvement)](https://skills.sh/julien777z/agentic-self-improvement)

Agent skills that let coding agents improve how they work. They look back at what a session wasted,
trace it to the instruction or tool that caused it, and fix that on a draft pull request you review.

## Features

- Reviews each task's process once when it ends, from its transcript and timings, with an optional
  hook that asks for it when a turn ends without one.
- Finds the slowest, repeated and timed-out commands across a day of Claude Code and Codex sessions.
- Runs unattended on a schedule and opens draft pull requests with the fixes.
- Has a fresh agent review each fix before reporting it done.
- Runs on macOS, Linux and Windows.
- Leaves every merge to you.

## Set Up

Paste this into your coding agent:

```text
Set up https://github.com/julien777z/agentic-self-improvement for all my projects:

- Install its skills: npx skills add julien777z/agentic-self-improvement --skill "*" -g -y
- Turn on the end-of-task hook its README describes.
- Schedule the agent-improvement-autopilot skill to run every day at 08:00 in this app.

Ask me before replacing anything I already have or granting permissions.
```

To install only the skills, run the `npx` command yourself. You need Node.js 22.20 or newer, Python
3.11 or newer, `git`, and the [GitHub CLI](https://cli.github.com/), signed in.

## Skills

| Skill | What it does | When it runs |
|---|---|---|
| [`self-improvement-protocol`](.agents/skills/self-improvement-protocol/SKILL.md) | Says what counts as waste, when to look, and what is worth fixing. | At milestones and the end of a task. |
| [`agent-improvement-autopilot`](.agents/skills/agent-improvement-autopilot/SKILL.md) | Reviews the past day's sessions and opens draft pull requests fixing the causes of lost time. | On your schedule, or when you ask. |
| [`process-ledger`](.agents/skills/process-ledger/SKILL.md) | Keeps a task's private notes, delivers the corrections it queued, and holds the end-of-task hook. | From the start of a task until its final report. |

## End-of-Task Hook

Agents can finish a task without looking back. `process-ledger`'s `scripts/end_of_task.py`, run as a
`Stop` hook in Claude Code or Codex, asks the agent to continue when:

- the turn did a task's worth of work and no task notes exist for the session; or
- every step in the notes is done, but the look-back doesn't cover them.

It asks at most once per turn and changes nothing itself.

## What It Reads

The skills read the Claude Code and Codex session transcripts and task notes on your computer: a
script summarizes the commands, and the agent then reads the parts of the transcripts that matter.
Whatever it reads goes to that agent's model provider, including text from sessions you ran with
another provider, and transcripts can contain secrets. The skills tell agents to keep commands, paths
and secrets out of pull requests; review each draft before you share it.

## Local Development

```bash
git clone https://github.com/julien777z/agentic-self-improvement.git
cd agentic-self-improvement
npx skills add . --list
python3 -m unittest discover tests
```

On Windows, use `py -3` in place of `python3`.

Skills live in `.agents/skills/`. [Agent Sync](https://github.com/julien777z/agent-sync-action)
copies them to each harness's folder when a change reaches `main`.

## License

[MIT](LICENSE)
