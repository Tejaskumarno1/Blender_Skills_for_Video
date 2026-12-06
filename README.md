# video-blender: AI film and content studio for Claude Code and Blender

A Claude Code skill and a set of 25 subagents for planning and building animated videos in Blender with Python scripts and the Blender MCP.

- **Existing pipeline:** short vertical videos and long episodes in the NotJustTej style (`SKILL.md`).
- **Mode A, Film Studio:** screenplay to final delivery with 15 specialist agents and 8 approval gates (`film/PROTOCOL.md`).
- **Mode B, Content Studio:** Reels, Shorts and long-form video with 10 agents (`content/PROTOCOL.md`).
- **Visual-first module:** every video must be understandable with the sound off (`visual-first/`).
- **Cinema library:** 15 technique files, 7 director studies, Indian and international notes (`cinema-library/`).

QA scripts: `scripts/qa/early_checks.py` (3D checks in Blender), `scripts/qa/crossdoc_check.py` (stale numbers across documents), `scripts/qa/cameras_tool.py` (machine-readable cameras, `film/PROTOCOL.md` section 20). Stop rule and ordering: `film/PROTOCOL.md` sections 13-15.

Start with `docs/INSTALL.md`, then `docs/USAGE.md`. Test results and known gaps: `docs/TEST_REPORT.md`. Licences and credits: `ATTRIBUTION.md`.

Status: all 25 agents have been run at least once (12 in depth on two sample projects, 13 once on a narrow brief); none has been reviewed by a real owner. The Blender MCP has not been tested (its server was not listening); a headless grey-box of the sample film halt was built and rendered as previews (`examples/the_ninth_cup/05_ASSETS/greybox`). The sample film did not converge (shot list and storyboard are consistent, 16 cross-document mismatches remain, nothing built in Blender) and the sample reel failed its own quality gate on paper. Details in `docs/TEST_REPORT.md`.
