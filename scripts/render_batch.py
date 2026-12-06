"""Render one batch of Ep01 frames with laptop-safe settings.
  blender -b Ep01_Animation.blend -P render_batch.py -- <start> <end> [percent] [samples] [outdir]
"""
import bpy, sys
args = sys.argv[sys.argv.index("--") + 1:]
a, b = int(args[0]), int(args[1])
pct = int(args[2]) if len(args) > 2 else 100
smp = int(args[3]) if len(args) > 3 else 12
out = args[4] if len(args) > 4 else r"D:\new_2_video\Renders\ep01_final"
s = bpy.context.scene
s.render.threads_mode = 'FIXED'; s.render.threads = 8          # leave most of the CPU free
s.render.resolution_x, s.render.resolution_y, s.render.resolution_percentage = 1080, 1920, pct
s.render.fps = 24; s.eevee.taa_render_samples = smp
s.render.image_settings.file_format = 'PNG'
s.render.use_overwrite = False; s.render.use_placeholder = True   # resumable, never redoes finished frames
s.render.filepath = out.rstrip("\\/") + "\\frame_"
s.frame_start, s.frame_end = a, b
bpy.ops.render.render(animation=True)
print("BATCH_DONE", a, b)
