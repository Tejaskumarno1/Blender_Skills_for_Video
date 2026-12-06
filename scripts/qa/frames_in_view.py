"""List the frames in which given world points are inside the animated camera's view (for SELECTIVE re-rendering).
  blender -b EpNN_Animation.blend -P frames_in_view.py --factory-startup      (edit PTS below, e.g. the corners of the object you fixed)
Writes frames_in_view.json next to this file. Then delete only those PNGs from the preview folder and run render_preview.py again
(it skips frames that already exist) and re-encode. Check the count first: a wide prop (a board on the back wall) can be in view in
80 % of the frames, so the saving is small; a prop used in one beat saves almost everything."""
import bpy, json, os
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector
PTS = [Vector((x, 33.65, 5.7)) for x in (-5.5, -4.9, -1.6, 1.6, 4.9, 5.5)]   # EDIT: points on the thing you changed
sc = bpy.context.scene; cam = sc.camera; out = []
for f in range(1, sc.frame_end + 1):
    sc.frame_set(f)
    for p in PTS:
        u, v, z = world_to_camera_view(sc, cam, p)
        if z > 0 and -0.05 < u < 1.05 and -0.05 < v < 1.05: out.append(f); break
json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "frames_in_view.json"), "w"))
print("FRAMES IN VIEW:", len(out), "of", sc.frame_end)
