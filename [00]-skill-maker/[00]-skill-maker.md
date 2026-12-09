# [00] Skill Maker

> How to write a skill: a playbook that teaches another AI agent to do one task well, reliably, and verifiably.

A skill is a file an agent reads right before doing a task. The reader has NO context except the skill. If a step is vague, the agent guesses. Your job is to remove guessing.

## When to use
- User asks: "make a skill for X", "teach an agent to do X", "write a playbook/guide for X".
- You notice a task that gets repeated and keeps going wrong.

## Do NOT use when
- The user wants the task itself done (just do it).
- The task is a one-off with no reuse.

## Inputs you need
| Input | How to get it | Required |
|---|---|---|
| The task the skill teaches | User message; ask ONE question if unclear | yes |
| What "done and good" looks like | User, or infer and state it | yes |
| Whether the task is visual (UI, images, charts, layout) | Judge from the task | yes |
| Next free number | List the skills folder, take highest `[NN]` + 1 | yes |
| Real examples of the task done well/badly | User files, repo, past outputs | optional, best quality boost |

## File naming (strict)
- **Every skill is a folder**: `[NN]-short-name/`, created at the top of the skills directory. Inside:
  - `[NN]-short-name.md` AND `[NN]-short-name.txt` (the skill itself)
  - an **outputs folder named after what the skill produces** (plural noun: `illustrations/`, `reports/`, `screens/`; never `tests/`). Everything made while using/testing the skill goes there. Create it when first needed.
  - optional `assets/` for helper scripts/templates the skill references.
- Always run the skill with outputs going into its own outputs folder, never loose in the skills root. Scratch/temp work may live in /tmp.
- `NN` zero-padded (`00`, `01`, ... `10`). Next free number only. Never reuse or renumber.
- Name: 1-3 lowercase hyphenated words (`ui-reshape`, `api-debug`).
- The `.txt` is an identical copy of the `.md` (for tools that read plain text). Always create both. Update both on every edit.
- Add a row to the Index in `README.md` if one exists.
- **Installable**: `install.sh` finds skills by the folder pattern and uses the first line starting with `> ` as the description. Keep that one-line `> purpose` line right under the title. Put any helper files in `assets/` (only `.md`, `.txt`, and `assets/` get installed). Reference helpers by relative path (`assets/x.py`).

## Procedure

### 1. Pin down the task (before writing anything)
Write 3 lines for yourself:
1. **Trigger**: what words or situations should make an agent load this skill?
2. **Outcome**: what exists when the task is finished?
3. **Failure modes**: the 3 most likely ways an agent botches it.

If you cannot fill these in, ask the user one question. Do not invent.

### 2. Do or study the task first
A skill written from imagination is generic. Before writing:
- Look at real examples (files, repo, past results). Or perform the task yourself once.
- Note what actually went wrong or was non-obvious. Those notes are the valuable part of the skill.

### 3. Write the skill using the template below
Fill every section. Delete none. Write "n/a" only if truly not applicable.

### 4. Make every step concrete
Rewrite until each step passes this test: *could an agent follow it with zero judgment calls about what I meant?*

| Vague (bad) | Concrete (good) |
|---|---|
| "Make it look nicer" | "Use 8/16/24px spacing, one accent color, 12px radius" |
| "Check it works" | "Run `npm test`; all tests must pass; paste the failing output if not" |
| "Handle errors" | "If X fails print `E02 ...` and do Y" |
| "Take a screenshot" | "Screenshot at 390, 768, 1440px; save as `after-390.png` etc." |

Rules of thumb:
- Numbers, units, file names, exact commands. No adjectives without a measurement.
- One action per step. Numbered. Ordered.
- Explain WHY for non-obvious steps in a few words, so the agent can adapt.
- Put the most commonly missed step in bold or as "mandatory".

### 5. If the task is visual, add the visual layer (mandatory for visual skills)
Agents cannot judge visuals from code alone. The skill MUST force them to look. Include:
1. **SEE before**: render the thing, screenshot it (state sizes/viewports), save with named files.
2. **Audit checklist**: specific measurable properties (spacing scale, font sizes, contrast ratios, alignment, radius, states).
3. **Define the system first**: tokens/values to use, so choices are consistent.
4. **VERIFY after**: re-screenshot same settings, compare before/after, tick an acceptance checklist.
5. **Describe concretely**: show a bad vs good description ("looks better" vs "cards share 16px padding, heading 24px/600, one filled button").
6. **Visual errors**: cannot render, cannot screenshot, overflow, low contrast, clipped text, each with a code.
If rendering is impossible, the skill must tell the agent to say verification was NOT done, never to claim success.

### 6. Add errors that teach
Every skill gets an ERRORS table. Each error has a code, an exact printed message, and a fix.

Format (print exactly):
`[SKILL NN name] Exxx <short message> -> <what to do next>`

Good errors:
- State what went wrong AND the next action. Not just "failed".
- Cover: missing input (ask the user), tool unavailable, verification impossible, result broke something, checks failing.
- Be numbered `E01`, `E02`... stable, never renumbered.
- Include a stop rule: when to give up and tell the user instead of guessing.

### 7. Add acceptance checks and a report format
- **Acceptance checklist**: checkbox list, each item observable and yes/no.
- **Final report format**: short template the agent fills in: what changed, how verified, what was skipped. Honest reporting is required.

### 8. Test the skill (do not skip)
1. Re-read it as an agent with no context. Mark every place you would have to guess. Fix them.
2. Run the task by following ONLY the skill. Note where you deviated or got stuck. Fix the skill.
3. Check length: long enough to be unambiguous, short enough to be read fully. Cut filler, keep specifics. Over ~250 lines, split into two skills.
4. Confirm both `.md` and `.txt` exist and match.

## Template (copy this)
```
# [NN] Name

> One-line purpose.

## When to use
- Trigger phrases / situations

## Do NOT use when
- Situations that look similar but are not this

## Inputs you need
| Input | How to get it | Required |

## Procedure
### 1. ...
(numbered, concrete, one action per step; visual skills: SEE before -> audit -> system -> VERIFY after)

## Acceptance checklist
- [ ] observable yes/no items

## Rules
- Hard constraints, things never to do

## ERRORS (print these exactly, then follow the fix)
Format: `[SKILL NN name] Exxx <message> -> <what to do>`
| Code | Print | Fix |

## Final report format
(short fill-in template)
```

## Acceptance checklist (for the skill you wrote)
- [ ] Folder `[NN]-short-name/` containing both `.md` and `.txt` (identical); outputs are in its own product-named folder (e.g. `illustrations/`, not `tests/`).
- [ ] Number is the next free one; README index updated if present.
- [ ] Trigger, "do not use when", and inputs are stated.
- [ ] Every step is numbered, concrete, uses numbers/commands/names.
- [ ] Visual task: screenshots before AND after, named files, measurable audit, acceptance checks.
- [ ] ERRORS table present, printed format exact, each with a fix and a stop rule.
- [ ] Final report format present and requires honesty about what was not verified.
- [ ] You tested it by following only the skill.

## Rules
- One skill = one task. If it needs "and", split it.
- Never write guidance you have not seen work or reasoned through; no filler advice.
- Do not copy secrets, personal data, or private paths into skills.
- Do not make the skill depend on tools the agent may not have without an error + fallback.
- Edit both `.md` and `.txt` together, every time.

## ERRORS (print these exactly, then follow the fix)
Format: `[SKILL 00 skill-maker] Exxx <message> -> <what to do>`

| Code | Print | Fix |
|---|---|---|
| E01 | `[SKILL 00 skill-maker] E01 Task for the skill is unclear -> ask the user what task the agent should learn.` | Ask exactly one question, then continue. |
| E02 | `[SKILL 00 skill-maker] E02 Skills folder not found or number clash -> list the folder, use highest [NN]+1.` | Never overwrite an existing number. |
| E03 | `[SKILL 00 skill-maker] E03 Visual task but no visual verification section -> add SEE before / VERIFY after.` | Add step 5 content before finishing. |
| E04 | `[SKILL 00 skill-maker] E04 Vague step found: "<quote>" -> rewrite with numbers/commands/file names.` | Apply the vague vs concrete table. |
| E05 | `[SKILL 00 skill-maker] E05 Skill has no ERRORS table -> add one with codes, exact messages, fixes.` | Cover missing input, tool unavailable, verification impossible, broken result. |
| E06 | `[SKILL 00 skill-maker] E06 .md and .txt differ or one is missing -> recopy .md to .txt.` | `cp "[NN]-name.md" "[NN]-name.txt"` |
| E07 | `[SKILL 00 skill-maker] E07 Skill not tested -> follow it once as a context-free agent and fix gaps.` | Do step 8 before reporting done. |
| E08 | `[SKILL 00 skill-maker] E08 Skill exceeds ~250 lines or covers two tasks -> split into separate skills.` | Create the next numbers for the split parts. |

## Final report format
```
Skill created: [NN]-name (.md + .txt)
Teaches: <the task, one line>
Trigger: <when an agent should load it>
Visual layer: <yes/no, what screenshots/checks it forces>
Errors defined: <count>
Tested by: <how you followed it>
Not done / risks: <anything skipped, honestly>
```
