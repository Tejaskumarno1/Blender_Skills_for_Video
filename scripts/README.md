# Scripts: index and run order

These are copies of the working Ep01 scripts. **Copy them into `<project>\Scripts\` and replace the
hard-coded `D:\new_2_video` paths** (and the `.blend`/scene names) before use.
`B` = `D:\Programs\Blender\blender.exe`.

| Order | Script | Runs in | Command | Produces |
|---|---|---|---|---|
| 1 | `build_ep01_reference.py` | Blender | `B -b <source>.blend -P build_<ep>.py` | `<Ep>_Animation.blend` (rebuilt from scratch each run) |
| 2 | `gen_vo2.py` | Python | `python gen_vo2.py [L03 L04 ...]` | `Audio/vo/<id>.mp3` |
| 3 | (convert) `qa/extract_audio.py` | Blender | `B -b --factory-startup -P extract_audio.py -- in.mp3 out.wav` | 16 kHz WAV for Whisper |
| 4 | `align_vo.py` | Python | `python align_vo.py` | `vo_schedule.json`, `captions.json`, `events.json` |
| 5 | `gen_sfx_music.py` | Python | `python gen_sfx_music.py [sfx] [music]` | `Audio/sfx`, `Audio/music` + schedules |
| 6 | `voice_ep01.py` | Blender | `B -b <Ep>_Animation.blend -P voice_ep01.py` | VO strips + lip-sync keys (saves the .blend) |
| 7 | `make_captions.py` | Python | `python make_captions.py 540 960` (preview) / `1080 1920` (final) | `Captions/<w>x<h>/` |
| 8 | `render_safe2.py` | Python (controls Blender) | `python render_safe2.py <frames_dir> <pct> <samples> <batch> <cool_s> <out.mp4> <w> <h>` | frames → glitch → MP4 |
| – | `render_batch.py` | Blender | called by render_safe2 | frames a–b |
| – | `encode_av.py` | Blender | called by render_safe2; or `B -b --factory-startup -P encode_av.py -- <frames> <out.mp4> <w> <h> [nocaptions]` | MP4 |
| – | `glitch_post.py` | Python | called by render_safe2; or `python glitch_post.py <frames> <center> [half]` | glitched frames (originals kept) |
| 9 | `qa/qa_jumps_words.py` | Python | edit `FR` + `PLANNED`, then `python qa_jumps_words.py` | jump + caption report |
| 10 | `qa/qa_video.py` | Python | `python qa_video.py <video.mp4> <audio16k.wav>` | transcript, sync, cuts |
| – | `qa/transcribe_local.py` | Python | `python transcribe_local.py <wav> <out.md> <out.json>` | private transcript |
| – | `qa/check_frames.py` | Blender | `B -b --factory-startup -P check_frames.py -- <lo> <hi>` | bad-frame list |
| – | `qa/sheet.py` | Blender | `B -b --factory-startup -P sheet.py -- <frames_dir> <out.png> <cols> <w> <h>` | contact sheet |
| 11 | `open_view.py` | Blender GUI | `B <file.blend> -P open_view.py` (close old Blender first) | Rendered camera view for the owner |
| – | `el_api.py` | Python | `python el_api.py voices / tts / sfx / music ...` | ElevenLabs helper (key from env) |
| – | `patch_example_v10.py` | Python | pattern for safe patches: backup + `assert count == 1` + replace | — |

Rebuild chain after any animation change: **1 → 6 → (7 if the timing changed) → 8 → 9/10 → 11**.

## Added during Ep04 (2026-11-22)
- `qa/flicker_scan.py` - finds flicker/shimmer in a PNG sequence (static frames only) + heat map.
- `qa/frames_in_view.py` - frames in which an object is in the animated camera's view (selective re-render).
- `ep04_pipeline/` - the storyboard -> animatic -> animation example scripts (see its README).
