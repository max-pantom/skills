# Skills

Custom skills for AI agents. Each skill is a self-contained, step-by-step playbook.

Run every install command inside the project folder you want the skill in.

Two ways to install, same result:
- **npx** (needs Node 16.7+), straight from GitHub, nothing published to npm: `npx github:max-pantom/skills <skill>`
- **curl** (needs bash): `curl -fsSL https://raw.githubusercontent.com/max-pantom/skills/main/install.sh | bash -s -- <skill>`

## Skills

### [00] skill-maker
How to write a new skill that teaches an AI agent one task: structure, errors, visual checks, testing.
```bash
npx github:max-pantom/skills skill-maker
# or
curl -fsSL https://raw.githubusercontent.com/max-pantom/skills/main/install.sh | bash -s -- skill-maker
```

### [01] line-illustration
Detailed technical line-art SVGs: exploded isometric diagrams, blueprint product drawings, icon sets, panels, brand sheets.
```bash
npx github:max-pantom/skills line-illustration
# or
curl -fsSL https://raw.githubusercontent.com/max-pantom/skills/main/install.sh | bash -s -- line-illustration
```

### [02] scene-decode
Decode any visual ref (concept art, film still, photo, game shot) for a game or sequence: what you'd miss, the feel and why, measured palette/values, rebuild recipe. Then mix in your ideas and get a build brief for a builder agent.
```bash
npx github:max-pantom/skills scene-decode
# or
curl -fsSL https://raw.githubusercontent.com/max-pantom/skills/main/install.sh | bash -s -- scene-decode
```

## Install everything
```bash
npx github:max-pantom/skills
# or
curl -fsSL https://raw.githubusercontent.com/max-pantom/skills/main/install.sh | bash
```
List what's available:
```bash
npx github:max-pantom/skills --list
```
Install several at once by number or name: `npx github:max-pantom/skills 01 02`.

### Options (add after `npx github:max-pantom/skills` or `bash -s --`)
| Option | What it does |
|---|---|
| `--global` | Install as Claude Code skills in `~/.claude/skills` (every project) |
| `--claude` | Only `.claude/skills/<name>/SKILL.md` |
| `--plain` | Only `skills/[NN]-name/` |
| `--dir <path>` | Install into another folder |
| `--ref <tag>` | Install a specific branch or tag |
| `--force` | Overwrite an existing install |

Example: `npx github:max-pantom/skills --global scene-decode`

Get updates: re-run with `--force`. npx caches GitHub packages, so if you don't get the latest version, clear the cache with `npx clear-npx-cache` or run `npx --yes github:max-pantom/skills#main`.

**What gets installed:** each skill's `.md`/`.txt` and its `assets/`, in two places by default: `./skills/[NN]-name/` for any agent, and `./.claude/skills/<name>/SKILL.md` so Claude Code picks it up automatically. For other agents (Codex, Cursor...), point them at `skills/[NN]-name/[NN]-name.md`. Example output folders (`illustrations/`, `decodes/`) are not installed.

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
