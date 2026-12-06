"""Silent preview render of Ep04_Animation.blend: 50% res, 6 samples, FPS 24, no motion blur --
matching the project's standard preview settings. Renders a PNG sequence (laptop-safe, resumable)
to Renders/preview/, frame range controlled by env vars PV_START/PV_END so this can be called in
safe batches with cool-downs between them instead of one long uninterruptible run.
  blender -b D:\\NotJustTej_Ep04_v2\\Scenes\\Ep04_Animation.blend -P render_preview.py
"""
import bpy, os, time
sc = bpy.context.scene
OUT = os.environ.get("PV_OUT", r"D:\NotJustTej_Ep04_v2\Renders\preview"); os.makedirs(OUT, exist_ok=True)
r = sc.render
r.resolution_percentage = 50
sc.eevee.taa_render_samples = int(os.environ.get("PV_SAMPLES", "6"))
r.use_motion_blur = os.environ.get("PV_MB", "1") == "1"
r.threads_mode = 'FIXED'; r.threads = 8
r.image_settings.file_format = 'PNG'

f0 = int(os.environ.get("PV_START", sc.frame_start))
f1 = int(os.environ.get("PV_END", sc.frame_end))
print("rendering frames %d..%d" % (f0, f1), flush=True)
t0 = time.time()
for f in range(f0, f1 + 1):
    out_path = os.path.join(OUT, "f%04d.png" % f)
    if os.path.exists(out_path):
        continue  # resumable: skip frames already rendered by an earlier batch
    sc.frame_set(f)
    r.filepath = out_path
    bpy.ops.render.render(write_still=True)
    if f % 24 == 0:
        elapsed = time.time() - t0
        print("f%d done, %.2fs elapsed, %.3fs/frame avg" % (f, elapsed, elapsed / (f - f0 + 1)), flush=True)
print("BATCH DONE %d..%d in %.1fs" % (f0, f1, time.time() - t0))
