"""Time renders of given frames.  blender -b <file> -P time_frames.py -- <pct> <samples> f1 f2 ..."""
import bpy, sys, time, os
a = sys.argv[sys.argv.index("--") + 1:]; pct, smp, frames = int(a[0]), int(a[1]), [int(x) for x in a[2:]]
sc = bpy.context.scene; sc.render.resolution_percentage = pct; sc.eevee.taa_render_samples = smp
sc.render.threads_mode = 'FIXED'; sc.render.threads = 8; sc.render.filepath = os.path.join(os.environ.get("TEMP", "."), "timing_")
tot = 0
for f in frames:
    sc.frame_set(f); t = time.time(); bpy.ops.render.render(write_still=False); dt = time.time() - t; tot += dt
    print("TIME f%d %.2fs" % (f, dt))
print("TIME avg %.2fs over %d frames" % (tot / len(frames), len(frames)))
