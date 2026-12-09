#!/usr/bin/env bash
# Install skills from github.com/max-pantom/skills into any project.
#
#   curl -fsSL https://raw.githubusercontent.com/max-pantom/skills/main/install.sh | bash -s -- [options] [skills...]
#
# skills:   all (default) | numbers (02 03) | names (scene-decode style-fusion)
# options:
#   --list              show available skills and exit
#   --dir <path>        project to install into (default: current directory)
#   --claude            only install as Claude Code skills (.claude/skills/<name>/SKILL.md)
#   --plain             only install the raw folders (skills/[NN]-name/)
#   --global            Claude Code skills into ~/.claude/skills (all projects)
#   --ref <branch|tag>  install from a branch or tag (default: main)
#   --force             overwrite existing installs
# Errors print as: [SKILLS INSTALL] Exx <message> -> <what to do>
set -euo pipefail

REPO="max-pantom/skills"
REF="main"; DIR="$PWD"; MODE="both"; GLOBAL=0; FORCE=0; LIST=0; WANT=()

err() { echo "[SKILLS INSTALL] $1 $2 -> $3" >&2; exit 1; }

while [ $# -gt 0 ]; do
  case "$1" in
    --list) LIST=1 ;;
    --dir) [ $# -ge 2 ] || err E01 "--dir needs a path" "pass --dir <project path>"; DIR="$2"; shift ;;
    --claude) MODE="claude" ;;
    --plain) MODE="plain" ;;
    --global) GLOBAL=1; MODE="claude" ;;
    --ref) [ $# -ge 2 ] || err E01 "--ref needs a value" "pass --ref main or a tag"; REF="$2"; shift ;;
    --force) FORCE=1 ;;
    -h|--help) sed -n '2,16p' "$0" 2>/dev/null || echo "see https://github.com/$REPO"; exit 0 ;;
    -*) err E01 "unknown option $1" "run with --help" ;;
    *) WANT+=("$1") ;;
  esac
  shift
done

command -v curl >/dev/null || err E02 "curl not found" "install curl and retry"
command -v tar  >/dev/null || err E02 "tar not found" "install tar and retry"
[ -d "$DIR" ] || err E03 "project dir not found: $DIR" "create it or pass the right --dir"

TMP="$(mktemp -d)"; trap 'rm -rf "$TMP"' EXIT
curl -fsSL "https://codeload.github.com/$REPO/tar.gz/$REF" -o "$TMP/src.tgz" \
  || err E04 "download failed for $REPO@$REF" "check your network and that the branch/tag exists"
tar -xzf "$TMP/src.tgz" -C "$TMP" || err E04 "archive is corrupt" "retry; if it repeats, use --ref with a tag"
SRC="$(find "$TMP" -mindepth 1 -maxdepth 1 -type d | head -1)"

# available skills = folders named [NN]-name that contain [NN]-name.md
AVAIL=()
for d in "$SRC"/\[*\]-*/; do
  b="$(basename "$d")"; [ -f "$d/$b.md" ] && AVAIL+=("$b")
done
[ ${#AVAIL[@]} -gt 0 ] || err E05 "no skills found in $REPO@$REF" "check the repo layout"

desc_of() { grep -m1 '^> ' "$1" | sed 's/^> //'; }

if [ $LIST -eq 1 ]; then
  for b in "${AVAIL[@]}"; do printf "%-26s %s\n" "$b" "$(desc_of "$SRC/$b/$b.md" | cut -c1-90)"; done
  exit 0
fi

# resolve the requested skills
SEL=()
if [ ${#WANT[@]} -eq 0 ] || [ "${WANT[0]}" = "all" ]; then SEL=("${AVAIL[@]}")
else
  for w in "${WANT[@]}"; do
    hit=""
    for b in "${AVAIL[@]}"; do
      num="${b:1:2}"; name="${b#*]-}"
      if [ "$w" = "$num" ] || [ "$w" = "$name" ] || [ "$w" = "$b" ]; then hit="$b"; fi
    done
    [ -n "$hit" ] || err E06 "unknown skill '$w'" "run with --list to see names and numbers"
    SEL+=("$hit")
  done
fi

# copy a skill folder without its outputs (only the .md/.txt and assets/)
copy_core() { # src dst
  mkdir -p "$2"
  cp "$1"/*.md "$1"/*.txt "$2"/ 2>/dev/null || true
  [ -d "$1/assets" ] && cp -R "$1/assets" "$2/"
  return 0
}

CLAUDE_ROOT="$DIR/.claude/skills"; [ $GLOBAL -eq 1 ] && CLAUDE_ROOT="$HOME/.claude/skills"
DONE=()
for b in "${SEL[@]}"; do
  name="${b#*]-}"; s="$SRC/$b"
  if [ "$MODE" != "claude" ]; then
    dst="$DIR/skills/$b"
    if [ -e "$dst" ] && [ $FORCE -eq 0 ]; then echo "[SKILLS INSTALL] E07 $dst exists -> skipped; re-run with --force to overwrite" >&2
    else rm -rf "$dst"; copy_core "$s" "$dst"; DONE+=("skills/$b"); fi
  fi
  if [ "$MODE" != "plain" ]; then
    dst="$CLAUDE_ROOT/$name"
    if [ -e "$dst" ] && [ $FORCE -eq 0 ]; then echo "[SKILLS INSTALL] E07 $dst exists -> skipped; re-run with --force to overwrite" >&2
    else
      rm -rf "$dst"; copy_core "$s" "$dst"
      d="$(desc_of "$s/$b.md" | sed 's/"/\\"/g')"
      { printf -- '---\nname: %s\ndescription: "%s"\n---\n\n' "$name" "$d"; cat "$s/$b.md"; } > "$dst/SKILL.md"
      DONE+=("${dst#$DIR/}")
    fi
  fi
done

[ ${#DONE[@]} -gt 0 ] || { echo "[SKILLS INSTALL] nothing installed (all skipped)"; exit 0; }
echo "Installed from $REPO@$REF:"
for x in "${DONE[@]}"; do echo "  $x"; done
command -v python3 >/dev/null && ! python3 -c "import PIL, numpy" 2>/dev/null && \
  echo "note: scene-decode's helper needs pillow + numpy (python3 -m pip install pillow numpy)"
exit 0
