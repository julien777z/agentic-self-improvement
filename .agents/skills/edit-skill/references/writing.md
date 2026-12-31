# Writing Guidance

## Principles

1. **Write for a capable reader.** State the goal, the constraints that bite, and why.
2. **One rule, one place.** Each requirement lives in the file that runs when it applies. Others name
   that skill where a flow actually invokes it, by name only, and never copy its rule. No
   `## Dependencies` lists.
3. **An exception** gets a sub-bullet; several narrow cases sharing one reason become that reason.
4. **Quality requirements are kept; process is minimized.** What good code, tests and security look
   like is compressed but never silently dropped. Orchestration (rounds, receipts, records, who
   calls whom) is the first place to cut.
5. **Fewer agents.** Default to one agent that does and reviews its own work. Add an agent only
   where measured independence or parallelism pays for it.
6. **No "if the user asks" clauses.** The user can redirect any agent at any time, so the clause is
   noise. State the default. Authorization gates (merge, deploy, publish, release) and the
   user-invoked sentence in a description are the exceptions.
7. **Guidance holds decisions, not findings about a system.** A finding is an agent's conclusion about
   how infrastructure, a provider or a codebase behaves, or a rule resting only on one, such as "send
   the label printer batches under 50". It goes stale without anyone noticing. Remove the finding and
   keep the instruction it supports, unless the user set it.
8. **Read limits, never write them down.** Scripts and agents read what the computer can carry now.
   Only a limit outside the user's control, such as a service allowing one instance, is a number,
   with its source.

## Placement

- **Skills** carry how a kind of work is done; they load when that work starts.
- **Rules** scoped to file types carry what holds for a language, framework or tool.
- **Always-loaded instructions** (`AGENTS.md`, `CLAUDE.md`) carry only what must bind before any skill
  loads: what the repository is, its entry-point commands, and authorization limits.

## Shape

- A skill is a folder holding `SKILL.md` with `name` and `description` frontmatter, plus
  `references/`, `scripts/` and `assets/` as needed. The folder and `name` match.
- A skill's main idea goes near the top; the common path before edge cases.
- References hold what only some routes or readers need; `SKILL.md` says when to read each one.
- Headings name subjects, not rules.
- Name a skill so its name alone says what it does or holds: `export-invoice-pdf`, not `make-invoice`.
- The `description` says when the skill fires, in the words tasks arrive in, third person, main use
  first. A rule that must bind before the body is read takes one clause there. A user-only skill's
  description says so.
- Examples use invented names from an unrelated domain, never the incident's own vocabulary,
  identifiers or real data. Guidance states what holds now, without incident history or
  capital-letter emphasis.
- Absolutes ("never", "always") name their scope and reason in the same sentence.
- Cite a section by its name, never by a step number, which moves when a list is renumbered.
- Write provider-neutral text. Where harnesses differ, name each one's form beside the other.
