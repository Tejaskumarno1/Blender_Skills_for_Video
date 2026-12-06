"""
Game-style render optimisation for an animation .blend (runs on the built file, saves a copy):
  1. per-shot CAMERA CULLING: objects never inside a shot's camera view (with a margin) are hidden for that shot
  2. LOD: decimated copies of heavy furniture/plants replace the full mesh when far from the camera in that shot
  3. texture limit (Simplify) for the preview
  blender -b <in.blend> -P apply_culling.py -- <out.blend> [lod_distance=7.0] [texture_limit=2048]
Characters, walls, floor, ceiling, lights and the board are never culled (they light/shadow the scene).
"""
import bpy, sys, math
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
args = sys.argv[sys.argv.index("--") + 1:]
OUT = args[0]; LOD_D = float(args[1]) if len(args) > 1 else 7.0; TEX = args[2] if len(args) > 2 else "2048"
sc = bpy.context.scene
marks = sorted(((m.frame, m.camera) for m in sc.timeline_markers if m.camera), key=lambda x: x[0])
shots = [(f0, (marks[i + 1][0] - 1) if i + 1 < len(marks) else sc.frame_end, cam) for i, (f0, cam) in enumerate(marks)]
KEEP_PREFIX = ("OFF_Floor", "OFF_Ceiling", "OFF_Wall", "OFF_Base", "OFF_Board", "OFF_Root", "OFF_Hall", "OFF_Threshold", "OFF_Door", "OFF_Win")
def cullable(o):
    if o.type not in ('MESH', 'FONT', 'CURVE'): return False
    if o.hide_render and not (o.animation_data and o.animation_data.action): return False      # deliberately hidden: keep it hidden
    if o.name.startswith(KEEP_PREFIX) or o.name.startswith(("BODY_", "Hero_", "EP3_Card")): return False
    if o.parent and o.parent.type == 'ARMATURE': return False                     # character parts / props in hands
    return any(c.name in ("COL_Office", "COL_Ep03") for c in o.users_collection)
cands = [o for o in sc.objects if cullable(o)]
print("CULL candidates", len(cands), "shots", len(shots))
def corners(o): return [o.matrix_world @ Vector(c) for c in o.bound_box]
def in_view(cam, pts, margin=0.15):
    for p in pts:
        x, y, z = world_to_camera_view(sc, cam, p)
        if z > 0 and -margin <= x <= 1 + margin and -margin <= y <= 1 + margin: return True
    # big objects can surround the camera with no corner in view: test the centre ray too
    c = sum(pts, Vector()) / 8; x, y, z = world_to_camera_view(sc, cam, c)
    return z > 0 and -margin <= x <= 1 + margin and -margin <= y <= 1 + margin
vis = {o.name: [] for o in cands}; near = {o.name: [] for o in cands}
for f0, f1, cam in shots:
    seen, close = set(), set()
    for f in list(range(f0, f1 + 1, 3)) + [f1]:
        sc.frame_set(f); cp = cam.matrix_world.translation
        for o in cands:
            pts = corners(o)
            if o.name not in seen and in_view(cam, pts): seen.add(o.name)
            if (sum(pts, Vector()) / 8 - cp).length < LOD_D: close.add(o.name)
    for o in cands:
        vis[o.name].append((f0, f1, o.name in seen)); near[o.name].append((f0, f1, o.name in close))
# LOD copies for heavy meshes (shared mesh data -> one decimated mesh per source mesh)
lod_mesh = {}; lod_obj = {}
for o in cands:
    if o.type != 'MESH' or len(o.data.polygons) < 900: continue
    if o.animation_data and o.animation_data.action: continue          # moving objects (e.g. the rolling chair): no LOD copy
    src = o.data
    if src.name not in lod_mesh:
        tmp = bpy.data.objects.new("_tmp", src.copy()); sc.collection.objects.link(tmp)
        md = tmp.modifiers.new("dec", 'DECIMATE'); md.ratio = 0.25
        dg = bpy.context.evaluated_depsgraph_get(); lod_mesh[src.name] = bpy.data.meshes.new_from_object(tmp.evaluated_get(dg))
        bpy.data.objects.remove(tmp, do_unlink=True)
    lo = bpy.data.objects.new(o.name + "_LOD", lod_mesh[src.name])
    for c in o.users_collection: c.objects.link(lo)
    lo.parent = o.parent; lo.matrix_parent_inverse = o.matrix_parent_inverse.copy(); lo.matrix_basis = o.matrix_basis.copy()
    lod_obj[o.name] = lo
def key_hide(o, plan):
    if o.animation_data and o.animation_data.action:
        for fc in [fc for fc in o.animation_data.action.fcurves if fc.data_path == "hide_render"] if hasattr(o.animation_data.action, "fcurves") else []:
            o.animation_data.action.fcurves.remove(fc)
    for f0, f1, show in plan:
        o.hide_render = not show; o.keyframe_insert("hide_render", frame=f0)
hidden_shots = 0; lod_shots = 0
for o in cands:
    if o.animation_data and o.animation_data.action: continue        # already animated visibility (props) -> leave
    v = vis[o.name]; n = near[o.name]
    if o.name in lod_obj:
        full = [(f0, f1, s and c) for (f0, f1, s), (_, _, c) in zip(v, n)]
        low = [(f0, f1, s and not c) for (f0, f1, s), (_, _, c) in zip(v, n)]
        key_hide(o, full); key_hide(lod_obj[o.name], low); lod_shots += sum(1 for x in low if x[2])
    else:
        key_hide(o, v)
    hidden_shots += sum(1 for x in v if not x[2])
for o in list(lod_obj.values()) + cands:
    if o.animation_data and o.animation_data.action:
        for L in o.animation_data.action.layers:
            for st in L.strips:
                for cb in st.channelbags:
                    for fc in cb.fcurves:
                        if fc.data_path == "hide_render":
                            for kp in fc.keyframe_points: kp.interpolation = 'CONSTANT'
sc.render.use_simplify = True; sc.render.simplify_subdivision_render = 2
try: sc.render.simplify_texture_limit = TEX                        # name in newer versions
except Exception:
    try: sc.cycles.texture_limit_render = TEX
    except Exception: pass
print("CULL object-shots hidden: %d | LOD swaps: %d | LOD copies: %d" % (hidden_shots, lod_shots, len(lod_obj)))
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True, copy=True)
print("CULL saved", OUT)
