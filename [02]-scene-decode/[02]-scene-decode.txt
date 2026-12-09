# [02] Scene Decode

> Decode any visual reference meant to feed a game: concept art, key art, film stills, photos, illustrations, architecture, game screenshots. Say what's in it, what people miss, why it feels the way it does, and how to rebuild it as a game asset, level, or sequence. Outputs decode.md plus style.json for a builder agent or [03] style-fusion.

Everything you claim must be tied to evidence in the image. A decode full of adjectives like "moody, cinematic, detailed" is worthless. "Value is 54% in the 2nd darkest band, one acid green accent at ~1.4% coverage, everything else desaturated" is a decode.

## When to use
- "Decode / break down / analyze this scene / screenshot / concept art"
- "What makes this look/feel like X?", "What am I missing in this ref?", "How do I get this style?"
- The user gives references (any medium) before building a game, level, prop, cinematic/sequence, or UI in that style.
- The ref does NOT need to be from a game. Concept art, a movie frame, a photo of a building, or a poster are all valid inputs. The job is to translate it into something buildable in a game.

## Do NOT use when
- The goal is not visual (e.g. a website's UX flow or copywriting). Use a UI or UX skill instead.
- The user wants the game built now. Decode first, then hand off with [03] style-fusion.
- The user wants an exact copy of a specific game's, film's, or artist's characters, logos, levels, or names. Decode the *principles* only (see Rules).

## Inputs you need
| Input | How to get it | Required |
|---|---|---|
| 1-6 reference images | User attachments or paths. Copy them into `decodes/<slug>/refs/` | yes |
| What the user is making and where the ref will be used (level, prop, cinematic/sequence, menu, key art) | Ask ONE question if unknown. It changes what matters | strongly recommended |
| Target engine (Unity / Unreal / Godot / Three.js / Blender) | User. Default: engine-agnostic recipe plus Unity and Unreal notes | no |
| Source (game, film, artist, studio) | User, or read it from watermarks/logos in the image | no (verify it) |

## Output (all inside this skill folder)
```
[02]-scene-decode/decodes/<slug>/
  refs/ref-N-<short>.jpg        copies of the inputs, renamed
  analysis-refN/                helper output (grid crops, value, squint, edges, palette.png, report.json)
  decode.md                     the decode (format in step 9)
  style.json                    machine-readable style tokens (format in step 10)
```
`<slug>` = lowercase-hyphen name, e.g. `marathon-casestudy`.

## Procedure

### 1. Ingest and classify every image (do not skip)
For each image, write one line: `ref-N | WxH | type | source (evidence)`.
Get the size with `sips -g pixelWidth -g pixelHeight <file>` (macOS) or the helper output.
**Type** decides what is achievable. Pick one:
- `concept-paint` (painted: brush texture, loose edges, impossible lighting)
- `concept-render` (offline 3D render: perfect AO, no HUD, studio framing)
- `key-art`, `board` (several panels/turnarounds on one sheet), `illustration`
- `film-still` / `photo` (real optics: lens blur, grain, real light; physically "true")
- `in-game` (real-time: HUD, aliasing, LOD pop, screen-space effects visible)
- `ui`, `graphic` (posters, typography, packaging; decode it as a graphic and motif system)
A `board` needs a `--crop` per panel in step 3. Ortho and turnaround panels are gold for shape: decode them separately.

### 2. Verify the source (do not skip)
Read every watermark, logo, and caption in the corners. If it conflicts with what the user said, say so plainly. *Example: a user sent two images "from Marathon". One was signed "STAR ATLAS / Armstrong Tier 0 / Marcel VV 2023". That is a different IP and a different style family, so it must be decoded separately.* Never merge styles from different sources without flagging it.

### 3. Run the measurement helper on each image (or panel)
```
python3 assets/analyze.py decodes/<slug>/refs/ref-1-x.jpg decodes/<slug>/analysis-ref1 [--crop x0,y0,x1,y1] [--k 10]
```
- No pillow/numpy: `python3 -m venv /tmp/sdv && /tmp/sdv/bin/pip install pillow numpy`, then use `/tmp/sdv/bin/python`.
- Board images: crop to the hero panel. Otherwise the board's grey background pollutes every number.
- The helper also prints an **accent pass** because k-means averages away small saturated colors. The neon green in the case study did not show up until this pass ran.

### 4. LOOK at the evidence (visual layer, mandatory)
Open these with your image viewer/Read tool, in this order, and take notes:
1. `squint.png`: what reads in 1 second? Where is the focal mass? (= composition)
2. `value-5.png`: how many value groups? Is the subject separated from the background by value or only by color?
3. `palette.png`: do the colors match what you see? If an obvious color is missing, eyedrop it:
   `/tmp/sdv/bin/python -c "from PIL import Image;print('#%02x%02x%02x'%Image.open('F').convert('RGB').getpixel((X,Y)))"`
4. `grid/*.png`: **every cell**. Most of "what you'd miss" lives here: decals, tiny ships, railings, figures, numbering, cable runs. Start with `busiest_cell` from report.json.
5. `edges.png`: where the detail is dense and where the surfaces are calm. Note the ratio.
If you cannot view images, print E06 and stop. Never decode from numbers alone.

### 5. Decode the layers (fixed order A-M, every layer)
For each layer write 2-6 bullets (M may be 1-3 if the user only wants the look), and tag **each** bullet `[seen]`, `[measured]` (from report.json), or `[inferred]`.
| # | Layer | Must answer with specifics |
|---|---|---|
| A | First read (1 sec) | Focal point, silhouette, what the eye hits 1st/2nd/3rd |
| B | Camera and composition | Angle (top-down/iso/3-4 high/eye level), est. FOV (tele <35°, normal 40-60°, wide >70°), horizon position, framing rule, negative space % |
| C | Shape language | Primitives (cylinders, slabs, rings), big:medium:small detail ratio (e.g. 70:20:10), bevel size, symmetry, repetition |
| D | Color | Palette hex with roles and coverage, accent rule ("1 hue, <3%"), saturation strategy, warm/cool split |
| E | Value and light | Key (high/mid/low), band histogram, key light direction (clock position), shadow softness, bounce, AO strength |
| F | Atmosphere | Fog/haze density, aerial perspective, sky, particles, weather |
| G | Materials | Per material: base color, roughness (0-1 guess), metal y/n, wear type, panel/trim layout |
| H | Graphic layer | Typography (stencil/grotesk/mono), decals, ID codes, hazard stripes, icons, where they sit. These carry a lot of the "brand feel" |
| I | Scale cues | Humans, railings (~1.1 m), doors (~2 m), vehicles. Estimate object size in meters |
| J | Render technique | PBR vs stylized/toon, outlines, flat shading, post (bloom, grain, CA, dithering, posterize, LUT) |
| K | Function and story | What the object does, how it is used, what the world implies |
| M | Game translation | How this becomes playable or watchable: as a level (spaces, paths, landmarks), prop, set piece, cinematic shot (camera move, duration, beats), or menu/key art. What must be cheated for real time |
| L | Feel | 3-5 feel words, **each with the mechanism that causes it** ("clinical: 70% near-white + one toxic accent") |

### 6. "What you might miss" list (the core value, mandatory, at least 8 items)
Format: `- [cell] <thing> -> why it matters / how to use it`
Hunt for: tiny scale objects, numbering and naming systems, repetition rhythms, edge treatments, a color that appears only once, figures and props that set scale, light sources not in frame, deliberate imperfections, things that break the style rule (they are usually the focal point), and what is *absent* (no HUD, no clutter, no fog).

### 7. Replication recipe (numbered, measurable)
Write it in build order. Every step needs a number or value.
1. **The 80% list**: the 3-5 moves that give most of the look. Put these first.
2. Blockout: primitives, proportions, scale in meters, camera (angle and FOV).
3. Materials: one line per material (hex, roughness, metal, wear).
4. Lighting: key light (direction, color hex, intensity relative to fill), sky/ambient, shadows.
5. Atmosphere and post: fog, bloom threshold, grain, LUT direction.
6. Graphic pass: decal list, font style, ID scheme.
7. Engine notes: concrete settings for the target engine, e.g. Unity URP "Volume: Tonemapping ACES, Bloom threshold 1.1" or Unreal "Exponential Height Fog density 0.02".
8. **Match check**: render the build from the ref's camera, put them side by side, and compare squint and value-5 versions of both.

### 8. Idea hooks (5-10)
Transferable ideas for the user's project, phrased as moves rather than copies: "Use a single toxic accent color as the gameplay-objective color", not "make the ARK-B tower".

### 9. Write `decode.md` in this exact skeleton
```
# Decode: <slug>
Refs: ref-N | WxH | type | source   (one line each, mismatches flagged)
## TL;DR (3 lines: what it is, why it works, the 80% list)
## A-M layers (tagged bullets)
## What you might miss (>=8)
## Replication recipe
## Idea hooks
## Confidence and gaps (what is [inferred], what a bigger/other image would settle)
```

### 10. Write `style.json` (for [03] style-fusion / builder agents)
One source = one token set. If refs come from 2+ sources, write `style.json` for the main one and `style-<source>.json` for each other source. Never average two styles into one palette.
```json
{"slug":"", "source":"", "camera":{"angle":"","fov_deg":0},
 "palette":[{"hex":"","role":"base|support|accent|shadow|highlight","coverage_pct":0}],
 "accent_rule":"", "value_key":"", "light":{"dir":"","color":"","softness":""},
 "materials":[{"name":"","hex":"","roughness":0,"metal":false,"wear":""}],
 "shape":{"primitives":[],"detail_ratio":"","bevel":""}, "graphic":{"type":"","decals":[]},
 "post":[], "feel":[{"word":"","mechanism":""}], "must_keep":[], "do_not_copy":[]}
```
Validate with `python3 -m json.tool style.json > /dev/null` (no output means valid).

## Acceptance checklist
- [ ] Every image is classified with type and verified source; mismatches are stated.
- [ ] Helper ran per image/panel; you opened squint, value-5, palette, and **all** grid cells.
- [ ] Layers A-M are filled, each bullet tagged [seen]/[measured]/[inferred].
- [ ] At least 8 "might miss" items, each with a grid cell.
- [ ] Recipe starts with the 80% list; every step has a number/value.
- [ ] `style.json` is valid JSON and `do_not_copy` lists the IP-specific elements.
- [ ] Files are in `decodes/<slug>/`, and nothing loose in the skills root.

## Rules
- Decode principles, never clone IP. Logos, names, characters, and exact designs go in `do_not_copy`.
- No unmeasured adjectives. Every feel word needs a mechanism.
- The ref does not need to be from a game. Whatever the medium, layer M must say what would need stylizing or cheating to work in real time (painted light, film lens effects, photo-real scale).
- Low resolution (helper prints E04): small details are `[inferred]`.
- Never merge refs from different sources into one style without saying so.

## ERRORS (print these exactly, then follow the fix)
Format: `[SKILL 02 scene-decode] Exxx <message> -> <what to do>`
| Code | Print | Fix |
|---|---|---|
| E01 | `[SKILL 02 scene-decode] E01 image not found: <path> -> check the path; ask the user to re-attach the image` | Ask once; stop if not provided. |
| E02 | `[SKILL 02 scene-decode] E02 cannot open image (<err>) -> convert it to PNG/JPG and retry` | `sips -s format png in.webp --out in.png` |
| E03 | `[SKILL 02 scene-decode] E03 pillow/numpy missing -> create /tmp/sdv venv and install them` | See step 3. If install fails, do the visual decode without numbers and tag all colors [seen]. |
| E04 | `[SKILL 02 scene-decode] E04 low resolution (WxH) -> small-detail claims must be tagged [inferred]` | Continue; list "bigger image" in the gaps section. |
| E05 | `[SKILL 02 scene-decode] E05 bad --crop for image WxH -> pass x0,y0,x1,y1 inside the image bounds` | Read the size, recompute the box. |
| E06 | `[SKILL 02 scene-decode] E06 cannot view images -> decode is not possible without seeing; stopping` | Tell the user. Do not write a decode from numbers alone. |
| E07 | `[SKILL 02 scene-decode] E07 source mismatch: ref-N is signed "<X>", user said "<Y>" -> decoding separately, confirm with user` | Keep going; flag it in the Refs line and the TL;DR. |
| E08 | `[SKILL 02 scene-decode] E08 user's project unknown -> idea hooks will be generic; ask what they are building` | Ask once; if no answer, write generic hooks and say so. |
| E09 | `[SKILL 02 scene-decode] E09 style.json invalid -> fix the JSON and re-run json.tool` | Do not hand off until it is valid. |
Stop rule: after 2 failed fixes for the same error, stop and report it to the user instead of guessing.

## Final report format
```
Decoded: <slug> (<N> refs)  -> decodes/<slug>/decode.md, style.json
Sources: <verified sources; mismatches>
The 80%: <3-5 moves>
Top 3 things you'd miss: <...>
Confidence gaps: <what is inferred / what better refs would settle>
Next: hand to [03] style-fusion with your ideas
```
