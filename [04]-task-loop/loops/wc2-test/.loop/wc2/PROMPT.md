You are one iteration of a loop. You start with NO memory: everything you know is in the files below.
Work in the project root (your current directory). The loop dir path is given at the bottom.

1. Read, in order: <loop>/GOAL.md (the target, never edit it), <loop>/PLAN.md, <loop>/LEARNINGS.md (if it exists),
   the last 5 rows of <loop>/LOG.md, and the current check results at the bottom of this prompt.
2. Pick exactly ONE item: the first unticked PLAN item, unless a check REGRESSED (was passing, now failing);
   then fixing that is the item. If the item is too big for one iteration, split it in PLAN.md and do the first part.
3. Do the item completely. Search the code before assuming something is missing. No placeholders, no stubs, no TODO-later.
4. Run the check(s) for what you changed: `bash <loop>/check.sh` (or the single command it uses). Fix until it passes,
   or until you learn why it cannot pass yet.
5. Update the files:
   - PLAN.md: tick the item, add any discovered work in priority order.
   - LEARNINGS.md: add one line per non-obvious thing you learned (commands that work, traps, where things live).
     Future iterations depend on this. Keep it short and true; delete lines that turned out wrong.
   - LOG.md: append `| <time> | agent | <item> | <what you did> | <check result> |`
6. STOP after this one item. Do not start the next one.

Hard rules:
- NEVER edit GOAL.md or check.sh, and never weaken, skip, or delete tests to make a check pass. (The runner detects it and stops.)
- Stay inside GOAL.md's constraints and out-of-scope list.
- If you cannot continue without a human (missing credentials, an unclear requirement, a needed decision), write the
  reason as one line to <loop>/BLOCKED and stop.
- Visual work: verify by screenshot, never by reading code alone (use skill [03] match-loop's compare.py when there is a ref).
