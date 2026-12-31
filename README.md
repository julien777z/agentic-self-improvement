# Agentic Self-Improvement

[![skills.sh](https://skills.sh/b/julien777z/agentic-self-improvement)](https://skills.sh/julien777z/agentic-self-improvement)

Agent skills that let coding agents improve how they work. They look back at what a session wasted,
trace it to the instruction or tool that caused it, and fix that on a draft pull request you review.

## Features

- Reviews each task's process once when it ends, from its transcript and timings.
- Finds the slowest, repeated and timed-out commands across a day of Claude Code and Codex sessions.
- Runs unattended on a schedule and opens draft pull requests with the fixes.
- Turns a correction you give an agent into a short, lasting change to its skills or rules.
- Tests guidance changes with fresh agents, including against planted bugs.
- Leaves every merge to you.

## Install

Install every skill with the [skills.sh](https://skills.sh) CLI, which asks which agents to install
them for:

```bash
npx skills add julien777z/agentic-self-improvement --skill '*' -g
```

`-g` installs them for all your projects; leave it out to install into the current one. The skills
call each other, so keep the whole set. Check first for skills of your own with the same names, such as
`edit-skill`, which the install would replace. Later, `npx skills update -g` fetches new versions.

You also need:

- macOS or Linux
- Node.js 22.20 or newer for the CLI, and Python 3.11 or newer for the scripts
- `git` and the [GitHub CLI](https://cli.github.com/), signed in, for the draft pull requests

## Skills

| Skill | What it does | When it runs |
|---|---|---|
| [`self-improvement-protocol`](.agents/skills/self-improvement-protocol/SKILL.md) | Says what counts as waste, when to look, and what is worth fixing. | At milestones and the end of a task, or when you ask to harden your skills. |
| [`agent-improvement-autopilot`](.agents/skills/agent-improvement-autopilot/SKILL.md) | Reviews the past day's sessions and opens draft pull requests fixing the causes of lost time. | On your schedule, or when you ask. |
| [`process-ledger`](.agents/skills/process-ledger/SKILL.md) | Keeps a task's private notes and delivers the corrections it queued. | From the start of a task until its final report. |
| [`edit-skill`](.agents/skills/edit-skill/SKILL.md) | Finds the one file that owns a behavior and changes it in as few words as work. | When you correct an agent or ask for a guidance change. |
| [`test-skill`](.agents/skills/test-skill/SKILL.md) | Validates, tries out and reviews a guidance change. | Before a guidance change is reported done. |

Agents pick these up from their descriptions. To have the end-of-task review run every time, add this
to your `AGENTS.md` or `CLAUDE.md`:

```markdown
- Start every task's notes with `process-ledger`, and run it again when the work settles, before the
  final reply.
```

## Run the Autopilot on a Schedule

Paste this into the agent you want to run it, from the repository that holds your own skills and
instructions:

```text
Set up agent-improvement-autopilot to run every day at 08:00 my time, using the scheduler built into
the app you are running in. If it has none that keeps running after this session ends, use my
computer's own scheduler (cron or launchd) with your non-interactive command.

1. Check that a new session in this repository would find agent-improvement-autopilot,
   self-improvement-protocol, process-ledger, edit-skill and test-skill, all from
   julien777z/agentic-self-improvement. If a skill of mine has one of those names, stop and ask me
   before replacing it. Then install any that are missing:
   npx skills add julien777z/agentic-self-improvement --skill '*' -g
2. Check that git, gh (signed in) and Python 3.11 or newer work from the environment the scheduled
   run will have, which may have a shorter PATH than this one.
3. Look for a schedule that already does this job, under any name. If there is one, ask me whether to
   replace it.
4. Create the schedule. Each run starts a new session in this repository with the prompt:
   Run the agent-improvement-autopilot skill.
   No one will be there to answer permission prompts. Tell me which permissions the run needs, and
   ask me before granting any.
5. Read the schedule back, then tell me when it next runs, where its report will appear, and how to
   pause or remove it.
```

### Set It Up Yourself

With Claude Code and cron, add this in `crontab -e`:

```cron
PATH=/opt/homebrew/bin:/usr/local/bin:/usr/bin:/bin
# Every day at 08:00
0 8 * * * cd "$HOME/code/my-skills" && "$HOME/.local/bin/claude" -p "Run the agent-improvement-autopilot skill." --permission-mode auto >> "$HOME/agent-improvement.log" 2>&1
```

Change the folder to your own, and the command to the path `which claude` prints. The `PATH` line
applies to every entry below it. Set the time a few minutes ahead for the first run and read the log:
cron may not reach the sign-ins your terminal uses. Each run covers the past 24 hours, and its report
is the last thing it writes to the log.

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
python3 .agents/skills/self-improvement-protocol/scripts/find_slow_commands.py --hours 24
```

Skills live in `.agents/skills/`. [Agent Sync](https://github.com/julien777z/agent-sync-action)
copies them to each harness's folder when a change reaches `main`.

## License

[MIT](LICENSE)
