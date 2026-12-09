# [03] Match Loop

> Build, screenshot, score against the reference, fix the biggest gap, and repeat until the build matches the ref's look AND every user idea is visibly in it. It uses a measured scorecard plus a visual review, stops on pass, stall, or round limit, and never claims a match it did not see.

## When to use
- "Keep going until it matches the ref", "loop until it looks like this", "iterate on the scene until it's right".
- A decode exists from [02] scene-decode (ideally with a Part 2 brief) and something is being built: a scene, level, prop, shot, or UI.

## Do NOT use when
- There is no reference image. There is nothing to match. Use [02] first.
- The build cannot be rendered or screenshotted at all (E04). A loop without seeing is guessing.
- The user wants a single quick pass. Just build from the brief.

## Inputs you need
| Input | How to get it | Required |
|---|---|---|
| Ref image (+ the crop used in the decode) | `[02]-scene-decode/decodes/<slug>/refs/`, crop from its decode.md Refs line | yes |
| `tokens.json` from [02] Part 2 (has the user's ideas applied), else `style.json` | Same decode folder | yes |
| `brief.md` with the U# idea list | [02] Part 2. No brief = ideas list is empty, so say so (E11) | strongly recommended |
| The build (project path, engine) | User / current project | yes |
| A way to capture screenshots | See step 1 table | yes |
| Settings | Defaults: `max_rounds 10`, `checkpoints off` (on if the user wants to approve blockout and lighting), `fps_budget 60` | no |

## Output (one folder per match job)
```
[03]-match-loop/matches/<slug>/
  target.png                 the ref, cropped exactly like the decode
  camera.json                locked capture settings (never changes between rounds)
  checklist.md               visual checklist (ideas, details, feel), see step 3
  rounds/r00..rNN/           build.png, side-by-side.png, squint-side-by-side.png, value-diff.png, score.json, review.md
  rounds/log.csv             one line per round (scores, PASS, what changed)
  progress.png               every round stacked (compare.py strip)
  report.md                  final report
```
Helper: `assets/compare.py` (needs pillow + numpy; if missing: `python3 -m venv /tmp/sdv && /tmp/sdv/bin/pip install pillow numpy`).

## Procedure

### 1. Preflight: prove you can capture (do not skip)
Pick the capture method for the engine and take one test screenshot. If it fails twice, print E04 and stop.
| Engine | Capture (scripted, same every round) |
|---|---|
| Three.js / web | `node assets/capture-web.js <url> build.png W H` (Playwright; the page sets `window.DONE = true` after the frame renders) |
| Unity | Editor script: `ScreenCapture.CaptureScreenshot("build.png")` from a fixed camera; or `-batchmode -executeMethod` |
| Unreal | Console `HighResShot WxH` from a placed CineCamera, or Movie Render Queue single frame |
| Godot | `get_viewport().get_texture().get_image().save_png("build.png")` |
| Blender | `blender -b file.blend -o //build -F PNG -f 1` |
Freeze everything that changes the image: time = 0, fixed random seeds, animations paused, HUD/debug/gizmos hidden, same quality preset.

### 2. Lock the target
1. Save `target.png`: the ref with the decode's crop applied.
2. Capture size = the ref's aspect at 1080 px high (e.g. ref 413x323 -> 1381x1080). A different aspect prints E06.
3. **Calibrate the camera** (up to 5 test shots, not logged): start from style.json `camera.angle`/`fov_deg`, compare `squint-side-by-side.png` each time, and stop when the object's size and position match the ref's silhouette. In testing, the first guess was too far away and too steep, and the second was too close.
4. Write `camera.json` (position, target, FOV, resolution, quality preset). **Never change it during the loop.** If it turns out wrong later, fix it, note it, and re-score every round with the new camera.

### 3. Write `checklist.md` (what numbers cannot see)
The scorer measures shape, light, color, and detail amount. It cannot see whether the text is right or whether the user's ideas are present. Testing showed a blurry grey blob can score 94 on composition. So list, as yes/no items:
1. **Ideas**: every U# from the brief: `U2 underwater fog visible across the whole scene -> yes/no`.
2. **Details**: the top 8 items of the decode's "What you might miss" (original versions; no copied IP): `oversized stencil ID on hull side`, `tiny warm lamp at deck corner`, `human-scale figure at the rail`...
3. **Feel**: each feel word's mechanism from tokens.json: `clinical = clean off-white surfaces, almost no greebles`.
4. **Deliberate differences**: if a user idea changes something on purpose (fog, color swap), put it in tokens.json `"match": {"skip": [...], "thresholds": {...}, "reason": "U#..."}` so the scorer does not fight the idea.

### 4. Round 0: baseline
Capture the current build to `rounds/r00/build.png`, score it (step 5b), fill in review.md. This is the starting point.

### 5. The loop (repeat per round N = 01, 02, ...)
a. **Capture** with the locked camera -> `rounds/rNN/build.png`.
b. **Score**:
```
python3 assets/compare.py score target.png rounds/rNN/build.png rounds/rNN --tokens <tokens.json> --round N --log rounds/log.csv --note "<what you changed>"
```
c. **Look** (mandatory): open `side-by-side.png`, `squint-side-by-side.png`, `value-diff.png` (red = wrong brightness there). Write `review.md`:
```
Scores: <total, failing categories>
Checklist: <each item yes/no>  (any "no" = not done)
3 biggest visible differences (largest first): 1. ... 2. ... 3. ...
Change for next round: <ONE change, category, exact values>
```
d. **Choose one fix.** Take the scorer's `fix next` if any category fails; otherwise the first "no" in the checklist. Order: composition -> focal -> value -> palette -> accent -> detail -> checklist items. One change per round, so the score shows what worked.
e. **Apply it**, using the fix playbook below. You may try up to 3 variants of the same change (e.g. 3 yaw angles), scoring each to `/tmp`, and keep the best. Log only the kept one.
f. **Regression**: if the scorer prints E09, check whether the change had a bug (wrong color space, wrong axis). If it did, fix the bug and re-score as the same round. If the idea itself was wrong, revert it and try the next-best fix.
g. **Checkpoint** (only if `checkpoints on`): when composition+focal first pass (blockout) and when value first passes (lighting), show the user side-by-side.png and wait. A "no" adds their note to the checklist.

### 6. Independent judge (before declaring a match, and every 3 rounds)
The builder grades itself too generously. Give a **fresh agent** (no build context) only `side-by-side.png` and `checklist.md`, and ask: "Answer every checklist item yes/no from the image only. List the 3 biggest differences." If its answers disagree with yours, its answers win. With no subagent available, do it yourself in a separate pass that reads only those two files, and write `judge: self` in the report.

### 7. Stop rules (check after every round)
- **DONE**: scorer PASS + every checklist item yes + judge agrees + fps within budget. Then do one more capture to confirm it still passes (no flaky result).
- **Stalled** (scorer prints E08: 3 rounds, gain under 2 points): stop and report what is blocking and what you would try next. Ask the user.
- **Round limit** (`max_rounds`): stop with E10 and report the best round (highest total with the most checklist yes).
- **Perf**: measure fps every 3 rounds. Below budget = E12; fix that before anything else.

### 8. Finish
1. `python3 assets/compare.py strip rounds progress.png`
2. Write `report.md` (format below). If the best round is not the last, restore the best round's changes.

## Fix playbook (category -> what usually fixes it)
| Failing | Try, in order |
|---|---|
| composition | It includes the **background masses**, not only the object. Order: object placement/yaw/scale vs the target silhouette; correct brightness of big surfaces (a white hull blocked out in mid-grey can't match); background light/dark layout. Procedural backgrounds (noise, terrain) can't place masses where the ref has them, so paint a low-res light/dark mask from the ref's squint image and drive the background tones with it |
| focal | subject albedo/exposure up, surroundings down; move the brightest element; remove competing bright spots |
| value | overall exposure; albedo of the largest surfaces; ambient vs key ratio; fog density |
| palette | set material base colors to token hex. **The tonemapper and post shift hue**, so compare in the screenshot, not in material values (ACES desaturates and shifts; try Neutral) |
| accent | restrict accent/emissive to gameplay parts; bloom inflates coverage, so lower bloom before removing accents |
| detail low | decals, trims, small props in tiles where `value-diff` and edges differ; textures, not only geometry |
| detail high | remove greebles and noise from calm areas the ref keeps empty |
| everything too dark/light after a shader change | color space: custom shaders must output sRGB (Three.js `#include <colorspace_fragment>`) |
| checklist item | build exactly that item; check its size at hero-shot scale (too small to see = not there) |

**Blockout tip:** block out in greys at the *token colors' brightness*, not one neutral grey. Composition and value can then be judged from round 0.

## Acceptance checklist
- [ ] Capture works and is deterministic; camera.json is unchanged during the loop (or the change is noted and scoring restarted).
- [ ] Every round has build.png, score.json, review.md and a log.csv line with what changed.
- [ ] Exactly one change per round; regressions were reverted.
- [ ] The final round passes the scorer AND all checklist items AND the judge, OR the stop reason (E08/E10/E12) is reported honestly.
- [ ] Every user idea (U#) is a checklist item and is visible in the final side-by-side.
- [ ] progress.png and report.md exist.

## Rules
- Never declare a match from numbers alone, and never from memory of an earlier round.
- Never edit the target, the crop, or the thresholds to make a round pass. Deliberate differences go in tokens.json `match` with the U# reason.
- No copied IP: the checklist uses the original replacements from the brief.
- Keep every round's files; they are the evidence.
- If the scorer itself changes mid-job, re-score every round so the log stays comparable.

## ERRORS (print these exactly, then follow the fix)
Format: `[SKILL 03 match-loop] Exxx <message> -> <what to do>`
| Code | Print | Fix |
|---|---|---|
| E01 | `[SKILL 03 match-loop] E01 image not found: <path> -> check the path; the build screenshot must exist before scoring` | Re-run the capture. |
| E02 | `[SKILL 03 match-loop] E02 cannot open <file> -> save the screenshot as PNG and retry` | Fix the capture format. |
| E03 | `[SKILL 03 match-loop] E03 pillow/numpy missing -> create /tmp/sdv venv` | See the Output section. |
| E04 | `[SKILL 03 match-loop] E04 cannot capture the build -> loop impossible; stopping` | Report what failed. Never claim a match. |
| E05 | `[SKILL 03 match-loop] E05 bad --ref-crop -> use the same crop as the [02] decode` | Copy the crop from decode.md. |
| E06 | `[SKILL 03 match-loop] E06 aspect ratio differs -> screenshot the build at the ref aspect` | Fix camera.json resolution. |
| E07 | `[SKILL 03 match-loop] E07 tokens.json has no palette -> re-run [02] Part 2 step 13 or omit --tokens` | |
| E08 | `[SKILL 03 match-loop] E08 stalled: last 3 rounds gained <2 points -> stop, report the blocker, ask the user` | Printed by the scorer. |
| E09 | `[SKILL 03 match-loop] E09 regression: total dropped A -> B -> revert this round's change` | Printed by the scorer. |
| E10 | `[SKILL 03 match-loop] E10 round limit reached (N) -> stopping; reporting the best round` | Restore the best round. |
| E11 | `[SKILL 03 match-loop] E11 no brief/ideas list -> matching the ref only; user ideas are not checked` | Say it in the report; offer [02] Part 2. |
| E12 | `[SKILL 03 match-loop] E12 perf over budget (<fps> fps < <budget>) -> fix performance before the next look change` | Cut decals, small props, shadow casters, post, in that order. |
Stop rule: the same error twice in a row with no progress = stop and tell the user.

## Final report format
```
Match: <slug>  result: MATCH | STALLED | ROUND LIMIT | BLOCKED (<error>)
Rounds: <N>, best r<NN> total <score> (start r00 <score>)
Scores (best): composition _ value _ palette _ focal _ detail _ accent _
Ideas: U1 yes/no ... (judge: subagent | self)
Still different: <top 3 visible differences, honestly>
Evidence: matches/<slug>/progress.png, rounds/r<NN>/side-by-side.png
```
