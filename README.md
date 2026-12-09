# Skills

Custom skills for AI agents. Each skill is a self-contained, step-by-step playbook.

## Install into any project
Run inside the project folder:
```bash
# everything (raw folders in ./skills/ + Claude Code skills in ./.claude/skills/)
curl -fsSL https://raw.githubusercontent.com/max-pantom/skills/main/install.sh | bash

# pick skills by number or name
curl -fsSL https://raw.githubusercontent.com/max-pantom/skills/main/install.sh | bash -s -- 02 03
curl -fsSL https://raw.githubusercontent.com/max-pantom/skills/main/install.sh | bash -s -- scene-decode

# list what's available
curl -fsSL https://raw.githubusercontent.com/max-pantom/skills/main/install.sh | bash -s -- --list
```
Options: `--claude` (only `.claude/skills/<name>/SKILL.md`), `--plain` (only `skills/[NN]-name/`), `--global` (Claude Code skills in `~/.claude/skills`, for every project), `--dir <path>`, `--ref <tag>`, `--force` (overwrite).

What gets installed: the skill `.md`/`.txt` and its `assets/`. Output folders (`illustrations/`, `decodes/` ...) are examples and are not installed.
Other agents (Codex, Cursor, etc.): point them at `skills/[NN]-name/[NN]-name.md`.

## Layout (every skill is a folder)
```
[NN]-short-name/
  [NN]-short-name.md     the skill
  [NN]-short-name.txt    identical plain-text copy
  <products>/            outputs named for what the skill makes, e.g. illustrations/
  assets/                (optional) helper scripts/templates
```
- `NN` is zero-padded, next free number. Never reuse or renumber.
- Name is short, lowercase, hyphenated.
- Outputs always go in that skill's product-named folder (illustrations/, reports/ ...), never a `tests/` folder.

To write a new skill, read `[00]-skill-maker/[00]-skill-maker.md` first.

## Index
| # | Name | Purpose |
|---|---|---|
| 00 | skill-maker | How to write a skill that teaches an agent a task |
| 01 | line-illustration | Detailed technical line-art SVGs (isometric exploded views, panels, icon sets, brand sheets) |
| 02 | scene-decode | Decode any visual ref (concept art, film still, photo, game shot) for use in a game or sequence: what you'd miss, the feel and why, measured palette/value, rebuild recipe, style.json |
| 03 | style-fusion | Merge a [02] decode with your ideas into a self-contained build brief for a builder agent (no IP copying) |
