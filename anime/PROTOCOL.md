# /anime: 2D anime studio protocol (Mode C)

Every `vb-anime-*` agent reads this file first. The owner rules in `SKILL.md` section 1 still apply in full (restate before building, never modify originals, preview before final, no paid audio or image generation without a yes, laptop safety, one heavy job at a time). Why this mode exists and which flaws it fixes: `anime/ANALYSIS.md`. The image prompt for the owner: `anime/MASTER_PROMPT.md`.

Status of this mode: built and self-tested on a **placeholder** character drawn by script (`scripts/anime/test_anime.py`). It has **not** been run on AI-generated art yet. Treat everything about real sheets as untested until the first real project is logged in `docs/TEST_REPORT.md`.

## 1. What is code and what is a human drawing
| Work | Who | Notes |
|---|---|---|
| Story, storyboard (e-conte) with seconds, layout notes, time sheet, colour sets, line and shadow style, checks, compositing | code and the `vb-anime-*` and film agents | data files, all rebuildable |
| Character model sheet, parts sheet, expressions, key backgrounds | **owner**, with any image tool they choose (ChatGPT or other) | the skill never generates images; it writes the prompt |
| Tracing masks to strokes, cut-out rig, blinks, few-shape lip sync, walk cycles on twos, bloom, grain, vignette | code | `scripts/anime/` |
| Key drawings that need acting (a turn, a run, a hit), in-betweens, smears | **human artist** (or owner-supplied images) | the cut-out rig only moves drawn parts; it cannot invent a new drawing |
Rule: if a shot needs a drawing that does not exist (a new angle, a new hand pose), it goes to `open_items.md` as "drawing needed", never faked.

## 2. Stages and gates (A1-A8; the EP stops and asks the owner at each)
| Gate | Needs approved | Owner agent | Unlocks |
|---|---|---|---|
| A1 Concept | brief: story, length, 2D-only or 2D figures on flat backgrounds, style | EP | script and e-conte |
| A2 Script and e-conte | screenplay (film agents) + `econte.md`: every shot with seconds, camera move, action, dialogue | `vb-anime-director` | image requests |
| A3 Art inputs | model sheet, parts sheet, expressions, walk poses, backgrounds supplied by the owner; `inputs_log.md` (tool, date, prompt, rights note) | owner; checked by `vb-anime-checker` | prep |
| A4 Prep and rig | `character_spec.json` confirmed (part boxes, pivots, attach points), prep report with no speckle warning | `vb-anime-tracer-td` | colour and time sheet |
| A5 Colour and style | `colour_sets.json`, `colour_script.md`, `style.json` | `vb-anime-colour-compositor` | animation |
| A6 Layout and time sheet | `layout.md` per shot, `timesheet_<shot>.json` valid | `vb-anime-director` | preview |
| A7 Animation preview | low-resolution frames, contact sheet, model and colour checks | `vb-anime-tracer-td` | composite |
| A8 Delivery | composited preview approved, checks green, owner says go for final | EP | final render |
Final render and any audio need the owner's explicit yes (rules 3 and 6b).

## 3. Pipeline in order (what actually runs)
1. **Inputs.** Owner follows `MASTER_PROMPT.md`, gets 5 separate images, saves them under `01_INPUTS/`, and fills `inputs_log.md`.
2. **Part spec.** Write `character_spec.json` from `templates/anime/character_spec.json`: for each part, the image (or `box` on a sheet), `pivot` (joint pixel in the part), `parent`, `attach` (same joint in the parent's image), `z`. Variants (`eyes`, `mouth`) list one drawing each. A human or agent confirms pivots by looking at the sheet; nothing is auto-segmented.
3. **Prep** (system Python, needs numpy and Pillow): `python -I scripts/anime/anime_prep.py character_spec.json PREPDIR style.json`. Per part: ink mask, one mask per flat colour, one cel-shadow mask per large colour (same light direction everywhere). Prints speckle; more than 2 percent means gradients or soft shading: ask for flat art again.
4. **Rig** (Blender): `gp_tools.build(spec, PREPDIR)`: Blender's built-in trace (`bpy.ops.grease_pencil.trace_image`) turns each mask into a filled Grease Pencil object, Smooth and Subdivide modifiers round it, colours come from the sheet, parts hang on joint empties.
5. **Time sheet:** `templates/anime/timesheet.json`; `timesheet.py check` validates it against the spec; `expand()` applies animating on twos (default), threes for held dialogue, ones only for fast action (say why).
6. **Animate:** `gp_tools.apply_timesheet` keys joint angles, root position and the eye/mouth drawing swaps, all CONSTANT interpolation (holds). `apply_colour_set` recolours for the scene's time of day.
7. **Composite and finish:** `composite_anime.setup` (bloom, optional fringe, grade, Standard view transform), render, then `post_grain.py` (grain on twos, vignette).
8. **Check:** `model_check.py palette | proportions | drift` and the time sheet validator; a contact sheet is looked at by a person.
Reference driver: `scripts/anime/anime_scene.py` (environment variables, no hard-coded paths).

## 4. Craft rules (each from studio practice; sources and labels in section 7)
- **On twos by default** (12 drawings a second), threes for slow or held shots (8 a second), ones only for fast action. Limited animation is a choice: long holds, a moving camera over still art, a mouth that moves alone.
- **Mouth:** three shapes (closed, half, open) driven by vowel openness per syllable; closed between words; no hold shorter than 2 frames. **Blink:** irregular gaps around 3.6 s, 3 frames closed. Add a nod, a glance or a breath so a speaking character is never frozen.
- **Walk:** cycle of 16 frames shown on twos, bob 0.01 m, arms opposite legs; feet must touch the ground line (see the collision rules for 3D). Turning needs a drawn view; without it the character slides.
- **Line:** one ink colour, steady weight from the sheet; do not mix line styles between characters and backgrounds in a shot.
- **Shadow:** a single flat shade tone (about 0.72 of the base) with one light direction per scene; no gradients.
- **Colour sets:** day, dusk, night (and any mood set), chosen per scene in `colour_script.md`; a character keeps the same palette inside a set.
- **Camera:** orthographic; pans and pushes move a background layer more slowly than the character layer (multiplane) rather than a 3D dolly.
- **Compositing:** bloom on highlights, grain and vignette, a gentle grade; Standard view transform so flat colours stay as drawn.
- **Impact frames, smears, speed lines:** drawn assets only (needs a human drawing); the time sheet can hold them for 1-2 frames.

## 5. Checks and thresholds
Prep speckle under 2 percent of fill pixels. Palette check on-palette share 0.90 or more on frames before the post pass (tolerance 38 for pure colours, wider after bloom). Proportion ratios inside the ranges in the spec. Drift between shots of one set at most 12 on the 0-255 mean. Time sheet validates with no problems. Self-test: `python -I scripts/anime/test_anime.py` must print `ANIME TEST PASSED` after any edit of the tools.

## 6. Limits (stated, not hidden)
- Tested only on a scripted placeholder: flat art, clean white background, dark neutral ink. AI sheets with anti-aliasing, gradients, textured fills, off-white backgrounds or different views will need cleanup; `anime_prep` reports speckle but does not repair.
- Hidden overlaps (what is behind an arm) must be drawn in the parts; nothing invents them.
- The rig rotates and swaps drawings. It cannot turn the character, squash and stretch, or deform a drawing.
- The built-in trace is coarse; modifiers round curves and soften sharp tips slightly. Eye whites inside an outline are kept as fills; a fill with a real hole shows the layer below.
- Lip sync uses the vowels of the text, not recorded audio. Audio alignment (Whisper) is not wired into /anime.
- Cel shadows are procedural crescents, not hand-drawn shadow shapes; hand-drawn shadow masks are not yet supported.
- Colour sets recolour per scene, not animated across a shot.
- Grease Pencil in Blender 5.3 only (the v3 API); older versions differ.

## 7. Glossary and source labels
`[V]` = checked on a web source on 2026-12-02. `[K]` = from general knowledge of studio practice, not verified; treat as a hint.
- **Genga (key animation) / douga (in-betweens)** [V]: senior animators draw the key poses; in-betweens follow once keys are approved. Source: https://animecorner.me/the-different-roles-of-animation-directors-in-anime and https://blog.sakugabooru.com/2017/06/22/sakuqa-anime-industry-and-production-questions-5/
- **Sakkan (animation director)** [V]: corrects key drawings and layouts for consistency; the chief animation director keeps a whole series uniform. Same sources.
- **E-conte (storyboard)** [V, partial]: carries dialogue, layout, camera and effects notes; details from one non-English source. https://sakuga.fandom.com/wiki/Layout_checks
- **On ones, twos, threes** [V]: 24, 12, 8 new drawings a second; anime mixes twos and threes and goes to ones for fast action. Source: https://animenewsnetwork.com/encyclopedia/lexicon.php?id=61 and https://www.idtech.com/blog/what-does-animating-on-ones-twos-and-threes-mean
- **Limited animation** [V]: reusing drawings, holds and layered movement to save cost; strongly associated with anime. https://en.wikipedia.org/wiki/Limited_animation
- **Layout (reiauto)** [V, partial]: the framed drawing of a shot checked by directors before animation.
- **Time sheet / X-sheet, iro-shitei (colour designation), shiage (ink and paint), satsuei (photography and compositing), haikei (backgrounds), settei (design sheets)** [K]: standard terms; not confirmed in this research round.
- **Multiplane, bloom, grain, impact frame, smear** [K].
