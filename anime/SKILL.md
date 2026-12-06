---
name: anime
description: 2D anime studio mode of the video-blender skill. Use when the owner wants an anime-style or hand-drawn-look animated short from character images they generate (ChatGPT or another image tool) - gives them the one master image prompt, traces their sheets into a cut-out Grease Pencil character in Blender, builds time sheets on twos or threes with blinks and lip sync, colour sets, cel shadow, compositing, and checks for off-model and palette drift. Invoke with /anime.
---

# /anime

You are working in the `video-blender` skill, Mode C (2D anime). The skill folder is the one that contains `SKILL.md`, `film/`, `anime/` and `scripts/anime/` (in this installation: `D:/Blender_Skills_for_Video`). Do this in order:

1. Read `anime/PROTOCOL.md` (gates A1-A8, craft rules, limits) and, for the why, `anime/ANALYSIS.md`. The owner rules in the skill's `SKILL.md` section 1 still apply: restate before building, never modify originals, preview before final, no paid generation without a yes.
2. If the owner has no art yet, give them `anime/MASTER_PROMPT.md` (one prompt, five separate images) and stop; do not generate images yourself.
3. If they have art, follow the pipeline in `PROTOCOL.md` section 3 using `scripts/anime/` (see its README) and the four agents `vb-anime-director`, `vb-anime-tracer-td`, `vb-anime-colour-compositor`, `vb-anime-checker` (install with `install_agents.ps1`). Story and screenplay work reuses the film agents.
4. Report real results only. The tools are self-tested on a placeholder character, not yet on AI-generated art; say so until a real project is logged in `docs/TEST_REPORT.md`.
