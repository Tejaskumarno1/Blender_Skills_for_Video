# Pipeline analysis: why /anime exists and what it fixes (2026-12-02)

Evidence base, stated so it can be checked: `SKILL.md` (router, owner rules, modes table), `film/PROTOCOL.md` (sections 1, 2, 5 gates, 21), `references/` headings of 03, 05, 08 and 09, `scripts/qa/README.md`, `docs/TEST_REPORT.md` sections 35-37 (the Ninth Cup film build), `scripts/` file list, and what broke while building the /anime tools. Not read in full: the long references 01, 02, 04, 06, 07, 10-16 (so no claim below is made about them).

## Flaws in the existing pipeline, and the fix in /anime
| # | Flaw | Evidence | Fix in /anime |
|---|---|---|---|
| 1 | No 2D mode. Every mode assumes 3D scenes, rigs or block puppets and a 3D camera. | `SKILL.md` modes table (Shorts, Film Studio, Content Studio); gate G4 "modelling", G5 "set design" in `film/PROTOCOL.md` section 5 | New Mode C with its own gates A1-A8 (`anime/PROTOCOL.md` section 2); Grease Pencil cut-out rig; orthographic camera |
| 2 | No stage for art the owner supplies, and no record of where it came from. | Gates G1-G8 have no input-art gate; no rights note anywhere in the film templates | Gate A3 and `inputs_log.md` (tool, date, prompt, rights note); `MASTER_PROMPT.md` with an acceptance checklist; the skill never generates images |
| 3 | No timing data. Animation is keyed in code per frame with no sheet a human can read or edit. | `puppet.py`/`actors.py` approach in the Ninth Cup test (TEST_REPORT section 35); `references/03` covers poses and rigs, not exposure sheets | Time sheet JSON (`templates/anime/timesheet.json`), validator and `expand()`; `vb-anime-director` owns it |
| 4 | No "animating on twos or threes"; 24 smooth frames always. | The Ninth Cup film was keyframed linear, 24 per second | `on` 1-4 in the sheet; every curve CONSTANT; twos default (`PROTOCOL.md` section 4); verified in `test_anime.py` |
| 5 | Faces only as a 3D "sticker" system tied to one character. | `references/05` headings: "The face system (Ep01 character)", "Building stickers for a NEW character"; film README: "no faces" | Swappable eye and mouth drawings in the spec, few-shape lip sync from text, irregular blinks (`timesheet.py`) |
| 6 | No off-model check. Consistency is by eye. | The collision problem (section 37 of the test report) was only seen in the render; nothing measured looks | `model_check.py` palette, proportions, drift; `vb-anime-checker` |
| 7 | No colour sets or colour script; one lighting per project. | Ninth Cup night shots were dark and fixed by raising lights by hand (TEST_REPORT section 35) | `colour_sets.json` (day, dusk, night), `colour_script.md`, `apply_colour_set` |
| 8 | No compositing look. Plain render, no finishing pass. | No compositor script in `scripts/`; the film README lists no post look | `composite_anime.py` (bloom, grade, Standard view transform) and `post_grain.py` (grain, vignette) |
| 9 | No statement of what code can do and what a human must draw. | None in `SKILL.md` or `film/PROTOCOL.md`; the owner asked whether Blender can do "hand-drawn" anime | The code/human table (`PROTOCOL.md` section 1) and the rule "drawing needed" goes to `open_items.md`, never faked |
| 10 | Scripts hard-coded to one project. | `scripts/qa/README.md`: `check_frames.py`, `qa_video.py`, `qa_jumps_words.py` hard-coded; Ninth Cup `assemble.py` and `render_final.py` have absolute `D:/` paths | All `scripts/anime/` tools take paths as arguments or environment variables |
| 11 | Tools were not self-tested; defects surfaced in a final render. | Collision system added after the owner saw bodies overlapping | `test_anime.py` plants checks (speckle, on-twos holds, invalid mouth drawing, night colour set, palette, proportions) and must print PASSED |
| 12 | Render and QA rules assume 3D (close Blender, resource guard, portrait QA scripts). | `references/08` heading "Why Blender must be closed while rendering"; `scripts/qa/README.md` | /anime previews are small and few; the same rules (preview first, final only on the owner's yes, one heavy job) are kept in `PROTOCOL.md` |

## Defects found while building the tools (now recorded so they are not repeated)
- Blender's bundled Python has no Pillow: image preparation must run in the system Python, and Blender only reads the prepared masks.
- Pillow 13's `ImageDraw.floodfill` did not fill; a border flood fill is implemented in `anime_prep.py`. White inside an outline (eye whites) must stay a fill, only border-connected white is background.
- A dark but coloured fill (navy hair) was classed as ink by a luminance threshold; ink is now "dark and near neutral".
- Grease Pencil strokes added with `add_strokes` did not render their fills; the traced objects do (holes in rings work). Parts are therefore built from trace objects, one per colour.
- The built-in trace returns coarse polygons (a circle came back as an octagon); Subdivide and Smooth modifiers fix the curves and slightly soften sharp tips.
- Blender 5.3 compositor: `scene.compositing_node_group`, a Group Output node and an "Image" interface socket replace `scene.node_tree` and the Composite node; node settings are input sockets.
- Filmic/AgX washes out flat colours; /anime uses the Standard view transform.

## What this analysis did not do
It did not review the long references line by line, did not test any AI-generated art (none was supplied), and did not test audio-driven lip sync. Real-art results will be logged in `docs/TEST_REPORT.md`.
