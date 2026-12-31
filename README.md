# Agentic Self-Improvement

[![skills.sh](https://skills.sh/b/julien777z/agentic-self-improvement)](https://skills.sh/julien777z/agentic-self-improvement)

Agent skills that let coding agents improve how they work. They look back at what a session wasted,
trace it to the instruction or tool that caused it, and fix that on a draft pull request you review.

## Features

- Reviews each task's process once when it ends, from its transcript and timings.
- Finds the slowest, repeated and timed-out commands across a day of Claude Code and Codex sessions.
- Runs unattended on a schedule and opens draft pull requests with the fixes.
- Has a fresh agent review each fix before reporting it done.
- Runs on macOS, Linux and Windows.
- Leaves every merge to you.

## Install

Install every skill with the [skills.sh](https://skills.sh) CLI, which asks which agents to install
them for:

```bash
npx skills add julien777z/agentic-self-improvement --skill "*" -g
```

`-g` installs them for all your projects; leave it out to install into the current one. The skills
call each other, so keep the whole set. Check first for skills of your own with the same names, such as
`process-ledger`, which the install would replace. Later, `npx skills update -g` fetches new versions.

You also need:

- Node.js 22.20 or newer for the CLI, and Python 3.11 or newer for the scripts
- `git` and the [GitHub CLI](https://cli.github.com/), signed in, for the draft pull requests

## Skills

| Skill | What it does | When it runs |
|---|---|---|
| [`self-improvement-protocol`](.agents/skills/self-improvement-protocol/SKILL.md) | Says what counts as waste, when to look, and what is worth fixing. | At milestones and the end of a task. |
| [`agent-improvement-autopilot`](.agents/skills/agent-improvement-autopilot/SKILL.md) | Reviews the past day's sessions and opens draft pull requests fixing the causes of lost time. | On your schedule, or when you ask. |
| [`process-ledger`](.agents/skills/process-ledger/SKILL.md) | Keeps a task's private notes and delivers the corrections it queued. | From the start of a task until its final report. |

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
computer's own scheduler (cron, launchd or Task Scheduler) with your non-interactive command.

1. Check that a new session in this repository would find agent-improvement-autopilot,
   self-improvement-protocol and process-ledger, all from
   julien777z/agentic-self-improvement. If a skill of mine has one of those names, stop and ask me
   before replacing it. Then install any that are missing:
   npx skills add julien777z/agentic-self-improvement --skill "*" -g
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

These examples use Claude Code. Change the folder to your own, and the command to the path that
`which claude` prints (`where.exe claude` on Windows).

On macOS or Linux, add this in `crontab -e`. The `PATH` line applies to every entry below it.

```cron
PATH=/opt/homebrew/bin:/usr/local/bin:/usr/bin:/bin
# Every day at 08:00
0 8 * * * cd "$HOME/code/my-skills" && "$HOME/.local/bin/claude" -p "Run the agent-improvement-autopilot skill." --permission-mode auto >> "$HOME/agent-improvement.log" 2>&1
```

On Windows, create a task in Task Scheduler with a daily trigger at 08:00 and this action:

| Field | Value |
|---|---|
| Program/script | `cmd` |
| Add arguments | `/c ""%USERPROFILE%\.local\bin\claude.exe" -p "Run the agent-improvement-autopilot skill." --permission-mode auto >> "%USERPROFILE%\agent-improvement.log" 2>&1"` |
| Start in | The folder holding your skills, such as `C:\code\my-skills` |

Set the time a few minutes ahead for the first run and read the log: a scheduled run may not reach the
sign-ins your terminal uses. Each run covers the past 24 hours, and its report is the last thing it
writes to the log.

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
