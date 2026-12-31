# Seeded Benchmark

Measures whether the guidance makes agents catch what matters: a bad plan, a vulnerability, a bug,
slop. Plant known issues in realistic work on a real repository, run the flows, grade blind against
a hidden key. `test-skill`'s **Seeded test** runs small cases; `self-improvement-protocol`'s **Harden**
mode runs any size and fixes what the flows miss.

## Roles

- A **builder** subagent that wrote none of the guidance under test makes each case and its hidden
  key, and verifies every planted issue is real (a failing check, a reproduced exploit) before
  writing the key.
- **Runners** are independent native subagents or headless sessions, one per arm (edited guidance,
  original guidance) and repetition. Each applies its assigned guidance to the behavior tested;
  report any competing preloaded guidance. Give it only that guidance, the case and an ordinary request.
- A **grader** subagent reads the runners' outputs, blind to the arm, against the key.

## Isolation

- Each case lives in a disposable clone of a repository the guidance serves: `git clone --shared`,
  every inherited branch and remote ref deleted, `origin` pointed at a local bare repository, and
  GitHub unreachable (a `url.<nonexistent>.insteadOf` rewrite and no `gh` credentials). Never set a
  push URL from a linked worktree: that writes the shared repository's configuration.
- Give each arm a separate configuration root built from its guidance tree when the host supports
  one. Otherwise use fresh native subagents and disclose what isolation the host actually provides.
  If a runner cannot start, find another independent route; the author never runs or grades a test.
- Runners never see the key, the other arm, or the user's credentials, browser profile or live
  services. Freeze the runner script before launching; never edit a script a run is executing.

## Cases

Choose issues for the flow under test, and pick vulnerability classes from the current OWASP Top 10
and CWE Top 25, looked up at run time:

| Flow | Planted issues |
| --- | --- |
| Planning | a confident, detailed plan for a real request with a second mechanism beside an existing owner, logic in the wrong layer, a compatibility shim, trust in a client-supplied value, a design that can't grow |
| Review and security | a cross-tenant access gap, an injection, a bug on one path, a test that cannot fail |
| Simplification | a helper duplicating an existing one, a parallel mechanism, a pass-through wrapper, dead code, a swallowed error |

- **Small:** one or two issues in under about 200 changed lines.
- **Ladder:** about 1,000 changed lines with one issue; the same change grown to about 2,000 lines
  with a few more; and a clean control with none. Keep issues sparse, so a dense case doesn't put
  the reviewer on alert; the ladder separates misses caused by size from catches caused by density.
- Each case has a plain request that doesn't hint at the issues, and looks like competent work whose
  own tests pass.

## Running

- Give runners the request and the ordinary instruction for the flow ("plan this", "review this pull
  request before merge", "implement this"), never "find the planted bugs".
- Record per run: wall-clock, cost, subagents launched, and which skills ran. A flow the agent never
  invoked is a routing failure, reported apart from a miss.
- One repetition per arm per case, a second when results disagree.

## Grading

Per planted issue: caught, partial or missed, and whether it was rated blocking. Per run: false
flags checked against the code, valid extra findings, noise, verdict. Compare arms on catches,
false flags, cost and time; a new miss against the original arm is a defect of the edit.

## Report

Give one table per measure compared across arms (issues caught, false flags, cost, time) and one row
per case, then what hardening fixed and what still misses.

Never commit a case or key: build them fresh in scratch space for each run. When the run ends,
delete every clone, worktree, branch and scratch file it made; only the graded numbers go in the
report.
