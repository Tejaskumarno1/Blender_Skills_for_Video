# scripts/qa: which scripts are generic

| Script | Generic? | Notes |
|---|---|---|
| `crossdoc_check.py` | yes | per project, needs `00_PROJECT/facts.json` |
| `early_checks.py` | yes | runs inside Blender (bpy); 3D reach, floats, framing |
| `early_checks.py: camera_obstruction` | yes | inside Blender; flags cameras touching geometry or with a near object filling the centre |
| `cameras_tool.py` | yes | `check` validates `01_PRE_PRODUCTION/cameras.json` against the shot list; `ruled` compares it with the ruled values in `facts.json`; `from-storyboard` bootstraps it (unconfirmed) |
| `check_frames.py` | no | hard-coded to `D:
ew_2_video` ep01 portrait 1080x1920 |
| `qa_video.py` | no | hard-coded to another project (Whisper, events.json) |
| `qa_jumps_words.py` | no | hard-coded folder, frame count and cut list |
| `flicker_scan.py` | partly | assumes `f%04d.png` frame names and a 135x240 portrait downscale |
| `frames_in_view.py` | partly | the PTS list is another project's coordinates: edit before use |
| `sheet.py` | yes | contact sheets |
| `collision.py` | yes | runs inside Blender; ground map, capsule collision report, solver (film/PROTOCOL.md section 21). Puppets need `.root .o .r .name` |
| `test_collision.py` | yes | self-test of `collision.py`; run in Blender with `-b --factory-startup --python` |
Before using a non-generic script on a new project copy it into the project, edit the constants, and say so in the report.
