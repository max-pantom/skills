# Skills

Custom skills for AI agents. Each skill is a self-contained, step-by-step playbook.

Run every install command inside the project folder you want the skill in.

Installs straight from GitHub with npx (Node 16.7+). Nothing is published to npm.

## Skills

### [00] skill-maker
How to write a new skill that teaches an AI agent one task: structure, errors, visual checks, testing.
```bash
npx github:max-pantom/skills skill-maker
```

### [01] line-illustration
Detailed technical line-art SVGs: exploded isometric diagrams, blueprint product drawings, icon sets, panels, brand sheets.
```bash
npx github:max-pantom/skills line-illustration
```

### [02] scene-decode
Decode any visual ref (concept art, film still, photo, game shot) for a game or sequence: what you'd miss, the feel and why, measured palette/values, rebuild recipe. Then mix in your ideas and get a build brief for a builder agent.
```bash
npx github:max-pantom/skills scene-decode
```

### [03] match-loop
Loop build -> screenshot -> score against the ref -> fix the biggest gap, until the build matches the ref's look AND every one of your ideas is visibly in it. Measured scorecard (composition, value, palette, focal, detail, accent) plus a visual checklist. Stops on pass, stall, or round limit, and never fakes a match.
```bash
npx github:max-pantom/skills match-loop
```

### [04] task-loop
A better Ralph loop for any task: fresh agent every iteration, locked agent-proof checks decide "done" (command, visual-match via [03], or a judge agent), one plan item per iteration, stops on done / stalled / blocked / tampered / max rounds.
```bash
npx github:max-pantom/skills task-loop
```

## Install everything
```bash
npx github:max-pantom/skills
```
List what's available:
```bash
npx github:max-pantom/skills --list
```
Install several at once by number or name: `npx github:max-pantom/skills 01 02`.

### Options (add after `npx github:max-pantom/skills`)
| Option | What it does |
|---|---|
| `--global` | Install as Claude Code skills in `~/.claude/skills` (every project) |
| `--claude` | Only `.claude/skills/<name>/SKILL.md` |
| `--plain` | Only `skills/[NN]-name/` |
| `--dir <path>` | Install into another folder |
| `--ref <tag>` | Install a specific branch or tag |
| `--force` | Overwrite an existing install |

Example: `npx github:max-pantom/skills --global scene-decode`

Get updates: `npx github:max-pantom/skills --force <skill>`. npx caches GitHub packages; if you get an old version, run `rm -rf ~/.npm/_npx` first.

**What gets installed:** each skill's `.md`/`.txt` and its `assets/`, in two places by default: `./skills/[NN]-name/` for any agent, and `./.claude/skills/<name>/SKILL.md` so Claude Code picks it up automatically. For other agents (Codex, Cursor...), point them at `skills/[NN]-name/[NN]-name.md`. Example output folders (`illustrations/`, `decodes/`) are not installed.

No Node? Use the bash installer instead, with the same options: `curl -fsSL https://raw.githubusercontent.com/max-pantom/skills/main/install.sh | bash -s -- <skill>`

## Contributing a skill
Every skill is a folder:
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
