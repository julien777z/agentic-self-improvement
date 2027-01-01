# Agentic Self-Improvement

[![View on skills.sh](https://img.shields.io/badge/skills.sh-View_skills-black)](https://skills.sh/julien777z/agentic-self-improvement)

Agent skills that let coding agents improve how they work. They look back at what a session wasted,
trace it to the instruction or tool that caused it, and fix that on a draft pull request you review.

## Features

- Reviews each task's process once when it ends, from its transcript and timings, with an optional
  hook that asks for it when a turn ends without one.
- Finds the slowest, repeated and timed-out commands across a project's recent Claude Code and
  Codex sessions.
- Runs unattended on the schedule you choose and opens draft pull requests with the fixes.
- Has a fresh agent review each fix before reporting it done.
- Runs on macOS, Linux and Windows.
- Works only in the projects you set it up in, and leaves every merge to you.

## Set Up

Open the project you want it in and paste this into your coding agent:

```text
Set up https://github.com/julien777z/agentic-self-improvement in this project only:

- Install its skills: npx skills add julien777z/agentic-self-improvement --skill "*" -y
- Turn on the hook its README lists.
- Ask me when the agent-improvement-autopilot skill should run on this project, such as every day at 8 AM, and add a lasting schedule for it in this app.
```

To install only the skills, run the `npx` command yourself in the project. `-y` picks the agents for
you and replaces the project's skills with the same names; leave it out to choose. `npx skills update
-p` fetches new versions.

You need Node.js 22.20 or newer, Python 3.12 or newer, `git`, and the
[GitHub CLI](https://cli.github.com/), signed in.

## Skills

| Skill | What it does | When it runs |
|---|---|---|
| [`self-improvement-protocol`](.agents/skills/self-improvement-protocol/SKILL.md) | Says what counts as waste, when to look, and what is worth fixing. | At milestones and the end of a task. |
| [`agent-improvement-autopilot`](.agents/skills/agent-improvement-autopilot/SKILL.md) | Reviews the project's sessions since its last round and opens draft pull requests fixing the causes of lost time. | On your schedule, or when you ask. |
| [`process-ledger`](.agents/skills/process-ledger/SKILL.md) | Keeps a task's private notes and delivers the corrections it queued. | From the start of a task until its final report. |

## Hooks

| Hook | What it does | When it runs |
|---|---|---|
| [`end_of_task.py`](.agents/skills/process-ledger/scripts/end_of_task.py) | Sends the agent back, at most once per turn, if it did a task's worth of work without notes or finished without looking back. | When a turn ends (`Stop` in Claude Code and Codex). |

## What It Reads

The skills read the project's Claude Code and Codex session transcripts and task notes. A script
searches the transcripts on your computer for the project's sessions and summarizes their commands;
the agent then reads the parts that matter. A scheduled round also looks at which processes are using
the computer. Whatever it reads goes to that agent's model provider, including text from sessions you
ran with another provider, and transcripts can contain secrets. The skills tell agents to keep
commands, paths and secrets out of pull requests; review each draft before you share it.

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
