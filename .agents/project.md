# Project Guidance

This repository publishes agent skills that install through the `skills` CLI. `README.md` covers what
each one does.

- Edit skills in `.agents/skills/`. Agent Sync writes the harness folders and `AGENTS.md` from it.
- Skills must work for someone who has only this repository: name no skill, rule, path or service it
  doesn't hold.
- Skills and scripts work on macOS, Linux and Windows. Give a system that lacks something its own
  route instead of narrowing what is supported.
- Check a change with `npx skills add . --list`, which must list every skill, and
  `python3 -m unittest discover tests` (`py -3` on Windows). Run Checks repeats both on all three systems.
