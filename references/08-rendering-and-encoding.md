# 08 · Rendering and encoding (laptop-safe, Blender closed)

## 1. Why Blender must be closed while rendering

- An open Blender window with the viewport in **Rendered** mode keeps EEVEE drawing in real time
  and competes for the GPU/CPU. Background renders became ~4× slower.
- Two heavy jobs at once (GUI + render, or two renders) overheated the laptop → it shut down
  (Kernel-Power 41) → frames 245–246 were corrupt → 2 black frames in the final MP4.

**Procedure before every render:**
1. Save anything open in the GUI (or ask the owner), then close **all** Blender windows:
   ```powershell
   Get-Process blender -ErrorAction SilentlyContinue | Stop-Process   # only after saving / owner OK
   ```
2. Check the laptop is plugged in (the controller also checks).
3. Start the safe controller in the **background** and report progress from its log.
4. When finished: run QA, then open the MP4 **and** the `.blend` for the owner (closing old Blender windows first).

**Opening for review** (rule 6), Rendered + camera view, via `scripts/open_view.py`:
```powershell
Get-Process blender -ErrorAction SilentlyContinue | Stop-Process
Start-Process "D:\Programs\Blender\blender.exe" -ArgumentList '"<project>\Scenes\<Ep>_Animation.blend"','-P','"<skill>\scripts\open_view.py"'
Start-Process "<project>\Renders\<Ep>_preview_vN.mp4"
```

## 2. Render scripts

| Script | Role |
|---|---|
| `scripts/render_batch.py` | Inside Blender: renders frames a–b with FIXED 8 threads, PNG, `use_overwrite=False` + `use_placeholder=True` (resumable). Args: `-- <start> <end> [percent] [samples] [outdir]` |
| `scripts/render_safe2.py` | Plain Python controller: batches + cool-downs + AC check + skips finished frames + deletes ≤ 1 KB frames + **integrity check** (loads every PNG in Blender; re-renders bad ones, up to 2 passes) + optional glitch post + encode. Logs to `Renders/render_safe2.log`. Make a per-episode copy with the episode's `.blend` and encoder paths (`render_safe_ep02.py`, `render_safe_ep03.py`). |
| `scripts/encode_av.py` | Inside Blender (`--factory-startup`): VSE: image strip of the frames + voice/SFX/music strips (normalised, ducked, faded) + caption strips + overlay strips (single PNGs or per-frame sequences) → H.264/AAC MP4. Args: `-- <frames_dir> <out.mp4> <w> <h> [mode]`; mode `nocaptions` skips the captions. Works with no audio (silent animation previews). |

**Preview:**
```
python render_safe_epNN.py <project>\Renders\epNN_preview_vN 50 6 200 0 <project>\Renders\EpNN_preview_vN.mp4 540 960
```
**Final** (only after the owner approves):
```
python make_captions_epNN.py 1080 1920
python render_safe_epNN.py <project>\Renders\epNN_final_vN 100 12 100 30 <project>\Renders\<Title>_1080p_vN.mp4 1080 1920
```
- Always use a **fresh frames folder** for a new version. Resumable means it reuses old frames, which is wrong if the animation changed.
- **Partial re-render** after a local fix: delete just the affected frames from the preview folder and run again. Only those are
  re-rendered; then it re-encodes.
- Run the controller with `run_in_background`; check the log only when the owner asks, or wait for the completion notification.

## 3. Laptop safety settings (memory rule "don't overload the laptop")

| Setting | Value |
|---|---|
| CPU threads | 8 of 20 (`threads_mode='FIXED'`) |
| Batch | 200 frames for previews, 100 for finals |
| Cool-down between batches | 0 s for previews (owner OK), **30 s for finals** |
| Power | pauses while the charger is unplugged (Win32_Battery status ≠ 2), checks every 60 s |
| Jobs | one heavy job at a time: no Whisper/QA/test renders while rendering |
| Never | GUI Rendered viewport open during a render; two Blender renders in parallel |

## 4. Timing estimates (measure, don't guess)

Render 3–9 frames first and time them (`scripts/time_frames.py`), then estimate = frames × s/frame + batches × cool-down + encode (~1–2 min).
Measured: Ep01 preview ~0.2 s/f, final 0.4–0.9 s/f · Ep03 office (4 characters) preview ~0.25 s/f, final ~0.6 s/f.

## 5. Long-form rendering

- Render **per chapter** (separate `.blend` scene or frame ranges), each its own folder and MP4.
- Join chapters with a final VSE pass or ffmpeg concat. Mix audio per chapter, then a master loudness pass.
- 10 minutes at the final quality ≈ 2.5–4 h. Plan overnight runs only with AC power and cool-downs.

## 6. Game-style optimisation: camera culling + LOD (`scripts/apply_culling.py`)

Run on the finished animation file; it saves a copy, so the original stays as it is:
`blender -b EpNN_Animation.blend -P apply_culling.py -- EpNN_Animation_culled.blend 7.0 2048`
- **Per-shot camera culling:** every set/prop object that a shot's camera never sees (bounding box vs camera frustum, 15 % margin,
  sampled every 3 frames) gets `hide_render` keyed off for that shot.
- **LOD:** meshes with 900 or more faces get a decimated copy (x0.25) that replaces them when they're more than 7 m from the camera in that shot.
- **Simplify:** texture limit 2048, subdivision 2.
- Never culled: characters, walls, floor, ceiling, board, door, lights (they shadow and light the scene). Never touched: objects that are
  **already hidden** or **animated** (props, a rolling chair). Both mistakes happened once (a hidden plant reappeared; a chair copy stayed visible).
- **Always verify:** render the same frames before and after and diff them; expect 0.0 % changed pixels.
- Measured on Ep03 (1080x1920, 12 samples): 0.71 → 0.61 s/frame average (about 10–15 % faster), first frame / shader load 30 % faster.
  Modest, because EEVEE time is mostly lighting and shading, not geometry.

> **Writing these notes from Python:** always `open(path, "w", encoding="utf-8")`. The Windows default (cp1252) failed on a "≥"
> character once and left this file empty.

## 7. Selective re-rendering (fix one thing, re-render only what changed) and measured times

Owner rule (Ep04): **do not re-render the whole video for a local fix.** The preview renderer skips frames that already exist, so:
1. Work out the affected frames: a beat's frame range from the timeline (`timeline.json`), or the frames where the changed object is in the
   camera's view (`scripts/qa/frames_in_view.py`). **Check the count first**: a board on the back wall was in view in 1657 of 2033 frames, so the
   saving was small; a prop used in one beat saves almost everything.
2. Delete only those PNGs from the preview folder; keep the rest.
3. Run `render_preview.py` again (it renders only the missing frames), then re-encode (`encode_av_*.py`, about 1 minute).
4. Run `scripts/qa/flicker_scan.py` and look at a dense sample of the changed ranges before reporting done.
Pitfall: write temporary frame lists **next to the scripts** (not `/tmp`): Git-Bash `/tmp` and Windows Python `/tmp` are different folders; a list
that "wasn't found" meant no frame was deleted and the render did nothing.
Measured on Ep04 (office, 4 characters, 540x960): **0.6 s/frame at 8 samples**, 2033 frames about 20 minutes; the final (1080x1920, 12 samples)
is estimated at 2-3x that. The log's "s/frame avg" counts skipped frames too, so it understates a selective run.
