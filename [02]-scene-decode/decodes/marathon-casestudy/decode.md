# Decode: marathon-casestudy

Refs:
- ref-1 | 736x414 | board (5 panels + hero `concept-render`) | **Marathon, Bungie / West Studio** (logos in bottom bar). Hero panel analyzed with `--crop 323,37,736,360` (413x323, low res, E04).
- ref-2 | 1198x510 | concept-render | **NOT Marathon.** Signed "STAR ATLAS" and "ARMSTRONG TIER 0 - MARCEL VV 2023". E07 printed. Decoded separately below. It shares some principles but is a different IP and style family.

## TL;DR
- **Ref-1 (Marathon)**: a clean, off-white industrial platform sitting in a toxic, *graphic* sea. The realism is in the object; the environment is stylized almost like print or glitch art.
- **Why it works**: the subject is separated by **value** (bright object on a 54%-dark field) and branded by **one acid green** plus big stencil typography. Surfaces are kept nearly empty so the few graphics shout.
- **The 80%**: (1) near-white hull with soft AO; (2) one acid-green hue at <10% coverage on gameplay-important parts; (3) huge stencil IDs (`ARK-B`, `K3`) as the main surface detail; (4) a non-realistic, posterized/dithered environment texture; (5) a 3/4 high camera that reads the object like a map.

---
## Ref-1 Marathon: layers

**A. First read**
- [seen] 1st: white capsule tower, the brightest and tallest shape, upper-left of center. 2nd: neon-green basin. 3rd: `ARK-B` stencil on the hull side.
- [measured] Squint image: one light mass (object) on a dark mottled field. The silhouette reads as a "ring + tower".

**B. Camera and composition**
- [seen] 3/4 high angle, ~35-40° below horizontal. No horizon in frame.
- [inferred] Normal-to-tele FOV (~35-45°), with low perspective distortion on the ring.
- [seen] Object fills ~45% of the panel, placed center-right; the sea is negative space carrying texture.

**C. Shape language**
- [seen] Primitives: a torus/ring hull, a cylinder plus hemisphere tower, a square deck slab, and tube pipes. Everything has big rounded bevels (soft, toy-like, "consumer product" edges).
- [seen] Detail ratio is roughly 75:15:10 (big clean surfaces : pipes/rails : bolts/lamps). Very low greeble density compared to typical sci-fi.
- [seen] Ortho panels show near-perfect radial symmetry, broken deliberately by the pipe run and the deck extension.

**D. Color**
- [measured] Base field: `#384d52` (26.6%) dark teal-grey. Hull highlight: `#e3dbd0` warm off-white (3.7%).
- [measured] Accent pass: `#4aca40` acid green (1.4% of the panel, much more in the basin itself), `#c0a82a` mustard yellow (machinery arm, 3.6%).
- [seen] Secondary accents: an orange/tan rim band on the inner ring, a pink-red indicator light at the deck corner, and black/white hazard stripes.
- [measured] Saturation mean is 0.35, but only 14% of pixels are above 0.5. Saturation is *concentrated*, not spread around.

**E. Value and light**
- [measured] Mid-low key (mean 0.42). Bands dark→light: 2.6 / **54.0** / 23.2 / 16.7 / 3.4%. The sea sits almost entirely in one band.
- [seen] Diffuse, overcast-style key with soft shadows. Strong contact AO under the tower and pipes. No hard sun shadow.
- [inferred] The key is slightly from the upper-left (the hull is brighter on the left).

**F. Atmosphere**
- [seen] No fog and no haze. The environment is flat graphic texture instead of depth. This is a deliberate choice.

**G. Materials**
- Hull: `#e3dbd0`, roughness ~0.6, non-metal, painted, very light grime at the waterline [seen].
- Basin liquid: `#4aca40`, emissive-feeling, flat, no reflections [seen]. Reads as a glowing pigment, not water.
- Pipes: dark teal `#2b3f44`-ish, roughness ~0.4, slight metal [inferred].
- Machinery arm: mustard `#c0a82a`, painted metal [measured+seen].
- Deck: tan/orange planks or rubber matting [seen, low res].

**H. Graphic layer (big part of the feel)**
- [seen] Huge black stencil glyphs: `K3` on the tower, `ARK-B` on the hull, and a giant `FW` on the side-elevation panel.
- [seen] Type is a blocky, pixel-ish stencil (bitmap-like corners). This links to the "digital/glitch" environment.
- [seen] Side elevation: a jagged grey splash pattern painted across the hull like a camo/paint swipe.
- [seen] Board UI: black bar, small acid/yellow-green monospace text. The presentation style itself carries the brand.

**I. Scale cues**
- [seen] A human figure at the deck railing (top-right of the object). Railing ~1.1 m, so the platform is roughly 18-22 m across [inferred]. The tower is ~8-10 m tall.

**J. Render technique**
- [seen] Object: clean PBR-ish with soft GI and AO, close to a product render.
- [seen] Environment: posterized, dithered, noise-patch texture with pixel speckles (pink, blue, and yellow dots bottom-right). This is a deliberate **mixed-fidelity** look: realistic object, synthetic world.

**K. Function and story**
- [inferred] An extraction or ark-pod station harvesting a toxic biomass. The arm stirs or samples the basin, and the pipes carry the product to the tower. The ID codes imply a fleet (`ARK-A`, `ARK-B`...).

**L. Feel**
- *Clinical*: off-white rounded surfaces with almost no wear or greebles.
- *Toxic and alien*: a single acid-green hue against desaturated teal.
- *Designed, branded*: oversized stencil IDs and a hazard-stripe system, like corporate infrastructure.
- *Digital and uncanny*: the environment is rendered as posterized noise, not nature.

**M. Game translation**
- [inferred] *Level*: the ring is a natural arena. The deck is a spawn/extract point, the basin is the hazard/objective zone, and the tower is a landmark visible from far away.
- [inferred] *Sequence*: a 6-8 s establishing shot. Start top-down on the posterized sea (the abstract read), pull back and tilt to the 35° hero angle, and the stencil `ID` resolves last as the "title card".
- [inferred] *Real-time cheats*: the sea is a cheap unlit posterized shader instead of water simulation; the soft overcast AO needs baked lightmaps or GTAO; the stencils are decals, not geometry.

## Ref-1 What you might miss
- [B2 hero] The yellow arm is the *only* diagonal shape in a radial design. It creates motion and is the true focal hinge, so use diagonals sparingly to point at objectives.
- [B3 hero] A pink-red indicator lamp at the deck corner. It is a tiny warm complement to the green and prevents the image from feeling monochrome.
- [hero, deck] The human figure is black and silhouette-only, which makes it a pure scale device. Marathon-style scenes use people as *graphic marks*.
- [hero, sea] The sea has pink, blue, and yellow pixel speckles. This is a glitch/dither signature that ties the world to the UI language.
- [ortho side panel] `FW` is huge and the grey jagged swipe is visible only in the side view. Each face gets its own single graphic statement rather than many small decals.
- [bottom bar] The presentation chrome (black bar, mono text, acid accent) uses the same language as the asset. Build the HUD from the same tokens.
- [A2 hero] The tower's `K3` is cropped by the curvature. Type wraps around forms instead of floating flat, which helps the type read as physical.
- [absence] No fog, no particles, no visible light source, no clutter. The restraint *is* the style.
- [board top row] Three iso thumbnails at different rotations: the asset is designed to read from **any** angle with that same simple silhouette. Test your assets from 3 yaw angles.

## Ref-1 Replication recipe
**The 80% list first:**
1. Off-white rounded hull (`#e3dbd0`, roughness 0.6), bevel radius ≈ 8-12% of the part's thickness.
2. One acid accent (`#4aca40`, slightly emissive, 0.3-0.6 intensity) used only on gameplay-relevant parts, under 10% screen coverage.
3. Oversized black bitmap-stencil IDs (letter height ≈ 25-40% of the surface height), one statement per face.
4. A stylized environment: posterized or dithered noise texture instead of a realistic water shader.
5. A 3/4 high camera (35-40° pitch, ~40° FOV) for hero shots.

**Build steps:**
1. Blockout: torus ring Ø20 m, ~2.5 m tall; tower cylinder Ø3 m × 9 m with a hemisphere cap; deck slab 6×4 m; pipes Ø0.5 m. Add a 1.8 m human placeholder.
2. Materials: hull above; pipes `#2b3f44` r0.4 m0.3; arm `#c0a82a` r0.5; deck `#b07a45` r0.8; basin `#4aca40` unlit or emissive 0.5.
3. Lighting: overcast. Sky/ambient light dominant (≈70%), weak key from upper-left (≈30%), soft shadows (large source angle ~10-15°), and strong AO (SSAO/GTAO radius ~0.5-1 m).
4. Environment: a plane with a world-space noise texture → posterize to 4-6 steps → map to a teal/green/olive gradient → overlay a sparse random pixel mask (1-2%) in pink/blue/yellow. Disable reflections.
5. Post: tonemapping neutral/ACES, low bloom (threshold ~1.0 so only the basin glows), no grain or a very subtle one, no vignette.
6. Graphics: decals with a bitmap-stencil font (blocky corners), black at 90% opacity, a hazard stripe at 45°, black/white at a 1:1 ratio. IDs follow a scheme like `<WORD>-<LETTER>` or `<LETTER><DIGIT>`.
7. Unity URP: Volume → Tonemapping Neutral, Bloom threshold 1.0 intensity 0.3, SSAO intensity 1.5 radius 0.6; use Decal Projectors for the stencils. Unreal: Lumen GI, a SkyLight-dominant setup, Directional Light intensity ~3 lux at a 10° source angle, and Deferred Decals.
8. Match check: render from the ref's camera. Compare squint and value-5 against `analysis-ref1/`. The object must be the brightest mass, and the sea must sit in one value band.

---
## Ref-2 Star Atlas (separate source): short decode
- **A/B** [seen] Extreme high-angle aerial (~25-30° down), near-orthographic tele look. The station reads like a map diagram. The horizon is out of frame.
- **C** [seen] Ring plus inner disc plus a long runway arm: a "key" or "magnifier" silhouette. Dense medium greebles on the ring, saw-tooth antennae along the rim, and big flat decks.
- **D/E** [measured] Cool 80.8%, mid-key (0.55), no saturated accents (accent pass: none). The color comes from desaturated olive deck panels and beige/dark **checkerboard** panels.
- **F** [seen] Strong aerial perspective: a cloud/ocean layer far below and haze brightening toward the top-right (sun direction).
- **H** [seen] Giant `ARMSTRONG` and `T0` runway type, an olive chevron hazard band, and checker patterns as an identity system.
- **I** [seen] Tiny orange-red ships (A2, B1, B2, C2 crops) are the only warm color and they set the scale. The station must be kilometers across [inferred].
- **Might miss**: the ships are the warm complement, just as the pink lamp is in ref-1; the checker panels alternate in a non-uniform rhythm; the antennae rim gives a fine top silhouette; and haze reduces contrast with distance, which is the main depth cue.
- **Shared principle with Marathon**: super-graphic typography as both scale and identity, a restrained palette, and a single warm complement used tiny. **Different**: Star Atlas is realistic and atmospheric; Marathon is clean, with a stylized, synthetic environment.

## Idea hooks (generic: the user's project is not stated yet, E08)
1. Make the acid accent mean "objective/loot". The palette then becomes gameplay readability.
2. Give every structure a stencil ID from a scheme, so players navigate by callouts ("meet at ARK-B").
3. Mixed fidelity: realistic props and a posterized world. It is cheaper than realistic terrain and very distinctive.
4. Use tiny warm lights or ships as a scale and life layer on cool scenes.
5. Build the HUD from the same tokens as the world (mono type, black bars, one accent).
6. Use radial, symmetric landmarks with one diagonal element pointing at the objective.
7. Use a checker or hazard pattern as faction branding (the Star Atlas lesson).

## Confidence and gaps
- Ref-1 hero is only 413x323. Material roughness, deck material, and font details are [inferred]. A 1080p+ hero render or in-game capture would settle them.
- Both refs are concept renders, not in-game. Real-time Marathon may differ (HUD, post, motion). Add an in-game screenshot to decode the gameplay look.
- Ref-2 is from another IP. Keep it as a principles ref only.
