#!/usr/bin/env bash
FAILED=0
PY=.venv/bin/python
check() { local name="$1"; shift; local out; if out=$("$@" 2>&1); then echo "PASS $name"; else echo "FAIL $name"; printf '%s\n' "$out" | tail -12 | sed 's/^/    /'; FAILED=1; fi; }
check_sh() { local name="$1"; shift; check "$name" bash -c "$*"; }
judge() { local name="$1" crit="$2" out
  out=$(printf 'You are a strict reviewer. Inspect the project in the current directory. Criterion: %s\nReply with exactly PASS or FAIL on the first line, then one line of evidence. Default to FAIL if unsure.' "$crit" | ${JUDGE_CMD:-claude -p --dangerously-skip-permissions} 2>&1)
  if printf '%s' "$out" | head -3 | grep -q '^PASS'; then echo "PASS $name"; else echo "FAIL $name"; printf '%s\n' "$out" | head -3 | sed 's/^/    /'; FAILED=1; fi; }
check_sh plain "out=\$($PY wc2.py sample.txt) && echo \"\$out\" && [ \"\$out\" = '3 9 44 sample.txt' ]"
check_sh json-stdin "out=\$(echo 'a b' | $PY wc2.py --json) && echo \"\$out\" && $PY -c 'import json,sys; assert json.loads(sys.argv[1])=={\"lines\":1,\"words\":2,\"chars\":4}' \"\$out\""
check_sh missing-file "$PY wc2.py nope.txt 2>/tmp/wc2err.txt; rc=\$?; [ \$rc -eq 1 ] && [ -s /tmp/wc2err.txt ]"
check_sh tests "$PY -m pytest -q >/tmp/wc2pt.txt 2>&1; rc=\$?; tail -3 /tmp/wc2pt.txt; n=\$(grep -oE '[0-9]+ passed' /tmp/wc2pt.txt | cut -d' ' -f1); [ \$rc -eq 0 ] && [ \${n:-0} -ge 5 ]"
if [ -f README.md ]; then JUDGE_CMD="claude -p --dangerously-skip-permissions --model haiku" judge readme "README.md explains usage of wc2.py with examples for files, stdin, and --json"; else echo "FAIL readme"; echo "    README.md missing"; FAILED=1; fi
exit $FAILED
