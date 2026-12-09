#!/usr/bin/env bash
# [04] task-loop runner: Ralph-style loop, but the CHECKS decide "done", not the agent.
#
#   loop.sh <loop_dir> [--agent "<cmd>"] [--max 20] [--stall 3] [--timeout 1800] [--git] [--once]
#
# <loop_dir> holds GOAL.md, PLAN.md, PROMPT.md, check.sh (see templates/). Each iteration:
#   1. run check.sh  -> if every check passes (twice in a row): DONE
#   2. pipe PROMPT.md into a FRESH agent run (new context every time; state lives in files)
#   3. run check.sh again, log the score, detect stall / repeat failure / regression / tampering / BLOCKED
# --agent  default: claude -p --dangerously-skip-permissions   (codex: "codex exec --full-auto -")
# --git    commit a checkpoint after every iteration (easy rollback); needs a git repo
# --once   run a single iteration (in-session testing)
# Errors print as: [SKILL 04 task-loop] Exx <message> -> <what to do>
set -uo pipefail

err() { echo "[SKILL 04 task-loop] $1 $2 -> $3" >&2; }
die() { err "$@"; exit 1; }

[ $# -ge 1 ] || die E01 "usage: loop.sh <loop_dir> [options]" "create the loop dir from templates/ first"
L="$(cd "$1" 2>/dev/null && pwd)" || die E01 "loop dir not found: $1" "create it from templates/ first"; shift
AGENT="claude -p --dangerously-skip-permissions"; MAX=20; STALL=3; TMO=1800; GIT=0; ONCE=0
while [ $# -gt 0 ]; do
  case "$1" in
    --agent) AGENT="$2"; shift ;; --max) MAX="$2"; shift ;; --stall) STALL="$2"; shift ;;
    --timeout) TMO="$2"; shift ;; --git) GIT=1 ;; --once) ONCE=1 ;;
    *) die E01 "unknown option $1" "see the header of loop.sh" ;;
  esac; shift
done
for f in GOAL.md PLAN.md PROMPT.md check.sh; do [ -f "$L/$f" ] || die E02 "missing $L/$f" "copy it from templates/ and fill it in"; done
AGENT_BIN="${AGENT%% *}"; command -v "$AGENT_BIN" >/dev/null || die E03 "agent command not found: $AGENT_BIN" "install it or pass --agent \"<cmd>\""
WORK="$(cd "$L/../.." 2>/dev/null && pwd)"; [ -f "$L/workdir" ] && WORK="$(cat "$L/workdir")"   # project root (default: two levels up from .loop/<slug>)
mkdir -p "$L/iterations"
cd "$WORK" || die E01 "workdir not found: $WORK" "write the project path into $L/workdir"

hash_of() { shasum "$L/GOAL.md" "$L/check.sh" | shasum | cut -c1-12; }
LOCK="$L/.lock"; [ -f "$LOCK" ] || hash_of > "$LOCK"
run_checks() { # -> writes last-check.txt, echoes "passed total"
  bash "$L/check.sh" > "$L/last-check.txt" 2>&1; local rc=$?
  local p t; p=$(grep -c '^PASS' "$L/last-check.txt"); t=$(grep -cE '^(PASS|FAIL)' "$L/last-check.txt")
  [ "$t" -gt 0 ] || { err E04 "check.sh printed no PASS/FAIL lines" "use the check helper in templates/check.sh"; echo "0 0 $rc"; return; }
  echo "$p $t $rc"
}
status() { printf '{"state":"%s","iteration":%s,"passed":%s,"total":%s,"best":%s,"reason":"%s"}\n' "$1" "$2" "$3" "$4" "$5" "$6" > "$L/status.json"; }
logline() { echo "| $(date '+%H:%M') | runner | iter $1 | checks $2/$3 | $4 |" >> "$L/LOG.md"; }

read P T RC <<< "$(run_checks)"; BEST=$P; SINCE=0; LASTFAIL=""; REPEAT=0; T0=$T   # number of checks is locked too
tamper() { # goal/checks edited, or checks disappeared -> stop
  if [ "$(hash_of)" != "$(cat "$LOCK")" ] || [ "$T" -ne "$T0" ]; then
    err E05 "GOAL.md or check.sh changed during the loop (checks $T0 -> $T)" "the goal/checks are locked; restore them (git diff) or delete $LOCK if YOU changed them on purpose"
    status TAMPERED "$1" "$P" "$T" "$BEST" "goal/checks edited"; exit 1
  fi
}
echo "== task-loop: $(head -1 "$L/GOAL.md" | sed 's/^# *//')  | start checks $P/$T | agent: $AGENT"
[ "$T" -gt 0 ] || { status BLOCKED 0 0 0 0 "no checks"; exit 1; }

for ((i=1; i<=MAX; i++)); do
  if [ "$T" -gt 0 ] && [ "$P" -eq "$T" ] && [ "$RC" -eq 0 ]; then
    read P2 T2 RC2 <<< "$(run_checks)"   # confirm: must pass twice (no flaky done)
    if [ "$T2" -eq "$T0" ] && [ "$P2" -eq "$T2" ] && [ "$RC2" -eq 0 ]; then
      echo "== DONE: all $T checks pass (confirmed twice) after $((i-1)) iterations"; logline "$((i-1))" "$P" "$T" "DONE"
      status DONE $((i-1)) "$P" "$T" "$BEST" "all checks pass"; exit 0
    fi
  fi
  tamper "$i"
  [ -f "$L/BLOCKED" ] && { err E06 "agent reported BLOCKED: $(head -1 "$L/BLOCKED")" "answer it, delete $L/BLOCKED, re-run"; status BLOCKED "$i" "$P" "$T" "$BEST" "$(head -1 "$L/BLOCKED" | tr '"' "'")"; exit 2; }

  N=$(printf %02d $i); echo "-- iteration $N  (checks $P/$T, best $BEST)"
  { cat "$L/PROMPT.md"; printf '\n\n## Runner context (iteration %s of max %s)\nLoop dir: %s\nCurrent checks (%s/%s pass):\n```\n' "$N" "$MAX" "$L" "$P" "$T"; cat "$L/last-check.txt"; printf '```\n'; } > "$L/iterations/$N.prompt.md"
  perl -e 'alarm shift; exec @ARGV' "$TMO" bash -c "$AGENT" < "$L/iterations/$N.prompt.md" > "$L/iterations/$N.log" 2>&1
  ARC=$?; [ $ARC -eq 142 ] && err E07 "iteration $N timed out after ${TMO}s" "task too big for one iteration: split the PLAN item"
  [ $ARC -ne 0 ] && [ $ARC -ne 142 ] && err E08 "agent exited $ARC in iteration $N" "see $L/iterations/$N.log"

  read P T RC <<< "$(run_checks)"; tamper "$i"
  FAILSIG=$(grep '^FAIL' "$L/last-check.txt" | shasum | cut -c1-12)
  NOTE="agent exit $ARC"
  if [ "$P" -lt "$BEST" ]; then err E09 "regression: checks $BEST -> $P" "next iteration must fix or revert (git checkpoints with --git)"; NOTE="$NOTE, REGRESSION"; fi
  if [ "$P" -gt "$BEST" ]; then BEST=$P; SINCE=0; else SINCE=$((SINCE+1)); fi
  if [ "$FAILSIG" = "$LASTFAIL" ] && [ "$P" -lt "$T" ]; then REPEAT=$((REPEAT+1)); else REPEAT=0; fi; LASTFAIL=$FAILSIG
  logline "$N" "$P" "$T" "$NOTE"
  [ $GIT -eq 1 ] && git add -A >/dev/null 2>&1 && git commit -qm "task-loop iter $N: checks $P/$T" >/dev/null 2>&1
  echo "   checks $P/$T  best $BEST  no-progress $SINCE/$STALL"
  if [ "$P" -lt "$T" ] && [ $SINCE -ge "$STALL" ]; then
    if [ $REPEAT -ge 2 ]; then err E10 "same checks failing for $((REPEAT+1)) iterations: $(grep '^FAIL' "$L/last-check.txt" | head -3 | tr '\n' ';')" "stuck: read iterations/*.log, change approach in PLAN.md or ask the user"
    else err E11 "stalled: no new check passing in $STALL iterations" "re-plan (split items) or ask the user"; fi
    status STALLED "$i" "$P" "$T" "$BEST" "no progress in $STALL iterations"; exit 3
  fi
  [ $ONCE -eq 1 ] && { status RUNNING "$i" "$P" "$T" "$BEST" "--once"; exit 0; }
done
if [ "$T" -gt 0 ] && [ "$P" -eq "$T" ]; then echo "== DONE on the last iteration"; status DONE "$MAX" "$P" "$T" "$BEST" "all checks pass"; exit 0; fi
err E12 "max iterations ($MAX) reached at checks $P/$T" "report what is left; raise --max only if progress was steady"
status MAX_ITERATIONS "$MAX" "$P" "$T" "$BEST" "max iterations"; exit 4
