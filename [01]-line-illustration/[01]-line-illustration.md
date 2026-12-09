# [01] Line Illustration

> Draw detailed technical line-art illustrations as SVG: exploded isometric diagrams, blueprint-style product drawings, icon sets, instrument/UI panels, brand sheets. Thin strokes, flat colors, labeled like an engineering drawing.

## When to use
- User shares or describes: "technical illustration", "blueprint", "exploded view", "isometric", "line art", "wireframe product", "schematic", "spec sheet", "icon set in outline style".
- Target look: dark (#161616) or light-gray (#e5e5e5) background, monoline strokes, tiny accent color, leader-line labels, dimensions.

## Do NOT use when
- The user wants photoreal, painted, 3D-rendered, or filled-gradient art.
- The user wants a data chart (use a chart/dataviz approach instead).

## Inputs you need
| Input | How to get it | Required |
|---|---|---|
| Subject (what object/scene) | User message; ask ONE question if unclear | yes |
| Reference images | User attachments; LOOK at each one | strongly preferred |
| Output format/size | Default: SVG, 1080x1350 (portrait) or 1200x800 (landscape) | no |
| Theme | Dark (`#161616` bg, white lines) or light (`#e5e5e5` bg, `#1a1a1a` lines) | no, default dark |
| Accent color | One only: orange `#f26b21`, red `#ff4d5e`, blue `#5b8cff`, green `#2fd67b` | no |
| Output path | User; inside the skill folder: `[01]-line-illustration/illustrations/<name>.svg`; otherwise `./illustrations/<name>.svg` | no |

## Style: an example, not a law
The traits below are decoded from the user's references and are a **strong default and a floor for craft**, not a cage. If the user or the subject calls for a different or better look (other palette, heavier strokes, duotone fills, glow, hatching, blueprint-blue, paper texture), do that instead. Freedom has one condition: write a **Style Brief** first (step 1) and then hold your output to your own brief with the same rigor. Break the rules on purpose, never by accident. Whatever style you pick, keep: consistent stroke logic, clear hierarchy, dense purposeful detail, readable labels, balanced margins.

### Default style traits (use these unless your Style Brief says otherwise)
1. **Monoline**: all strokes one weight family. Main outline 1.5px, inner detail 1px, hairline/hidden 0.75-1px. Round joins and caps. NO fills on objects except tiny solid accents (dots, one highlighted part).
2. **Dark-on-dark depth**: lines are white at ~100% for outer silhouette, 40-60% opacity for hidden/back edges and secondary detail. Opacity, not thickness, creates hierarchy.
3. **Hidden edges are dashed** (`stroke-dasharray: 3 3`), seen through the translucent body (back corner of a box, internal ports, felt lining).
4. **Isometric (30°)** for objects: x and y axes at 30° from horizontal, z vertical. Never mix perspective and isometric.
5. **Exploded views**: parts pulled out along their own axis, joined to their home position by a long dashed line.
6. **Leader-line labels**: short sans-serif text (13-15px), a thin line (1px, 70%) with a small dot (r=2) touching the part, line has one elbow or runs straight at an angle, text sits beyond the end. Labels never cross each other.
7. **Dimensions**: text rotated along the edge direction (±30° or 90°), dashed extension lines, units (`374 mm`).
8. **One accent**: a single saturated color marks the one thing the viewer should notice (the orange belt, the red fader, the green playhead). 5% of the area at most.
9. **Detail density**: circles-in-circles (rings, screws with slot marks, knobs with tick marks), concentric radii, tiny ticks and rulers. Detail is what makes it look "engineered".
10. **Lots of negative space**: objects occupy ~60% of the canvas; consistent 48-64px outer margin.
11. **Typography**: geometric or neutral sans (Helvetica Neue / Inter / Campton-like), light weight, uppercase tiny section labels with a thin rule for sheets.

## Clean output (default, user preference)
- Background is flat `#161616` unless the user gives another color.
- **No title, product name, brand, headline, or state captions** ("Exploded", "Assembled", "A/B", scale notes, subtitles) anywhere in the artwork or in a `<title>` tag. No header/footer bars or rules.
- The only text allowed is part labels with leader lines and dimension values, and only when the view needs them. If the user asks for no text at all, remove those too.
- Nothing decorative that is not part of the drawing: no frames, borders, watermarks, legends.
- Before delivering, grep the SVG for stray text: `grep -o '<text[^>]*>[^<]*' file.svg`; every hit must be a part label or dimension.

## Procedure

### 1. SEE the references (mandatory)
1. Open every reference image. For each, write 3 bullets: bg color, stroke weight/opacity, what is the accent.
2. Decide the view: isometric exploded / flat orthographic / icon grid / panel UI / brand sheet.
3. Write the **Style Brief** (5 lines): palette (bg, line, accent), stroke weights, depth technique (opacity / dashes / fills / glow), type, and one sentence on what makes this illustration *distinct* (the signature idea). Default = the traits below. Deviating is allowed and encouraged if it makes the result better. The acceptance checklist is judged against this brief.
4. List the parts of the subject (8-20). Parts, not the whole. E.g. speaker: enclosure, felt lining, port, woofer, connector, feet, amplifier.

### 2. Plan on a grid before drawing
1. Canvas: set `viewBox` (e.g. `0 0 1080 1350`), margin 56px.
2. Pick an origin `(ox, oy)` near the object center. Pick scale `k` so the biggest object spans ~55-65% of the canvas width.
3. Write part dimensions in model units (mm-like numbers) in a Python dict. Real proportions matter more than pixel values.
4. Choose label side per part (left or right) and a label column x (e.g. x=70 and x=1010). Sort labels by y to avoid crossings.

### 3. Build from the helper (tested, copy as `iso.py` in a scratch dir, NOT in the output dir)
Draw in 3D coordinates; the helper projects to the screen. Remember: **draw back to front** so front edges sit on top (stroke only, so overlap is fine, but dashed hidden lines go first).

```python
import math, sys
C, S = math.cos(math.radians(30)), 0.5
def P(x, y, z=0, ox=400, oy=300, k=1.0):
    """3D point -> 2D screen point (isometric, y down)."""
    return (ox + (x - y) * C * k, oy + (x + y) * S * k - z * k)
def poly(pts, cls="edge", close=True):
    d = " ".join(f"{px:.1f},{py:.1f}" for px, py in pts)
    return f'<{"polygon" if close else "polyline"} points="{d}" class="{cls}"/>'
def box(x, y, z, w, d, h, **kw):
    """Cuboid at (x,y,z) size w(x) d(y) h(z). Hidden edges + 3 visible faces."""
    p = lambda a, b, c: P(x + a, y + b, z + c, **kw)
    top   = poly([p(0,0,h), p(w,0,h), p(w,d,h), p(0,d,h)])
    left  = poly([p(0,d,0), p(w,d,0), p(w,d,h), p(0,d,h)])
    right = poly([p(w,0,0), p(w,d,0), p(w,d,h), p(w,0,h)])
    hidden = [poly([p(0,0,0), p(0,0,h)], "hid", False),
              poly([p(0,0,0), p(w,0,0)], "hid", False),
              poly([p(0,0,0), p(0,d,0)], "hid", False)]
    return "\n".join(hidden + [top, left, right])
def label(pt, text, to, side="r"):
    (x1, y1), (x2, y2) = pt, to
    a = "start" if side == "r" else "end"
    return (f'<polyline points="{x1:.1f},{y1:.1f} {x2:.1f},{y2:.1f}" class="lead"/>'
            f'<circle cx="{x1:.1f}" cy="{y1:.1f}" r="2" class="dot"/>'
            f'<text x="{x2 + (6 if side=="r" else -6):.1f}" y="{y2 + 4:.1f}" '
            f'text-anchor="{a}" class="lbl">{text}</text>')
STYLE = """<style>
.edge{fill:none;stroke:#fff;stroke-width:1.5;stroke-linejoin:round;stroke-linecap:round}
.hid{fill:none;stroke:#fff;stroke-width:1;stroke-dasharray:3 3;opacity:.45}
.lead{fill:none;stroke:#fff;stroke-width:1;opacity:.7}.dot{fill:#fff}
.lbl{fill:#fff;font:14px 'Helvetica Neue',Arial,sans-serif}</style>"""
def svg(body, w=800, h=600, bg="#161616"):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">'
            f'{STYLE}<rect width="100%" height="100%" fill="{bg}"/>{body}</svg>')
if __name__ == "__main__":
    b = box(-80, -80, 0, 160, 160, 120)
    b += label(P(80, 0, 60), "Enclosure", (640, 220))
    open(sys.argv[1], "w").write(svg(b))
```
Run: `python3 -I iso.py out.svg`. For light theme swap `#fff` -> `#1a1a1a` and bg -> `#e5e5e5`.

Extend the helper as needed (keep the same projection):
- **Ellipse for a circle on a face**: a circle lying on the top face (xy plane) projects to an ellipse with rx = r*1.414*k*C... simplest: sample 48 points `P(cx + r*cos t, cy + r*sin t, z)` and emit a `polygon`/`path`. Do the same for circles on left/right faces (vary the two axes in that plane). Never use a plain `<circle>` for an isometric ring.
- **Concentric detail**: speaker cone = 4-6 rings with radii r, 0.85r, 0.6r, 0.3r, 0.12r; mounting bolts = 6-8 tiny rings on a bolt circle.
- **Cylinder**: two sampled ellipses (top, bottom) + two vertical tangent lines.
- **Exploded offset**: draw the part at `home + (dx,dy,dz)` along ONE axis, then dashed lines (class `hid`) from the part's corners to the home corners.
- **Dimension**: two dashed extension lines out from the edge, a line between, text with `transform="rotate(30 x y)"` (or -30 / 90) and units.
- **Accent**: add `.acc{stroke:#f26b21;stroke-width:3;fill:none}` to exactly ONE element.

### 4. Detail passes (do all, in order)
1. Silhouette of every part.
2. Hidden edges and internal volumes (dashed, 45% opacity).
3. Secondary features: ports, bolts, slots, ribs, feet, seams, bevels (1px, 60-80% opacity).
4. Exploded dashed guide lines.
5. Dimensions (2-3 are enough).
6. Labels with leader lines (every part named, text short: 1-3 words).
7. The one accent.
8. Optional frame: section rules with tiny uppercase labels (`LOGO`, `DEVICE`, `ICONS`, `COLORS`), 10px tracking +0.1em.

### 5. Variants (pick the one matching the reference)
- **Flat orthographic (turntable style)**: light bg, 2px `#1a1a1a` outlines, solid-black only for rubber feet/rollers, dashed rectangles for hidden slots, ONE orange 6px stroke highlight on the key mechanism. No labels needed.
- **Instrument/UI panel (tape-reel style)**: dark bg, thin white circles for reels, spokes at 3 angles, tick marks along a ruler, thin gray tape path between small circle nodes, tiny icon glyphs, red/blue/green thin tracks at bottom, monospace-ish numerals for the timer.
- **Icon set (isometric 3x3)**: each icon in an identical cell (e.g. 120x140), same angle, same stroke 1.2px, 1 simple shape + 1-2 detail elements, ~20% empty cell margin. Mix "object + small dashed connector to a tiny cube" for relations.
- **Brand sheet (Loupedeck style)**: stacked sections with 1px rules and uppercase micro labels: logo (large thin geometric letters), device drawing (rounded rectangle double outline, buttons as 6px-radius rectangles, knobs as circle+tick), typography specimen, signature icon, UI icons in 44px circles, color swatches with hex codes.

### 6. Render and LOOK (mandatory)
Render to PNG, then open the PNG and inspect it. Never claim success from the SVG code alone.
- macOS: `qlmanage -t -s N -o <outdir> file.svg` produces `file.svg.png`. **Pitfall:** it always makes a square N x N thumbnail scaled to the HEIGHT, so wide SVGs get cropped and enlarged. For non-square art render a copy with the viewBox padded to a square (1600x1000 canvas -> `viewBox="0 -300 1600 1600"`), then crop back with `sips -c H W file.png`. It also renders only frame 0 of any animation.
- Else: `rsvg-convert -w 1600 file.svg -o file.png`, or `npx playwright screenshot`, or the preview/browser tool.
Compare against the reference side by side and fill the acceptance checklist.

## Geometry recipes (needed for any real detail)
- **Circle on a face** (`circ(center3, r, plane, n=96)`): sample `n` points using the two in-plane unit axes (plane "xy" = top, "xz" and "yz" = side faces), project each with `P()`, emit a polygon. Use n >= 96 or rings look faceted.
- **Cylinder along an axis**: two sampled rings + two tangent lines. Tangents = the ring points with extreme screen coordinate along the normal of the axis' screen direction (x axis screen dir is (C, S), normal (-S, C); z axis is vertical, tangents are the leftmost/rightmost points). Back ring: the far half solid, near half dashed (split by the sign of dot(p - center, axisScreenDir)).
- **Hidden lines**: things seen through a translucent wall (interior brace, felt lining, back edges) use the dashed class at 45% opacity. A part that has left the enclosure switches to solid.
- **Occlusion in exploded views**: draw each exploded part's convex hull filled with the background color (fade its fill-opacity in only while exploded) BEFORE its strokes, so it hides what is behind it. Assembled state stays see-through.
- **Painter order (exploded)**: parts moving toward -x/-y/-z (behind) first, then the main body and its guide lines, then parts moving +x/+y/+z, nearest last.
- **Iso offsets**: +x moves on screen by (C*k, 0.5*k), +y by (-C*k, 0.5*k), +z by (0, -k). A part pulled along +x off the front face drifts onto the body; choose offsets so its projected hull clears the silhouette.
- **Label placement**: compute anchors from exploded positions (home + offset). Use label columns at x = margin and x = W - margin; route leader as anchor -> elbow at column +/-28px -> horizontal. Sort each column by anchor y. Check every pair of leader segments for intersection in code (20 lines) and re-order or shift until none cross. Give hidden/interior parts a distinct anchor point. Keep dimension rows out of leader paths.
- **Canvas**: exploded landscape default 1600x1000 with ~270px label columns. The exploded bbox is ~2x the assembled one, so scale the assembled state up (~1.3x) so it does not look tiny.

## Long, organic, or aerodynamic shapes (aircraft, cars, bottles)
- **Yaw long objects.** Fixed 30 deg iso turns a 3:1 object into a sliver. Rotate the OBJECT about the vertical axis (15-30 deg) under the same isometric projection, never the projection. Render the assembled state at yaw 0, -15, -30 and keep the one where length and span both read. Record the yaw in the Style Brief. Parallel edges must stay parallel.
- **Work in object coordinates.** Map object -> world through one `Wd()` function; compute each axis' screen direction, its screen normal (for tangents) and the camera direction in object space. Never hard-code (C,S) in ring/cylinder code.
- **Lofted bodies** (fuselage, bottle): define cross-sections as superellipses (width, z_top, z_bottom, exponent) at stations along the axis; smooth profiles with a monotone cubic (pchip; numpy may be missing, write it). Silhouette = per-station extreme point along the normal of the projected axis, connected. Show a section ring arc only where view.normal > 0; the aft end ring is solid, the forward end ring is outer half solid / near half dashed. Draw stringers only at visible angles.
- **Flat/faceted parts** (wings, fins, boxes): keep faces with outward normals; a face is visible if n . (1,1,1) > 0 in world coords. Edge class: silhouette = full, between two visible faces = detail (thin), hidden = dashed. Build the occlusion hull from the transformed vertices (a hull built from untransformed coords is a common bug).
- **Nested parts** (cockpit tub, wing-root edges) go in an "inside" group: dashed when assembled, solid when exploded.
- **Chained explosions**: for parts that move in sequence (nose, then forward body) start the second guide at the neighbour's exploded position so guides do not overlap.
- **Fit by code**: derive `k` and the origin from the exploded bounding box (with margins), not by eye.
- **Dimension text rotation**: compute from the dimension's screen direction (atan2), flip if upside-down. "+-30/90 deg" only holds for an unyawed object.
- **Label balance**: aim for columns within +-2 labels of each other; for symmetric pairs anchor the label on the nearest-column instance.
- **Scaled states**: set `vector-effect: non-scaling-stroke` in stroke classes so scaling the assembled state does not thicken lines.
- **Debug helpers worth writing**: a per-part solo render and a 2x crop zoom. They find missing outlines and wrong shapes fastest.

## Animated variant (assembled <-> exploded, loops)
Use pure SVG (SMIL), one self-contained file, no JS.
1. Wrap each part's strokes in a `<g>` and animate `transform` with `<animateTransform type="translate" calcMode="spline" keyTimes="0;a0;a1;b0;b1;1" values="..." keySplines="...">`. One shared `dur` (e.g. 16s) and `repeatCount="indefinite"`.
2. Segments: hold = spline `0 0 1 1`; moving = `0.5 0 0.2 1` (ease in-out). Stagger parts by 0.01-0.04 of the cycle so they peel off one after another.
3. Guide lines: animate `x2`/`y2` with the part's keyTimes so they grow with it.
4. Labels, leaders, dimensions: animate `opacity` 0 -> 1 only after the explosion has settled, and back to 0 before reassembly starts. Keep labels OUTSIDE any group that scales/recenters.
5. Hull fills and dashed->solid switches use `calcMode="discrete"` (keyTimes count == values count).
6. Gotchas: SMIL overrides CSS only for properties set as presentation attributes, so put animated base values in attributes, not class rules. Chrome ignores `stroke-dasharray="none"`; use `100 0` for solid. Dash/opacity may be animated on a parent `<g>` and inherited if children don't set their own.
7. Verify (qlmanage shows frame 0 only): make frozen static copies of each state and render them; for motion, serve the file (`python3 -m http.server`; `file://` may be refused), open it in a browser/preview tool, call `svg.pauseAnimations(); svg.setCurrentTime(t)` at ~10 times across the loop and screenshot/read computed transforms and opacities. If you cannot see motion, say "motion not visually verified".

## Acceptance checklist (every item must be visibly true in the PNG)
- [ ] Clean: bg `#161616`, no title/name/state captions/header/footer; text grep shows only labels and dimensions.
- [ ] Output matches YOUR Style Brief (default: only strokes, one accent, flat bg, no gradients/fills). Any deviation from the default is listed in the brief.
- [ ] Projection is isometric (30 deg, optionally with a recorded object yaw): parallel edges are truly parallel; no skewed or wobbly shapes.
- [ ] Hidden edges are dashed and fainter; front edges full white.
- [ ] Circles on faces are ellipses that match the face plane.
- [ ] Every part has a label; leader lines don't cross; text isn't clipped or overlapping.
- [ ] At least 2 dimension callouts with units (for object illustrations).
- [ ] Detail density: each major part has 3+ secondary features (rings, bolts, ribs, ticks).
- [ ] Accent use is deliberate and matches the brief (default: exactly ONE accent element).
- [ ] Margins >= 48px on all sides; objects not cropped; balanced whitespace.
- [ ] Text is readable at 100% (>= 12px) and uses one sans family.
- [ ] Exploded state: parts occlude what is behind them (hull fill); guides touch the parts' tangents; no leader crossings (checked in code).
- [ ] Animated: both end states rendered and inspected; motion checked at several timestamps or declared unverified.
- [ ] SVG opens standalone (valid XML, `viewBox` set, no external fonts/images).

## Describing what you see (be concrete)
Bad: "Looks like the reference."
Good: "Isometric speaker at 62% of width; 1.5px white outline, 45% dashed back edges; woofer exploded 140 units along +x with 4 dashed guides; 7 labels in two columns (x=70 / x=1010) with no crossings; dimensions 354/374/274 mm rotated ±30°/90°; accent: none (reference has none)."

## Rules
- Output SVG (editable, scalable). Also export PNG if asked.
- Generate with code (Python/JS) so geometry is exact; do not hand-type hundreds of coordinates.
- Use `<text>` for labels with a system font stack; never rely on web fonts.
- Default: one accent color. Go beyond it only with a reason written in the Style Brief; never rainbow by accident.
- Keep scratch scripts and renders outside the deliverable folder; deliver the `.svg` (+ `.png` if requested).
- Do not trace or copy a reference pixel-for-pixel or reproduce its brand/logo; recreate the style with the user's subject.
- Keep each illustration consistent in stroke weights; do not mix 1px and 3px outlines on equal-rank parts.

## ERRORS (print these exactly, then follow the fix)
Format: `[SKILL 01 line-illustration] Exxx <message> -> <what to do>`

| Code | Print | Fix |
|---|---|---|
| E01 | `[SKILL 01 line-illustration] E01 Subject not specified -> ask the user what to illustrate.` | Ask exactly one question, then continue. |
| E02 | `[SKILL 01 line-illustration] E02 Reference image missing or unreadable -> continuing from the style spec only.` | State it in the report; use the style section; do not pretend you saw it. |
| E03 | `[SKILL 01 line-illustration] E03 Cannot render SVG to PNG -> no renderer available; verification NOT done.` | Try qlmanage (square-pad the viewBox, see step 6), rsvg-convert, Playwright, preview tool. If all fail, deliver the SVG and say it was not visually verified. |
| E04 | `[SKILL 01 line-illustration] E04 Geometry looks skewed (non-30° or non-parallel edges) -> recheck projection and axis order.` | Use only `P()` for projection; never hand-place isometric points. |
| E05 | `[SKILL 01 line-illustration] E05 Labels overlap or cross -> reassign sides/columns and sort by y.` | Move the label column, add elbows, shorten text. |
| E06 | `[SKILL 01 line-illustration] E06 Too sparse (fewer than 3 secondary details per major part) -> add rings, bolts, ribs, ticks.` | Run detail pass 3 again. |
| E07 | `[SKILL 01 line-illustration] E07 Output breaks its own Style Brief (or no brief written) -> write/update the brief, then fix the drawing or the brief.` | Brief and drawing must agree. |
| E08 | `[SKILL 01 line-illustration] E08 SVG invalid or external asset referenced -> inline everything, fix XML.` | Validate with `python3 -c "import xml.dom.minidom,sys;xml.dom.minidom.parse(sys.argv[1])" file.svg`. |
| E09 | `[SKILL 01 line-illustration] E09 Output cropped or margin < 48px -> adjust viewBox, origin, or scale k.` | Recompute `k` from the object's projected bounding box. |

Stop rule: after 3 failed render-fix cycles on the same error, stop, show the PNG and the error to the user, and ask.

## Final report format
```
Illustration done: <name>.svg (+ .png)
View/variant: <isometric exploded | orthographic | icon set | panel | brand sheet>
Parts drawn: <count>, labels: <count>, dimensions: <count>, accent: <what/none>
Visual: <3-5 concrete bullets as in "Describing what you see">
Verified: rendered to PNG at <size>, compared to reference, checklist <n>/15 passed
Not done / risks: <anything skipped, honestly>
```
