# <one-line task>
<!-- LOCKED once the loop starts. The runner stops (E05) if this file or check.sh changes. -->

## Outcome
<what exists when this is finished, 2-4 lines, concrete>

## Acceptance criteria (each one maps to a line in check.sh)
| # | Criterion (observable) | Check type | check.sh name |
|---|---|---|---|
| A1 | `npm test` passes | command | tests |
| A2 | `/api/health` returns 200 | command | health |
| A3 | home page matches ref (match-loop score PASS) | visual | visual-match |
| A4 | README explains install in <= 5 steps | judge | readme-judge |

## Constraints
- <stack, files not to touch, style, perf budget, no new deps ...>

## Out of scope
- <things the loop must NOT do, so it does not wander>

## Budget
max iterations: 20 | stall: 3 | per-iteration timeout: 1800s
