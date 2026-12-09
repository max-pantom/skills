# [04] Task Loop

> A better "Ralph loop": run a fresh agent on a task again and again until locked, agent-proof CHECKS say it is done. Works for any task (code, content, a game scene, a doc). The checks decide "done", never the agent's own claim.

## When to use
- "Keep going until X works", "loop on this until done", "Ralph loop", "autonomous run", "don't stop until the tests pass / it matches the ref".
- The task is big enough that one pass will not finish it, AND "finished" can be tested.

## Do NOT use when
- The task is small: just do it.
- "Done" is pure taste with no way to check (ask the user to define checks first, E02/E13).
- The user wants to approve every step (use a normal session).

## How it beats a plain Ralph loop
1. **Locked, agent-proof checks** decide done. `GOAL.md` and `check.sh` are hashed at start; if an agent edits either (or the number of checks drops) the runner stops with E05.
2. **Done must pass twice in a row** (no flaky "done"). Zero checks never counts as done.
3. **Fresh context every iteration**; memory lives in files (`PLAN.md`, `LEARNINGS.md`, `LOG.md`), not in a growing chat.
4. **One PLAN item per iteration**, then stop. Small steps, steady progress.
5. **Stop conditions**: all checks pass, stalled (no new check passing in N iterations), same failure repeating, regression, agent wrote BLOCKED, timeout, max iterations.
6. **Visual and fuzzy goals are checkable**: a `visual-match` check wraps [03] match-loop's `compare.py`; a `judge` check asks a separate fresh agent for PASS/FAIL.

## Inputs you need
| Input | How to get it | Required |
|---|---|---|
| The task, in the user's words | User message | yes |
| Acceptance criteria that are OBSERVABLE | Derive, then show the user and get a yes | yes |
| Project root | Current dir or user | yes |
| Agent command | Default `claude -p --dangerously-skip-permissions`; codex: `"codex exec --full-auto -"` | no |
| Budget | Defaults: max 20 iterations, stall 3, timeout 1800s per iteration | no |

## Layout
Loop state lives inside the project: `<project>/.loop/<slug>/`
```
GOAL.md        the target + criteria table (LOCKED)
check.sh       one PASS/FAIL line per criterion (LOCKED, runs from the project root)
PLAN.md        ordered items, one per iteration (agent edits)
PROMPT.md      the iteration prompt (from templates/PROMPT.md)
LEARNINGS.md   agent notes for future iterations (agent edits)
LOG.md         one row per iteration
status.json    {state, iteration, passed, total, best, reason}
iterations/    NN.prompt.md and NN.log for every iteration
workdir        (optional) project path if the loop dir is not at <project>/.loop/<slug>
```
Templates: `assets/templates/` (GOAL.md, PLAN.md, PROMPT.md, check.sh). Runner: `assets/loop.sh`.
Skill-test loops live in this skill's own `loops/` folder (example: `loops/wc2-test/`).

## Procedure

### 1. Turn the task into checks (the whole skill hinges on this)
1. Write `GOAL.md` from the template: Outcome (2-4 concrete lines), Acceptance criteria table, Constraints, Out of scope, Budget.
2. Each criterion must be observable and map to ONE check in `check.sh`:
   | Kind | Use for | How |
   |---|---|---|
   | command | tests, builds, API responses, file exists, output equals | `check name cmd...` / `check_sh name "pipeline"` |
   | visual-match | "looks like the ref" | `compare.py score ref.png shot.png outdir --tokens tokens.json --exit-code` ([03]) |
   | judge | docs quality, tone, "explains X" | `judge name "criterion"`, a fresh agent says PASS/FAIL (default FAIL) |
3. **Verify expected values with the real tool first** (e.g. run real `wc` before asserting counts). A wrong expectation makes the loop impossible.
4. **Prove the checks are real**: run `check.sh` on the empty project. Every check must FAIL ("red first"). If one passes already, it tests nothing: fix it. Then, if possible, run a known-good solution and see all PASS, then remove it.
5. Show the user the criteria and checks in plain words. Get a yes. After this they are locked.

### 2. Seed the plan
Fill `PLAN.md` with 3-10 small ordered items (each fits in one iteration). Copy `PROMPT.md` unchanged (edit only project-specific hints). Create empty `LEARNINGS.md` and `LOG.md`.

### 3. Run
```
bash <skill>/assets/loop.sh <project>/.loop/<slug> [--agent "<cmd>"] [--max 20] [--stall 3] [--timeout 1800] [--git] [--once]
```
- Use `--git` in a git repo for a rollback checkpoint after every iteration.
- Use `--once` to test one iteration inside the current session first.
- Long runs: start in the background and read `status.json` / `LOG.md` instead of waiting.

### 4. React to how it stopped
| status.json state | Meaning | You do |
|---|---|---|
| DONE | all checks passed twice | Verify yourself (step 5), then report |
| STALLED | no progress for N iterations | Read `iterations/*.log` + `LEARNINGS.md`; re-plan (split items) or ask the user |
| BLOCKED | agent wrote `BLOCKED` (needs a human) | Answer, delete `BLOCKED`, re-run |
| TAMPERED | GOAL/check changed | Restore (`git diff`), or delete `.lock` if the user changed it on purpose |
| MAX_ITERATIONS | ran out | Report what is left; raise `--max` only if progress was steady |

### 5. Verify before claiming done (mandatory)
The runner says checks pass; you still look. Run `check.sh` yourself, open the real output (run the app, screenshot visuals, read the file). A passing but wrong result means the CHECKS were too weak: tell the user, propose extra checks, and do not pretend.

## Acceptance checklist
- [ ] Every criterion maps to exactly one check; red-first proven.
- [ ] User approved the criteria before the loop started.
- [ ] Loop ended in DONE (confirmed twice), or the stop reason is reported honestly.
- [ ] `check.sh` and `GOAL.md` untouched (no E05).
- [ ] You inspected the real result yourself.
- [ ] `LEARNINGS.md` and `LOG.md` are readable by the next person.

## Rules
- The agent never edits `GOAL.md` / `check.sh`, never weakens or deletes tests. The runner enforces it; the prompt says it.
- One PLAN item per iteration. Search before assuming something is missing. No stubs.
- Never use `--dangerously-skip-permissions` outside a project the user trusts and a disposable-safe folder; tell the user when you use it.
- Do not loop forever: always set a budget.
- Judge checks default to FAIL when unsure; use command checks wherever a command can decide.

## ERRORS (printed by loop.sh; print the same format yourself)
Format: `[SKILL 04 task-loop] Exx <message> -> <what to do>`
| Code | Meaning | Fix |
|---|---|---|
| E01 | bad usage / loop dir or workdir not found | create the loop dir from templates/, write the project path into `workdir` |
| E02 | GOAL.md / PLAN.md / PROMPT.md / check.sh missing | copy from templates/ and fill in |
| E03 | agent command not installed | install it or pass `--agent "<cmd>"` |
| E04 | check.sh printed no PASS/FAIL lines | use the `check` / `check_sh` / `judge` helpers |
| E05 | GOAL.md or check.sh changed (or check count dropped) | restore them; delete `.lock` only if the user changed them on purpose |
| E06 | agent wrote BLOCKED | answer it, delete `BLOCKED`, re-run |
| E07 | iteration timed out | item too big: split it in PLAN.md |
| E08 | agent exited non-zero | read `iterations/NN.log` |
| E09 | regression (passing count dropped) | next iteration must fix or revert (use `--git`) |
| E10 | same checks failing repeatedly | change approach in PLAN.md or ask the user |
| E11 | stalled, no new check passing in N iterations | re-plan or ask the user |
| E12 | max iterations reached | report what is left |
| E13 | criteria cannot be made observable (skill-level) | `[SKILL 04 task-loop] E13 No observable criteria -> ask the user what they would look at to call it done.` |

## Final report format
```
Task loop: <slug>   result: DONE | STALLED | BLOCKED | MAX_ITERATIONS | TAMPERED
Checks: <passed>/<total> (<list of names + PASS/FAIL>)
Iterations: <n>   best: <n>   stop reason: <one line>
What got built: <3-5 concrete bullets>
Verified by me: <what I ran/opened/screenshotted besides the checks>
Weak spots: <checks that might be too weak, anything not verified>
```
