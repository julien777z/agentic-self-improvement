# Project Guidance

This repository publishes agent skills that install through the `skills` CLI. `README.md` covers what
each one does.

- Edit skills in `.agents/skills/`. Agent Sync writes the harness folders and `AGENTS.md` from it.
- Skills must work for someone who has only this repository: name no skill, rule, path or service it
  doesn't hold.
- Check a change with `npx skills add . --list`, which must list every skill, and by running any
  changed script.
