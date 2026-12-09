# [03] Style Fusion

> Merge a reference decode (from [02] scene-decode) with the user's own ideas into a **build brief**: a self-contained instruction file that a builder agent follows to make the game scene, prop, or level. It should match the ref's look and feel 1:1, include the user's touches, and copy none of the ref's IP.

## When to use
- After a [02] decode exists, and the user says "here are my ideas", "mix this with...", "make a brief", "hand this to the builder".
- The user wants an agent to build something "in the style of the ref, plus my twist".

## Do NOT use when
- No decode exists yet. Run [02] scene-decode first (E01).
- The user wants a straight clone of the source game. Refuse the clone part and offer a principles-based brief.

## Inputs you need
| Input | How to get it | Required |
|---|---|---|
| `decodes/<slug>/decode.md` and `style.json` | From [02] | yes |
| User ideas (theme, mechanics, changes, mood) | User message. Ask up to 3 questions if thin (step 1) | yes |
| What to build (scene / prop / level / UI / full game slice) | User | yes |
| Engine and target (Unity / Unreal / Godot / Three.js, PC / mobile) | User; default Three.js for quick web prototypes | yes |
| Performance budget (fps, triangles, draw calls) | User; default 60 fps, mid-range GPU | no |

## Output
`[03]-style-fusion/briefs/<slug>-<idea>/brief.md` plus `tokens.json` (the merged tokens), and the decode's ref images copied or linked for the builder to compare against.

## Procedure

### 1. Capture the user's ideas as a numbered list
Write each idea as one line: `U1 ...`, `U2 ...`. If you have fewer than 3 concrete ideas, ask (at most 3 questions, in one message):
1. What is the player doing here (core verb)?
2. What should feel *different* from the ref (mood, color, era, faction)?
3. What must the player notice first?

### 2. Map every idea against the decode (the fusion table, mandatory)
For each `U#`, pick exactly one action and give the reason:
| Action | Meaning |
|---|---|
| KEEP-REF | Ref token stays; the idea does not touch it |
| LAYER | Idea added on top without breaking a `must_keep` rule |
| SWAP | Idea replaces a ref token (say which, e.g. accent `#4aca40` → `#ff4fd8`) |
| CONFLICT | Idea breaks a `must_keep`. Propose 2 resolutions and let the user pick |
Example: `U2 "make it underwater" | SWAP | atmosphere: "no fog" → exp fog density 0.04, teal #0d3b40 | breaks nothing; value separation kept by keeping the hull brightest`.

### 3. Run the feel test (do not skip)
For each `feel` entry in style.json, ask: does the fused design still produce this mechanism? If not, mark it `CHANGED` deliberately or fix the design. Write the resulting feel list (3-5 words + mechanisms). The user's touches should show up here as new mechanisms.

### 4. Write `tokens.json`
Copy `style.json`, apply the SWAP/LAYER rows, and add `"changes": [{"id":"U2","field":"...","from":"...","to":"..."}]`. Validate it with `python3 -m json.tool tokens.json > /dev/null`.

### 5. Strip IP (mandatory)
Everything in `do_not_copy` must be replaced with an original equivalent (new names, ID scheme, logos, silhouettes). List the replacements in the brief: `ARK-B → <original scheme, e.g. SILO-04>`. Logos, names, characters, and exact designs from the source never reach the builder.

### 6. Write `brief.md` in this exact skeleton
The builder reads ONLY this file, so it must be self-contained.
```
# Build brief: <title>
## Goal (2 lines: what to build, in which engine, for what player moment)
## Look target
- Refs: <paths>  (style principles only; do not copy names/logos/designs)
- The 80% (from decode, after fusion): 1..5
- Feel: word -> mechanism (3-5)
## User touches (U1..Un, what each changes, where it must be visible)
## Tokens (palette with roles and hex, materials table, light, camera, post), or "see tokens.json" plus the 5 most important values inline
## Build steps (numbered, in order; each with values + a check)
  1. Blockout (sizes in m, camera pitch/FOV) -> check: screenshot hero cam, silhouette reads at 25% size
  2. Materials -> check: ...
  3. Lighting -> check: value-5 grouping matches ref
  4. Atmosphere/post -> check: ...
  5. Graphics/decals (original ID scheme) -> check: ...
  6. User touches pass -> check: each U# visible in hero shot
## Visual verification loop (mandatory)
  - Screenshot hero cam at 1920x1080 -> save shots/<step>-hero.png
  - Run: python3 <skills>/[02]-scene-decode/assets/analyze.py shots/final-hero.png shots/analysis
  - Compare to ref analysis: value key, band histogram within ±10 pts, accent coverage within rule, brightest mass = subject
  - Put ref and build side by side; list 3 differences; fix or justify each
## Acceptance checklist (yes/no items)
## Do NOT
## Errors the builder must print (copy the builder ERRORS block below)
## Report back format
```

### 7. Make every build step testable
Every step ends with `-> check:` and an observable condition (a screenshot exists, a number is in range, an element is visible). "Make it look good" is never a check.

### 8. Self-test the brief
Read it as a builder with no context, and mark every place you would have to guess. Fix those. Check that every `U#` appears in at least one build step and one acceptance item.

## Builder ERRORS block (paste into every brief)
```
[BUILD <slug>] B01 ref image missing at <path> -> ask for it; do not build from memory
[BUILD <slug>] B02 cannot render or screenshot -> build anyway, but report "visual verification NOT done"
[BUILD <slug>] B03 value check failed (subject not brightest / bands off >10 pts) -> adjust light or albedo, re-shoot
[BUILD <slug>] B04 accent over budget (<coverage>% > rule) -> remove accent from non-gameplay parts
[BUILD <slug>] B05 user touch U# not visible in hero shot -> move/scale it until visible, re-shoot
[BUILD <slug>] B06 perf over budget (<fps> fps) -> cut detail in order: decals, small props, shadows casters, post
[BUILD <slug>] B07 brief is ambiguous at step N: "<quote>" -> pick the option closest to the ref, note it in the report
```

## Acceptance checklist
- [ ] A decode and style.json were read; the fusion table covers every U#.
- [ ] Every CONFLICT has 2 options and a user decision (or is marked pending).
- [ ] The feel list is updated, with mechanisms.
- [ ] `tokens.json` is valid and lists `changes`.
- [ ] No `do_not_copy` item appears in the brief; original replacements are listed.
- [ ] Every build step has values and a `-> check:`.
- [ ] The brief includes the visual verification loop and the builder ERRORS block.
- [ ] Files are in `briefs/<slug>-<idea>/`.

## Rules
- The ref's look is matched through *principles and tokens*, never copied assets or names.
- Never silently drop a user idea. If it's cut, the fusion table says why.
- Never silently break a `must_keep`. That is a CONFLICT, and the user decides.
- The brief must be usable by an agent that never saw the conversation.

## ERRORS (print these exactly, then follow the fix)
Format: `[SKILL 03 style-fusion] Exxx <message> -> <what to do>`
| Code | Print | Fix |
|---|---|---|
| E01 | `[SKILL 03 style-fusion] E01 no decode found for <slug> -> run [02] scene-decode first` | Stop until a decode exists. |
| E02 | `[SKILL 03 style-fusion] E02 user ideas too thin (<n> ideas) -> asking up to 3 questions` | Step 1 questions. |
| E03 | `[SKILL 03 style-fusion] E03 conflict: U# breaks must_keep "<rule>" -> offering 2 options` | Wait for the user's pick, or mark it pending and proceed with the option that keeps the rule. |
| E04 | `[SKILL 03 style-fusion] E04 IP leak: "<item>" in brief -> replace with original equivalent` | Re-run step 5. |
| E05 | `[SKILL 03 style-fusion] E05 engine/target unknown -> defaulting to Three.js web prototype` | Say so in the brief's Goal. |
| E06 | `[SKILL 03 style-fusion] E06 tokens.json invalid -> fix and re-validate` | Do not hand off until it is valid. |
| E07 | `[SKILL 03 style-fusion] E07 untestable step N -> add a -> check: with an observable condition` | Step 7. |
Stop rule: if the user's ideas contradict more than half of the `must_keep` rules, stop and ask whether they still want this ref as the base.

## Final report format
```
Brief: briefs/<slug>-<idea>/brief.md (+ tokens.json)
Ref kept: <the 80%>
User touches: U1..Un -> <action each>
Conflicts: <resolved / pending>
IP replaced: <list>
Hand to builder with: "Follow brief.md exactly; report with its Report back format."
```
