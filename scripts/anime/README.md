# scripts/anime: the /anime tools (all take paths as arguments; no hard-coded folders)

| Script | Runs in | What it does |
|---|---|---|
| `anime_prep.py` | system Python (numpy + Pillow) | image or sheet crop -> ink mask, flat-colour masks, cel-shadow masks, report (speckle); `character_spec.json OUT [style.json]` prepares every part |
| `make_placeholder.py` | system Python | draws a PLACEHOLDER character as separate parts (test only) |
| `gp_tools.py` | Blender 5.3 | spec + masks -> Grease Pencil cut-out rig; `apply_timesheet`, `apply_colour_set` |
| `timesheet.py` | either | time sheet schema, `expand` (on twos/threes), blink and few-shape mouth tracks, walk cycle, `check` |
| `composite_anime.py` | Blender 5.3 | bloom, fringe, grade, Standard view transform |
| `post_grain.py` | system Python | grain (on twos) and vignette on rendered frames |
| `model_check.py` | system Python | palette, proportions, drift checks (exit 1 on fail) |
| `anime_scene.py` | Blender 5.3 | reference scene driver, environment variables |
| `test_anime.py` | system Python (runs Blender) | self-test on the placeholder; prints ANIME TEST PASSED |

Rules found while building (see `anime/ANALYSIS.md`): upscale line art 3x before tracing (at 1x thin lines are lost, measured on real art); Blender's Python has no Pillow, so prep runs outside Blender; Pillow 13's `floodfill` did not fill, so `anime_prep` has its own border flood; strokes created by `add_strokes` did not render fills while `trace_image` objects do, so parts are trace objects.
