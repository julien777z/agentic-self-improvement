# Agentic Self-Improvement

[![View on skills.sh](https://img.shields.io/badge/skills.sh-View_skills-black)](https://skills.sh/julien777z/agentic-self-improvement)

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
- Turn on the hook its README lists.
- Schedule the agent-improvement-autopilot skill to run every day at 08:00 in this app, even after this session ends.

Ask me before replacing anything I already have or granting permissions.
```

To install only the skills, run the `npx` command yourself. `-g` installs them for all your projects;
without it, they go into the current one. `-y` picks every agent on your computer and replaces skills
with the same names; leave it out to choose. `npx skills update -g` fetches new versions.

You need Node.js 22.20 or newer, Python 3.12 or newer, `git`, and the
[GitHub CLI](https://cli.github.com/), signed in.

## Skills

| Skill | What it does | When it runs |
|---|---|---|
| [`self-improvement-protocol`](.agents/skills/self-improvement-protocol/SKILL.md) | Says what counts as waste, when to look, and what is worth fixing. | At milestones and the end of a task. |
| [`agent-improvement-autopilot`](.agents/skills/agent-improvement-autopilot/SKILL.md) | Reviews the past day's sessions and opens draft pull requests fixing the causes of lost time. | On your schedule, or when you ask. |
| [`process-ledger`](.agents/skills/process-ledger/SKILL.md) | Keeps a task's private notes and delivers the corrections it queued. | From the start of a task until its final report. |

## Hooks

| Hook | What it does | When it runs |
|---|---|---|
| [`end_of_task.py`](.agents/skills/process-ledger/scripts/end_of_task.py) | Sends the agent back, at most once per turn, if it did a task's worth of work without notes or finished without looking back. | When a turn ends (`Stop` in Claude Code and Codex). |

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
uv sync --locked
uv run --locked pytest
uv run --locked black .
uv run --locked pyright
```

The tests need [uv](https://docs.astral.sh/uv/), which installs Python and the test tools.

Skills live in `.agents/skills/`. [Agent Sync](https://github.com/julien777z/agent-sync-action)
copies them to each harness's folder when a change reaches `main`.

## License

[MIT](LICENSE)
