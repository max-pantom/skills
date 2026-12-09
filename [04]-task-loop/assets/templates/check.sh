#!/usr/bin/env bash
# Acceptance checks. LOCKED during the loop. Runs from the project root.
# Every check prints "PASS <name>" or "FAIL <name>" (+ the last lines of output). Exit 0 only if all pass.
FAILED=0
check() { # check <name> <command...>      PASS if the command exits 0
  local name="$1"; shift; local out
  if out=$("$@" 2>&1); then echo "PASS $name"; else echo "FAIL $name"; printf '%s\n' "$out" | tail -12 | sed 's/^/    /'; FAILED=1; fi
}
check_sh() { local name="$1"; shift; check "$name" bash -c "$*"; }   # check_sh <name> "<shell pipeline>"
judge() { # judge <name> "<criterion>"     a FRESH agent answers PASS/FAIL (for things a command can't test)
  local name="$1" crit="$2" out
  out=$(printf 'You are a strict reviewer. Inspect the project in the current directory. Criterion: %s\nReply with exactly PASS or FAIL on the first line, then one line of evidence. Default to FAIL if unsure.' "$crit" \
        | ${JUDGE_CMD:-claude -p --dangerously-skip-permissions} 2>&1)
  if printf '%s' "$out" | head -3 | grep -q '^PASS'; then echo "PASS $name"; else echo "FAIL $name"; printf '%s\n' "$out" | head -3 | sed 's/^/    /'; FAILED=1; fi
}

# ---- checks (one per acceptance criterion) ----
check tests npm test --silent
check_sh health "curl -fsS localhost:3000/api/health >/dev/null"
# check visual-match python3 <skills>/[03]-match-loop/assets/compare.py score ref.png shots/home.png /tmp/vm --tokens tokens.json --exit-code
# judge readme-judge "README explains how to install in 5 steps or fewer"

exit $FAILED
