"""
NOT JUST TEJ - Ep01 animation builder.

  blender -b Lowpoly_Character_Tripo_Review_before_grass_backup.blend -P build_ep01.py
  -> writes D:\\new_2_video\\Scenes\\Ep01_Animation.blend (source file is not modified)

Follows D:\\new_2_video\\References\\VIDEO_SCRIPT_NotJustTej_Ep01.md.
Everything is rebuilt from scratch on every run, so it is safe to re-run after edits.
Lip-sync is NOT done here (comes later from the voiceover); mouths follow the emotions.
"""
import bpy, math, os, sys
from mathutils import Vector, Matrix, Quaternion
from bpy_extras import anim_utils

OUT_BLEND = r"D:\new_2_video\Scenes\Ep01_Animation.blend"
F_END = 1440
sc = bpy.data.scenes["SCN_Town_Animation"]
bpy.context.window_manager  # noqa
if bpy.context.window: bpy.context.window.scene = sc
ARM = bpy.data.objects["Hero_Armature"]
IKL, IKR = bpy.data.objects["IK_L"], bpy.data.objects["IK_R"]
BIKE = bpy.data.objects["Motorcycle_Leaning"]
TAU = 2 * math.pi

def log(*a): print("BUILD", *a, flush=True)
def smooth(t): t = max(0.0, min(1.0, t)); return t * t * (3 - 2 * t)
def ease_out(t): t = max(0.0, min(1.0, t)); return 1 - (1 - t) ** 2
def ease_in(t): t = max(0.0, min(1.0, t)); return t * t
def lerp(a, b, t): return a + (b - a) * t
def seg(f, a, b): return (f - a) / float(b - a)

def fcurves_of(action):
    out = []
    for layer in action.layers:
        for strip in layer.strips:
            for cb in strip.channelbags: out += list(cb.fcurves)
    return out

def new_action_for(obj, name):
    act = bpy.data.actions.new(name)
    slot = act.slots.new(id_type='OBJECT', name=obj.name)
    obj.animation_data_create(); obj.animation_data.action = act; obj.animation_data.action_slot = slot
    return act, anim_utils.action_ensure_channelbag_for_slot(act, slot)

def write_curve(cb, path, index, values, group=None, interp=None):
    fc = cb.fcurves.find(path, index=index) or cb.fcurves.new(path, index=index, group_name=group or "")
    fc.keyframe_points.clear(); n = len(values)
    fc.keyframe_points.add(n)
    co = []
    for i, v in enumerate(values): co += [i + 1, v]
    fc.keyframe_points.foreach_set("co", co)
    if interp:
        for kp in fc.keyframe_points: kp.interpolation = interp
    fc.update(); return fc

def ground_z(x, y):
    best = None
    for n in ("Campsite_Main", "Mountain_Terrain"):
        o = bpy.data.objects.get(n); inv = o.matrix_world.inverted()
        ok, loc, nrm, idx = o.ray_cast(inv @ Vector((x, y, 300)), (inv.to_3x3() @ Vector((0, 0, -1))).normalized())
        if ok:
            z = (o.matrix_world @ loc).z; best = z if best is None else max(best, z)
    return best or 0.0

def key(obj_or_struct, path, frame, value=None, interp='CONSTANT', index=-1):
    if value is not None:
        cur = getattr(obj_or_struct, path)
        if hasattr(cur, "__len__") and not isinstance(value, (int, float)): setattr(obj_or_struct, path, value)
        else: setattr(obj_or_struct, path, value)
    obj_or_struct.keyframe_insert(path, frame=frame, index=index)
    ad = obj_or_struct.id_data.animation_data
    for fc in fcurves_of(ad.action):
        if fc.data_path.endswith(path) or fc.data_path == path:
            for kp in fc.keyframe_points:
                if abs(kp.co[0] - frame) < 0.01: kp.interpolation = interp

def emit_mat(name, rgb, strength):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*rgb, 1); b.inputs["Emission Color"].default_value = (*rgb, 1)
    b.inputs["Emission Strength"].default_value = strength
    return m

def link(o, colname="COL_Ep01"):
    col = bpy.data.collections.get(colname)
    if not col: col = bpy.data.collections.new(colname); sc.collection.children.link(col)
    col.objects.link(o); return o

def text_obj(name, body, size, loc, rot_deg, mat, extrude=0.15, align_y='CENTER'):
    cu = bpy.data.curves.new(name, 'FONT'); cu.body = body; cu.size = size; cu.extrude = extrude
    cu.align_x = 'CENTER'; cu.align_y = align_y
    o = link(bpy.data.objects.new(name, cu)); o.location = loc
    o.rotation_euler = [math.radians(a) for a in rot_deg]; cu.materials.append(mat); return o

def box(name, size, loc, mat):
    import bmesh
    me = bpy.data.meshes.new(name); bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0); bm.to_mesh(me); bm.free()
    o = link(bpy.data.objects.new(name, me)); o.scale = size; o.location = loc; me.materials.append(mat); return o

def hide_keys(o, visible_ranges):
    """visible_ranges: list of (start, end). Hidden everywhere else (CONSTANT)."""
    o.hide_render = True; o.keyframe_insert("hide_render", frame=1)
    for a, b in visible_ranges:
        o.hide_render = False; o.keyframe_insert("hide_render", frame=a)
        o.hide_render = True; o.keyframe_insert("hide_render", frame=b + 1)
    o.hide_viewport = False

# =====================================================================================
# 0. Scene setup
# =====================================================================================
sc.frame_start, sc.frame_end = 1, F_END
sc.render.fps = 24
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 1080, 1920, 100
old_col = bpy.data.collections.get("COL_Ep01")
if old_col:
    for o in list(old_col.objects): bpy.data.objects.remove(o, do_unlink=True)
for m in list(sc.timeline_markers): sc.timeline_markers.remove(m)

# keep the original walk + IK actions for sampling
WALK = ARM.animation_data.action; WALK.use_fake_user = True
IKL_ACT = IKL.animation_data.action; IKR_ACT = IKR.animation_data.action
IKL_ACT.use_fake_user = IKR_ACT.use_fake_user = True
walk_fc = {(f.data_path, f.array_index): f for f in fcurves_of(WALK)}
ik_fc = {o.name: {(f.data_path, f.array_index): f for f in fcurves_of(a)} for o, a in ((IKL, IKL_ACT), (IKR, IKR_ACT))}

def walk_loc(wf):
    return Vector([walk_fc[("location", i)].evaluate(wf) for i in range(3)])

def base_facing(wf):
    sc.frame_set(int(round(wf))); bpy.context.view_layer.update()
    pb = ARM.pose.bones; mw = ARM.matrix_world; f = Vector((0, 0, 0))
    for s in ("Left", "Right"):
        f += (mw @ pb["mixamorig:%sToeBase" % s].head) - (mw @ pb["mixamorig:%sFoot" % s].head)
    return math.atan2(f.y, f.x)

BASE_YAW = {wf: base_facing(wf) for wf in (1, 45)}
P = {wf: walk_loc(wf) for wf in (1, 45)}
FOOT_OFF = {wf: P[wf].z - ground_z(P[wf].x, P[wf].y) for wf in P}
def ray_top(obj, x, y):
    inv = obj.matrix_world.inverted()
    ok, loc, nrm, idx = obj.ray_cast(inv @ Vector((x, y, 50)), (inv.to_3x3() @ Vector((0, 0, -1))).normalized())
    return (obj.matrix_world @ loc).z if ok else None
sc.frame_set(1); bpy.context.view_layer.update()
HIPS_H = (ARM.matrix_world @ ARM.pose.bones["mixamorig:Hips"].head).z - P[1].z      # hips above the feet
CHAIR_TOP = ray_top(bpy.data.objects["Studio_Creator_Office"], 0.4, 0.85)            # seat cushion surface
CHAIR_LIFT = CHAIR_TOP + 0.12 - HIPS_H - ground_z(0.4, 0.85) - FOOT_OFF[1]
IK_H = IKL.matrix_world.translation.z - P[1].z                          # ankle target height above the feet origin
SIT_FEET = (HIPS_H - IK_H, HIPS_H - IK_H - 0.12)                        # legs straight forward, nearly level with the hips
log("collision: hips %.2f m above feet | chair seat top z %.2f -> sit lift %.2f m" % (HIPS_H, CHAIR_TOP, CHAIR_LIFT))
log("base yaw", {k: round(math.degrees(v), 1) for k, v in BASE_YAW.items()}, "home", tuple(round(c, 2) for c in P[1]))

# =====================================================================================
# 1. Poses (arm / head) - computed in armature space from Tej's own forward/up/right
# =====================================================================================
def pose_quats(wf, spec):
    """spec: dict bone -> ('dir', vector in (fwd, right, up) coords) or ('rot', axis_name, degrees).
    Returns dict bone -> local quaternion, valid for this held walk frame."""
    sc.frame_set(wf); bpy.context.view_layer.update()
    pb = ARM.pose.bones
    fwd = Vector((0, 0, 0))
    for s in ("Left", "Right"): fwd += pb["mixamorig:%sToeBase" % s].head - pb["mixamorig:%sFoot" % s].head
    up = Vector((0, 0, 1)); fwd.z = 0; fwd.normalize(); right = fwd.cross(up).normalized()
    axes = {"fwd": fwd, "right": right, "up": up}
    out = {}
    for bname in ("mixamorig:RightArm", "mixamorig:RightForeArm", "mixamorig:RightHand", "mixamorig:LeftArm", "mixamorig:LeftForeArm",
                  "mixamorig:Neck", "mixamorig:Head"):
        if bname not in spec: continue
        b = pb[bname]; kind = spec[bname]
        m = b.matrix.copy(); head = m.translation.copy(); rot = m.to_3x3()
        if kind[0] in ("dir", "palm"):
            c = kind[1]; d = (fwd * c[0] + right * c[1] + up * c[2]).normalized()
            q = rot.col[1].normalized().rotation_difference(d)
            new = q.to_matrix() @ rot
            if kind[0] == "palm":          # twist around the finger axis until the thumb points to the body centre
                best = None
                for deg in range(0, 360, 10):
                    cand = Matrix.Rotation(math.radians(deg), 3, d) @ new
                    b.matrix = Matrix.Translation(head) @ cand.to_4x4(); bpy.context.view_layer.update()
                    th = (pb["mixamorig:RightHandThumb1"].head - b.head).normalized()
                    score = th.dot(-right) + 0.3 * th.dot(fwd)
                    if best is None or score > best[0]: best = (score, cand)
                new = best[1]
        else:
            new = Matrix.Rotation(math.radians(kind[2]), 3, axes[kind[1]]) @ rot
        b.matrix = Matrix.Translation(head) @ new.to_4x4(); bpy.context.view_layer.update()
        out[bname] = b.rotation_quaternion.copy()
    return out

R, L = "mixamorig:RightArm", "mixamorig:LeftArm"
RF, LF = "mixamorig:RightForeArm", "mixamorig:LeftForeArm"
HEAD = "mixamorig:Head"
POSES = {
    "wave_a":     {R: ("dir", (0.25, 0.95, 0.0)), RF: ("dir", (0.3, 0.75, 0.6)), "mixamorig:RightHand": ("palm", (0.15, 0.35, 1.0))},
    "wave_b":     {R: ("dir", (0.25, 0.95, 0.0)), RF: ("dir", (0.3, 0.95, 0.05)), "mixamorig:RightHand": ("palm", (0.15, 0.7, 0.75))},
    "point":      {R: ("dir", (0.75, 0.6, 0.0)), RF: ("dir", (0.85, 0.45, 0.15))},
    "arms_out":   {R: ("dir", (0.1, 1.0, 0.25)), RF: ("dir", (0.1, 1.0, 0.35)),
                   L: ("dir", (0.1, -1.0, 0.25)), LF: ("dir", (0.1, -1.0, 0.35))},
    "hands_fwd":  {R: ("dir", (0.8, 0.25, -0.45)), RF: ("dir", (1.0, 0.05, 0.05)),
                   L: ("dir", (0.8, -0.25, -0.45)), LF: ("dir", (1.0, -0.05, 0.05))},
    "gesture":    {R: ("dir", (0.4, 0.9, -0.15)), RF: ("dir", (0.55, 0.8, 0.1))},
    "hand_seat":  {R: ("dir", (0.55, 0.15, -0.8)), RF: ("dir", (0.7, 0.0, -0.7))},
    "head_up":    {HEAD: ("rot", "right", 25)},
    "head_tilt":  {HEAD: ("rot", "fwd", 9)},
    "head_right": {HEAD: ("rot", "up", -35)},
}
POSE_Q = {}
for name, spec in POSES.items():
    POSE_Q[(name, 1)] = pose_quats(1, spec)
log("poses computed", len(POSE_Q))

# pose timeline: (pose, start, end, ramp)  - wave alternates a/b
POSE_TL = [
    ("wave", 120, 152, 4), ("head_tilt", 190, 216, 5),
    ("point", 361, 408, 5), ("hands_fwd", 409, 456, 5), ("head_up", 457, 528, 6),
    ("gesture", 535, 572, 5), ("hands_fwd", 861, 899, 4), ("head_right", 900, 912, 5),
    ("gesture", 1064, 1084, 4), ("arms_out", 1, 96, 1), ("hands_fwd", 1098, 1133, 4), ("arms_out", 1138, 1248, 5),
    ("point", 1342, 1372, 4), ("wave", 1400, 1440, 4),
]

def pose_at(f):
    """dict bone -> (quat, weight)"""
    res = {}
    for name, a, b, ramp in POSE_TL:
        if f < a - ramp or f > b + ramp: continue
        w = 1.0
        if f < a: w = smooth((f - (a - ramp)) / ramp)
        elif f > b: w = smooth(1 - (f - b) / ramp)
        if name == "wave":
            ph = (math.sin((f - a) / 8.0 * TAU) + 1) / 2
            qa, qb = POSE_Q[("wave_a", 1)], POSE_Q[("wave_b", 1)]
            for bn in qa: res[bn] = (qa[bn].slerp(qb[bn], ph), w)
        else:
            for bn, q in POSE_Q[(name, 1)].items(): res[bn] = (q, w)
    return res

# =====================================================================================
# 2. Hero timeline (walk frame + root placement per frame)
# =====================================================================================
HOME = (P[1].x, P[1].y)
def yaw_to(src, pt): return math.atan2(pt[1] - src[1], pt[0] - src[0])

def bike_state(f):
    """returns (location, yaw_deg, pitch_deg, roll_deg) or None for 'parked original'."""
    if f <= 96: return s01_state(min(f, 56))
    if f < 991: return None
    gz = ground_z(4.5, -12.0) + BIKE_Z_OFF
    if f <= 1104:
        hop = 0.3 * math.sin(math.pi * seg(f, 1068, 1074)) if 1068 <= f <= 1074 else 0.0
        if f >= 1098: return (Vector((4.5, -12.0, gz + 0.015 * math.sin(f * 2.7))), 0.0, 0.6 * math.sin(f * 2.3), 0.9 * math.sin(f * 3.1))
        return (Vector((4.5, -12.0, gz + hop)), 0, 0, 0)
    if f <= 1131:
        t = ease_in(seg(f, 1105, 1131)); x = lerp(4.5, 14.5, t)
        z = gz + (max(0.0, x - 11.5) / 3.0) * 1.5
        pitch = 26.6 if x > 11.6 else (10 * math.sin(math.pi * seg(f, 1110, 1118)) if 1110 <= f <= 1118 else 0)
        return (Vector((x, -12.0, z)), 0, pitch, 0)
    if f <= 1150:
        t = ease_out(seg(f, 1131, 1150))
        return (Vector((14.5, -12.0, gz + 1.5)).lerp(Vector((19.0, -10.0, 6.0)), t), lerp(0, 25, t), lerp(26.6, 30, t), 0)
    return fly_state(min(f, 1248))

S01_A = Vector((6.0, 45.0, 32.5)); S01_B = Vector((19.7, 45.0, 36.4))
S01_PITCH = math.degrees(math.atan2(S01_B.z - S01_A.z, (S01_B - S01_A).xy.length))
FLY_T = [1151, 1190, 1225, 1248]
FLY_P = [Vector((19.2, -9.8, 6.2)), Vector((8.0, 20.0, 22.0)), Vector((10.0, 40.0, 33.0)), S01_B]
FLY_V0 = (Vector((19.0, -10.0, 6.0)) - Vector((14.5, -12.0, 1.5))) / 19.0
FLY_V3 = (S01_B - S01_A) / 55.0
def fly_pos(f):
    f = max(FLY_T[0], min(f, FLY_T[-1])); i = min(2, max(k for k in range(4) if FLY_T[k] <= f))
    def vel(k):
        if k == 0: return FLY_V0
        if k == 3: return FLY_V3
        return (FLY_P[k + 1] - FLY_P[k - 1]) / (FLY_T[k + 1] - FLY_T[k - 1])
    t0, t1 = FLY_T[i], FLY_T[i + 1]; dt = t1 - t0; s_ = (f - t0) / dt
    m0, m1 = vel(i) * dt, vel(i + 1) * dt
    h00 = 2 * s_**3 - 3 * s_**2 + 1; h10 = s_**3 - 2 * s_**2 + s_; h01 = -2 * s_**3 + 3 * s_**2; h11 = s_**3 - s_**2
    return FLY_P[i] * h00 + m0 * h10 + FLY_P[i + 1] * h01 + m1 * h11
def s01_state(f):
    """v2 opening: bike flies away from the camera toward the moon (same path as v2)."""
    P0, P1, P2 = Vector((19.2, -9.8, 6.2)), Vector((28, 22, 26)), Vector((30, 50, 40))
    m0 = (P2 - P0) / 97.0 * 55.0; m1 = (P2 - P1)
    t = (f - 1) / 55.0
    h00 = 2 * t**3 - 3 * t**2 + 1; h10 = t**3 - 2 * t**2 + t; h01 = -2 * t**3 + 3 * t**2; h11 = t**3 - t**2
    return (P1 * h00 + m0 * h10 + P2 * h01 + m1 * h11, lerp(80, 85, smooth(t)), 15.0, 0.0)

def fly_state(f):
    p = fly_pos(f); v = fly_pos(f + 0.5) - fly_pos(f - 0.5)
    if v.length < 1e-6: v = FLY_V3
    yaw = math.degrees(math.atan2(v.y, v.x)); pitch = max(-15, min(40, math.degrees(math.atan2(v.z, v.xy.length))))
    a = (fly_pos(f) - fly_pos(f - 2)).xy; b = (fly_pos(f + 2) - fly_pos(f)).xy
    turn = math.degrees(math.atan2(a.x * b.y - a.y * b.x, a.dot(b))) if a.length > 1e-6 and b.length > 1e-6 else 0
    roll = max(-35, min(35, turn * 6)) + (360 * smooth(seg(f, 1160, 1185)) if f >= 1160 else 0)
    return (p, yaw, pitch, roll)

BIKE_M0 = BIKE.matrix_world.copy(); BIKE_C0 = BIKE_M0.translation.copy()
BIKE_Z_OFF = BIKE_C0.z - ground_z(BIKE_C0.x, BIKE_C0.y)
_front = -(BIKE_M0.to_3x3() @ Vector((1, 0, 0))); _front.z = 0; _front.normalize()
BIKE_A0 = math.atan2(_front.y, _front.x)          # parked heading of the bike's real front (handlebars)
_seat_xy = BIKE_C0 - _front * 0.35
BIKE_SEAT_H = (ray_top(BIKE, _seat_xy.x, _seat_xy.y) or (BIKE_C0.z + 1.5)) - BIKE_C0.z
log("collision: bike seat %.2f m above the bike origin" % BIKE_SEAT_H)
def bike_rot(yaw, pitch, roll):
    return (Matrix.Rotation(math.radians(yaw), 4, 'Z') @ Matrix.Rotation(math.radians(-pitch), 4, 'Y')
            @ Matrix.Rotation(math.radians(roll), 4, 'X') @ Matrix.Rotation(-BIKE_A0, 4, 'Z'))
def bike_matrix(f):
    st = bike_state(f)
    if st is None: return BIKE_M0
    loc, yaw, pitch, roll = st
    return Matrix.Translation(loc) @ bike_rot(yaw, pitch, roll) @ Matrix.Translation(-BIKE_C0) @ BIKE_M0

def hero(f):
    """per-frame hero description."""
    S = dict(wf=1, mode="place", pos=HOME, yaw=None, lift=0.0, scale=(1, 1, 1), flip=0.0, feet=(0.0, 0.0))
    if f <= 96 or 1105 <= f <= 1248:
        ride = 0.0 if f <= 96 else (1.0 if f <= 1131 else (1.0 - smooth(seg(f, 1131, 1140)) if f < 1140 else 0.0))
        S.update(mode="bike", ride=ride, feet=(lerp(0.0, 0.25, ride), lerp(0.35, 0.1, ride))); return S
    if f <= 216:                                    # S02 porch
        S["yaw"] = yaw_to(HOME, (-15.0, -9.1))
        br = 0.015 * math.sin((f - 97) / 22.0 * TAU) if f <= 140 else 0
        S["scale"] = (1, 1, 1 + br)
        if False:
            perp = Vector((math.cos(S["yaw"] + math.pi / 2), math.sin(S["yaw"] + math.pi / 2)))
            S["pos"] = (HOME[0] + perp.x * 0.4, HOME[1] + perp.y * 0.4)
        return S
    if f <= 360:                                    # S03 the NO + jump
        A = (P[45].x, P[45].y); B = (-15.8, -9.4); yb = BASE_YAW[45]
        if f <= 261: S.update(mode="natural", wf=1 + (f - 217)); return S
        S.update(wf=45, pos=A, yaw=yb)
        if 266 <= f <= 276: S["yaw"] = lerp(yb, 0.0, smooth(seg(f, 266, 276)))
        if f > 276: S["yaw"] = 0.0
        if 277 <= f <= 280:
            t = smooth(seg(f, 277, 280)); S["scale"] = (lerp(1, 1.15, t), lerp(1, 1.15, t), lerp(1, 0.82, t))
        def at(u): return (lerp(A[0], B[0], u), lerp(A[1], B[1], u))
        if 280 < f <= 316:
            u = seg(f, 280, 316)                                   # one continuous arc
            S.update(pos=at(smooth(u)), lift=4.2 * 4 * u * (1 - u), flip=math.radians(360) * smooth(u))
            st = max(0.0, 1 - u / 0.2)                             # stretch on take-off, back to normal in the air
            S["scale"] = (lerp(1, 0.9, st), lerp(1, 0.9, st), lerp(1, 1.15, st)) if u < 0.2 else (1, 1, 1)
        elif f > 316:
            S["pos"] = B
            if f <= 322:
                t = smooth(seg(f, 316, 322)); S["scale"] = (lerp(1.2, 1, t), lerp(1.2, 1, t), lerp(0.78, 1, t))
            if f >= 330: S["yaw"] = lerp(0.0, yaw_to(B, (-15.4, -14.0)), smooth(seg(f, 330, 345)))
        return S
    if f <= 408: S.update(pos=(-16.5, -9.6), yaw=yaw_to((-16.5, -9.6), (-27.3, -6.9))); return S
    if f <= 456: S.update(pos=(-12.7, -5.3), yaw=yaw_to((-12.7, -5.3), (-17.5, -3.2))); return S
    if f <= 528:
        p = Vector((-21.0, -13.2)); back = 0.3 * smooth(seg(f, 490, 494)) if f >= 490 else 0
        S.update(pos=(p.x, p.y - back), yaw=yaw_to(p, (40, 260))); return S
    if f <= 600: S.update(pos=(-15.6, -9.0), yaw=yaw_to((-15.6, -9.0), (-12.2, -12.8))); return S
    G = (-16.5, -9.6)
    if f <= 720:
        spin = 2 * TAU * smooth(seg(f, 648, 684)) if f >= 648 else 0.0
        S.update(pos=G, yaw=yaw_to(G, (-9.4, -14.2)) + spin)
        if f <= 614: s = lerp(1, 6.4, ease_out(seg(f, 601, 610))) if f <= 610 else lerp(6.4, 6.0, smooth(seg(f, 610, 614)))
        elif f < 648: s = 6.0
        else: s = lerp(6.0, 1.0, smooth(seg(f, 648, 662)))
        sz = s * (1 + 0.035 * math.sin((f - 614) / 7.0 * TAU)) if 614 < f < 648 else s
        S["scale"] = (s, s, sz)
        if 625 <= f <= 629: S["lift"] = -0.5 * math.sin(math.pi * seg(f, 625, 629))
        return S
    if f <= 860: S.update(mode="natural", wf=450 + (f - 721)); return S
    CH = (0.4, 0.85)
    if f <= 912: S.update(pos=CH, yaw=yaw_to(CH, (0.4, 3.0)), lift=CHAIR_LIFT, feet=SIT_FEET); return S
    if f <= 990:
        cam_yaw = yaw_to(CH, (0.4, -4.6)); spin = 0.0
        if f <= 925: spin = -1.5 * TAU * (1 - smooth(seg(f, 913, 925)))
        elif 931 <= f <= 950: spin = -TAU * (1 - smooth(seg(f, 931, 950)))
        elif 956 <= f <= 975: spin = -TAU * (1 - smooth(seg(f, 956, 975)))
        S.update(pos=CH, yaw=cam_yaw + spin, lift=CHAIR_LIFT, feet=SIT_FEET); return S
    if f <= 1104:
        cam = yaw_to((4.2, -14.0), (6.0, -18.0))
        S.update(pos=(4.2, -14.0), yaw=cam if f < 1076 else lerp(cam, 0.0, smooth(seg(f, 1076, 1088))))
        if f >= 1088:
            t = min(1.0, seg(f, 1088, 1100)); S["hop"] = t; S["feet"] = (0.25 * smooth(t), 0.1 * smooth(t))
        return S
    # S09 porch ending
    S["yaw"] = yaw_to(HOME, (-17.2, -7.8))
    if f <= 1290: S["yaw"] += math.radians(8) * math.sin(seg(f, 1249, 1290) * 3 * TAU)
    return S

def root_matrix(S, f):
    wf = S["wf"]
    if S["mode"] == "natural": return Matrix.Identity(4)
    Pw = P.get(wf) or walk_loc(wf); base = BASE_YAW.get(wf, 0.0)
    sx, sy, sz = S["scale"]; Sm = Matrix.Diagonal((sx, sy, sz, 1))
    if S["mode"] == "bike":
        loc, yaw, pitch, roll = bike_state(f) if bike_state(f) else (BIKE_C0, 90, 0, 0)
        Rb = bike_rot(yaw, pitch, roll)
        ride = S.get("ride", 0.0)
        off = Vector((0, 0, 0.8)).lerp(Vector((0, 0, BIKE_SEAT_H + 0.22 - HIPS_H)) - _front * 0.35, ride)
        seat = loc + (Rb.to_3x3() @ off)
        Rh = Rb @ Matrix.Rotation(BIKE_A0, 4, 'Z') @ Matrix.Rotation(-base, 4, 'Z')
        return Matrix.Translation(seat) @ Rh @ Sm @ Matrix.Translation(-Pw)
    x, y = S["pos"]; T = Vector((x, y, ground_z(x, y) + FOOT_OFF.get(wf, 0.0) + S["lift"]))
    yaw = S["yaw"] if S["yaw"] is not None else base
    Ry = Matrix.Rotation(yaw - base, 4, 'Z')
    M = Matrix.Translation(T) @ Ry @ Sm @ Matrix.Translation(-Pw)
    if S["flip"]:
        right = Vector((math.cos(yaw - math.pi / 2), math.sin(yaw - math.pi / 2), 0))
        c = T + Vector((0, 0, 1.6))
        M = Matrix.Translation(c) @ Matrix.Rotation(S["flip"], 4, right) @ Matrix.Translation(-c) @ M
    return M

# =====================================================================================
# 3. Rig hierarchy: HERO_ROOT -> (armature, HERO_FEET -> IK_L, IK_R)
# =====================================================================================
sc.frame_set(1)
for n in ("HERO_ROOT", "HERO_FEET", "HERO_AIM", "BIKE_AIM"):
    o = bpy.data.objects.get(n)
    if o: bpy.data.objects.remove(o, do_unlink=True)
ROOT = link(bpy.data.objects.new("HERO_ROOT", None)); ROOT.empty_display_size = 1.5
FEET = link(bpy.data.objects.new("HERO_FEET", None)); FEET.parent = ROOT
for o in (ARM,): o.parent = ROOT; o.matrix_parent_inverse = Matrix.Identity(4)
for o in (IKL, IKR): o.parent = FEET; o.matrix_parent_inverse = Matrix.Identity(4)

# --- bake armature (walk resampled + poses) -------------------------------------------
log("baking hero ...")
frames = range(1, F_END + 1)
states = {f: hero(f) for f in frames}
ARM.animation_data.action = None
act, cb = new_action_for(ARM, "AN_Ep01_Hero")
pose_cache = {f: pose_at(f) for f in frames}
for (path, idx), src in walk_fc.items():
    vals = [src.evaluate(states[f]["wf"]) for f in frames]
    if path.endswith("rotation_quaternion"):
        bone = path.split('"')[1]
        for i, f in enumerate(frames):
            pc = pose_cache[f]
            if bone in pc:
                qw = Quaternion([walk_fc[(path, k)].evaluate(states[f]["wf"]) for k in range(4)])
                q, w = pc[bone]; qq = qw.slerp(q, w) if qw.dot(q) >= 0 else qw.slerp(-q, w)
                vals[i] = qq[idx]
    write_curve(cb, path, idx, vals, group=path.split('"')[1] if '"' in path else "Object")
# bones in poses that the walk doesn't key (e.g. Head) need their own curves
keyed = {p.split('"')[1] for (p, i) in walk_fc if '"' in p}
for bone in {b for q in POSE_Q.values() for b in q} - keyed:
    path = 'pose.bones["%s"].rotation_quaternion' % bone
    vals = [[1, 0, 0, 0] for _ in frames]
    for i, f in enumerate(frames):
        pc = pose_cache[f]
        if bone in pc: q, w = pc[bone]; vals[i] = list(Quaternion((1, 0, 0, 0)).slerp(q, w))
    for k in range(4): write_curve(cb, path, k, [v[k] for v in vals], group=bone)

for o, a in ((IKL, IKL_ACT), (IKR, IKR_ACT)):
    o.animation_data.action = None
    _, cbi = new_action_for(o, "AN_Ep01_" + o.name)
    for (path, idx), src in ik_fc[o.name].items():
        write_curve(cbi, path, idx, [src.evaluate(states[f]["wf"]) for f in frames], group="Object")

# --- bake root + feet + bike ---------------------------------------------------------
_, cbr = new_action_for(ROOT, "AN_Ep01_Root"); _, cbf = new_action_for(FEET, "AN_Ep01_Feet")
_, cbb = new_action_for(BIKE, "AN_Ep01_Bike")
ROOT.rotation_mode = 'QUATERNION'; BIKE.rotation_mode = 'QUATERNION'
rl, rq, rs, fl, bl, bq, bs = [], [], [], [], [], [], []; MS = {}
for f in frames:
    S = states[f]; M = root_matrix(S, f)
    if S.get("hop") is not None:
        t = S["hop"]; Sb = dict(S); Sb.update(mode="bike", ride=1.0, feet=(0.25, 0.1))
        Mb = root_matrix(Sb, f); Pw = P[1]
        fa, fb = M @ Pw, Mb @ Pw                       # where Tej's feet are: standing spot -> bike seat
        _, qa, sa = M.decompose(); _, qb, sb = Mb.decompose()
        if qa.dot(qb) < 0: qb = -qb
        ts = smooth(t)
        feet = fa.lerp(fb, ts) + Vector((0, 0, 1.4 * math.sin(math.pi * t)))
        sc_ = sa.lerp(sb, ts)
        M = (Matrix.Translation(feet) @ qa.slerp(qb, ts).to_matrix().to_4x4()
             @ Matrix.Diagonal((sc_.x, sc_.y, sc_.z, 1)) @ Matrix.Translation(-Pw))
    loc, q, s = M.decompose()
    if rq and rq[-1].dot(q) < 0: q = -q
    rl.append(loc); rq.append(q); rs.append(s); MS[f] = M
    base = BASE_YAW.get(S["wf"], 0.0)
    fwd, up = S["feet"]
    fl.append(Vector((math.cos(base) * fwd, math.sin(base) * fwd, up)))
    bm = bike_matrix(f); l2, q2, s2 = bm.decompose()
    if bq and bq[-1].dot(q2) < 0: q2 = -q2
    bl.append(l2); bq.append(q2); bs.append(s2)
for i in range(3):
    write_curve(cbr, "location", i, [v[i] for v in rl], "Object", 'LINEAR'); write_curve(cbr, "scale", i, [v[i] for v in rs], "Object", 'LINEAR')
    write_curve(cbf, "location", i, [v[i] for v in fl], "Object", 'LINEAR')
    write_curve(cbb, "location", i, [v[i] for v in bl], "Object", 'LINEAR'); write_curve(cbb, "scale", i, [v[i] for v in bs], "Object", 'LINEAR')
for i in range(4):
    write_curve(cbr, "rotation_quaternion", i, [v[i] for v in rq], "Object", 'LINEAR')
    write_curve(cbb, "rotation_quaternion", i, [v[i] for v in bq], "Object", 'LINEAR')
log("hero + bike baked")

# =====================================================================================
# 4. Faces (stepped emotion keys via the existing face system)
# =====================================================================================
EMO = {
 "neutral": (0, 0, 0, 0, 0, []), "happy": (1, 1, 1, 2, 2, []), "laugh": (11, 1, 1, 2, 2, []),
 "big_smile": (10, 1, 1, 2, 2, []), "crying": (9, 6, 6, 5, 5, ["tears"]), "angry": (14, 5, 5, 4, 4, ["anger"]),
 "surprised": (13, 4, 4, 2, 2, ["exclaim"]), "worried": (16, 3, 3, 5, 5, ["sweat"]),
 "sleepy": (18, 11, 11, 1, 1, ["zzz"]), "confused": (16, 4, 4, 2, 4, ["question"]),
 "smug": (12, 11, 11, 2, 4, []), "excited": (10, 8, 8, 2, 2, ["sparkle"]), "wink": (12, 2, 10, 2, 2, ["sparkle"]),
 "dizzy": (16, 9, 9, 5, 5, ["question"]), "blink": (1, 2, 2, 2, 2, []),
 "glitch": (0, 12, 12, 0, 0, []), "vibes": (5, 2, 2, 2, 2, ["note", "sparkle"]),
 "fly_joy": (11, 1, 1, 2, 2, ["hearts", "sparkle"]), "dizzy_sweat": (16, 9, 9, 5, 5, ["sweat"]),
}
FX = ["tears", "blush", "sweat", "anger", "exclaim", "question", "hearts", "sparkle", "zzz", "note"]
FACE_TL = [
 (1, "excited"), (56, "surprised"),
 (97, "neutral"), (118, "happy"), (147, "neutral"), (150, "glitch"), (153, "neutral"), (170, "worried"),
 (217, "neutral"), (262, "angry"), (280, "excited"), (316, "laugh"),
 (361, "excited"), (409, "happy"), (440, "blink"), (443, "happy"), (457, "neutral"), (490, "surprised"),
 (529, "neutral"), (556, "confused"), (576, "crying"), (601, "angry"), (630, "laugh"),
 (661, "laugh"), (672, "happy"), (677, "surprised"), (682, "angry"), (687, "crying"), (692, "big_smile"), (700, "sleepy"),
 (721, "happy"), (770, "blink"), (773, "happy"), (820, "blink"), (823, "happy"),
 (861, "happy"), (905, "big_smile"), (913, "happy"), (925, "worried"), (950, "dizzy"), (975, "vibes"),
 (991, "happy"), (1040, "smug"), (1072, "big_smile"), (1088, "excited"), (1105, "big_smile"), (1135, "surprised"),
 (1151, "surprised"), (1160, "fly_joy"),
 (1249, "dizzy_sweat"), (1295, "happy"), (1369, "excited"), (1430, "wink"), (1437, "big_smile"),
]
fcobj = bpy.data.objects["Face_Control"]; mo = bpy.data.objects["Mouth_Anchor"]
for o in (fcobj, mo):
    if o.animation_data: o.animation_data_clear()
for frame, name in FACE_TL:
    m, el, er, bl_, br, fx = EMO[name]
    vals = {"eye_l": el, "eye_r": er, "brow_l": bl_, "brow_r": br}
    for k in FX: vals["fx_" + k] = 1 if k in fx else 0
    for k, v in vals.items(): fcobj[k] = v; fcobj.keyframe_insert('["%s"]' % k, frame=frame)
    mo["viseme"] = m; mo.keyframe_insert('["viseme"]', frame=frame)
for o in (fcobj, mo):
    for fc in fcurves_of(o.animation_data.action):
        for kp in fc.keyframe_points: kp.interpolation = 'CONSTANT'
log("faces keyed", len(FACE_TL))

# =====================================================================================
# 5. Props
# =====================================================================================
def gz(x, y): return ground_z(x, y)
red = emit_mat("EP_NO", (1, 0.02, 0.02), 1.4)
NO = text_obj("EP_NO", "NO", 2.2, (-18.6, -8.8, gz(-18.6, -8.8) + 15), (90, 0, 0), red, 0.35, align_y='BOTTOM')
g0 = gz(-18.6, -8.8)
for f, z in ((258, g0 + 15), (262, g0), (264, g0 + 0.4), (266, g0)):
    NO.location.z = z; NO.keyframe_insert("location", index=2, frame=f)
NO.rotation_euler.x = math.radians(90); NO.keyframe_insert("rotation_euler", index=0, frame=1)
_fall = [(326 + i, 90 + 88 * (i / 14.0) ** 2) for i in range(15)] + [(341, 170), (343, 176), (345, 172), (347, 178)]
for f, rx in _fall:
    NO.rotation_euler.x = math.radians(rx); NO.keyframe_insert("rotation_euler", index=0, frame=f)
hide_keys(NO, [(258, 360)])

me = bpy.data.meshes.new("EP_Ramp"); gr = gz(13, -12)
v = [(11.5, -13.3, gr), (14.5, -13.3, gr), (14.5, -10.7, gr), (11.5, -10.7, gr), (14.5, -13.3, gr + 1.5), (14.5, -10.7, gr + 1.5)]
me.from_pydata(v, [], [(0, 1, 2, 3), (0, 4, 5, 3), (1, 4, 0), (2, 3, 5), (1, 2, 5, 4)])
RAMP = link(bpy.data.objects.new("EP_Ramp", me))
cabin_mat = next((m for m in bpy.data.objects["Campsite_Main"].data.materials if m), None)
me.materials.append(emit_mat("EP_RampWood", (0.42, 0.24, 0.1), 0.0))

SIGN_POS = Vector((-24.2, -6.9, 12.3))
cyan = emit_mat("EP_SignCyan", (0.1, 0.9, 1.0), 0.0); mag = emit_mat("EP_SignMag", (1.0, 0.15, 0.8), 0.0)
for _m in (cyan, mag): _m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.04, 0.04, 0.05, 1)
_sg = [text_obj("EP_Sign_Name", "NOT JUST TEJ", 1.5, SIGN_POS, (90, 0, 90), cyan),
       text_obj("EP_Sign_Handle", "@notjusttej", 1.2, SIGN_POS + Vector((0, 0, -1.75)), (90, 0, 90), mag)]
for _o in _sg: hide_keys(_o, [(1249, F_END)])
post_mat = emit_mat("EP_SignPost", (0.15, 0.1, 0.07), 0.0)
bpy.context.view_layer.update()
_bw = max(o.dimensions.x for o in _sg) + 1.4; _bh = 1.5 + 1.2 + 1.2; _bc = SIGN_POS + Vector((-0.28, 0, -0.85))
board = box("EP_SignBoard", (0.18, _bw, _bh), _bc, emit_mat("EP_SignWood", (0.09, 0.055, 0.035), 0.0))
_frame_mat = emit_mat("EP_SignFrame", (0.1, 0.9, 1.0), 0.0)
_fr = [box("EP_SignFrameT", (0.22, _bw + 0.2, 0.12), _bc + Vector((0, 0, _bh / 2)), _frame_mat),
       box("EP_SignFrameB", (0.22, _bw + 0.2, 0.12), _bc + Vector((0, 0, -_bh / 2)), _frame_mat),
       box("EP_SignFrameL", (0.22, 0.12, _bh), _bc + Vector((0, -_bw / 2, 0)), _frame_mat),
       box("EP_SignFrameR", (0.22, 0.12, _bh), _bc + Vector((0, _bw / 2, 0)), _frame_mat)]
for o in [board] + _fr: hide_keys(o, [(1249, F_END)])
_post_bottom = 7.6
for dy in (-_bw / 2 + 0.7, _bw / 2 - 0.7):
    _ph = (_bc.z - _bh / 2) - _post_bottom
    hide_keys(box("EP_SignPost", (0.18, 0.18, _ph), Vector((_bc.x, dy + _bc.y, _post_bottom + _ph / 2)), post_mat), [(1249, F_END)])
for mat in (cyan, mag, _frame_mat):
    sock = mat.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]
    for f, v in ((1, 0.0), (1369, 6.0), (1371, 0.0), (1375, 6.0), (1377, 0.0), (1381, 6.0)):
        sock.default_value = v; sock.keyframe_insert("default_value", frame=f)
    for fc in fcurves_of(mat.node_tree.animation_data.action):
        for kp in fc.keyframe_points: kp.interpolation = 'CONSTANT'
neon = link(bpy.data.objects.new("EP_SignGlow", bpy.data.lights.new("EP_SignGlow", 'POINT')))
neon.location = SIGN_POS + Vector((1.5, 0, -0.5)); neon.data.color = (0.5, 0.6, 1.0); neon.data.shadow_soft_size = 2
for f, e in ((1, 0), (1381, 0), (1382, 600)): neon.data.energy = e; neon.data.keyframe_insert("energy", frame=f)

white = emit_mat("EP_Day1", (1, 1, 1), 5.0)
_dp = fly_pos(1212); d1 = text_obj("EP_Day1", "DAY ONE", 2.6, _dp, (0, 0, 0), white, 0.3)
d1.rotation_mode = 'QUATERNION'; d1.rotation_quaternion = (Vector((8.0, 11.0, 18.0)) - _dp).to_track_quat('Z', 'Y')
hide_keys(d1, [(1151, 1248)])
d1o = text_obj("EP_Day1_Open", "DAY ONE", 3.2, (28.6, 30.4, 30.2), (127, 0, 0), white, 0.3); hide_keys(d1o, [(1, 96)])

dark = emit_mat("EP_LaptopBody", (0.05, 0.05, 0.06), 0.0); scr = emit_mat("EP_LaptopScreen", (0.3, 0.6, 1.0), 3.0)
gl = gz(-14.5, -7.6)
lap_piv = link(bpy.data.objects.new("EP_LaptopPivot", None)); lap_piv.location = (-14.5, -7.6, gl)
lap_piv.rotation_euler.z = math.atan2(-12.8 + 7.6, -12.2 + 14.5) + math.pi / 2      # screen faces the S05a camera
lap = [box("EP_Laptop", (1.1, 0.75, 0.06), (0, 0, 0.03), dark),
       box("EP_LaptopScreen", (1.1, 0.05, 0.72), (0, 0.37, 0.42), scr)]
lap[1].rotation_euler.x = math.radians(-12)
sad = text_obj("EP_LaptopSad", ":(", 0.42, (0, 0.33, 0.45), (78, 0, 0), emit_mat("EP_LaptopSadMat", (1, 1, 1), 4.0), 0.02)
lap.append(sad)
for o in lap: o.parent = lap_piv; hide_keys(o, [(529, F_END)])
ss = scr.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]
ss.default_value = 3.0; ss.keyframe_insert("default_value", frame=1)
for f in range(576, 601, 3):
    ss.default_value = 0.3 if (f // 3) % 2 else 3.0; ss.keyframe_insert("default_value", frame=f)
ss.default_value = 0.0; ss.keyframe_insert("default_value", frame=601)
for fc in fcurves_of(scr.node_tree.animation_data.action):
    for kp in fc.keyframe_points: kp.interpolation = 'CONSTANT'

# bike lights (parented to the bike) - create while parked
sc.frame_set(500); bpy.context.view_layer.update()
def child_light(name, kind, local, energy_keys, color, rot=None):
    o = link(bpy.data.objects.new(name, bpy.data.lights.new(name, kind)))
    o.data.color = color; o.parent = BIKE; o.location = local
    if rot: o.rotation_euler = rot
    if kind == 'SPOT': o.data.spot_size = math.radians(45)
    for f, e in energy_keys: o.data.energy = e; o.data.keyframe_insert("energy", frame=f)
    for fc in fcurves_of(o.data.animation_data.action):
        for kp in fc.keyframe_points: kp.interpolation = 'CONSTANT'
    return o
inv = BIKE.matrix_world.inverted()
child_light("EP_EngineGlow", 'POINT', inv @ (BIKE_C0 + Vector((0, 0, 0.4))), [(1, 300), (97, 0), (1105, 300), (1249, 0)], (1, 0.45, 0.15))
# bike model front is +Y in its own space: spot looks along -Z -> rotate -90 about X to face +Y
hl = child_light("EP_Headlight", 'SPOT', Vector((0, 0, 0)), [(1, 800), (97, 0), (1068, 800), (1249, 0)], (0.85, 0.9, 1.0))
hl.matrix_world = Matrix.Translation(BIKE_C0 + _front * 2.1 + Vector((0, 0, 1.0))) @ _front.to_track_quat('-Z', 'Y').to_matrix().to_4x4()

# laptop smoke + hair smoke (copies of the campfire smoke settings)
def smoke_emitter(name, loc, start, end, count, parent_bone=None):
    me = bpy.data.meshes.new(name); me.from_pydata([(-.15, -.15, 0), (.15, -.15, 0), (.15, .15, 0), (-.15, .15, 0)], [], [(0, 1, 2, 3)])
    o = link(bpy.data.objects.new(name, me))
    o.matrix_world = Matrix.Translation(loc)
    if parent_bone:
        mw = o.matrix_world.copy(); o.parent = ARM; o.parent_type = 'BONE'; o.parent_bone = parent_bone; o.matrix_world = mw
    ps = o.modifiers.new("smoke", 'PARTICLE_SYSTEM').particle_system
    st = bpy.data.particles["PS_Smoke_Campsite_Main"].copy(); st.name = "PS_" + name
    st.frame_start, st.frame_end, st.count, st.lifetime = start, end, count, 50
    ps.settings = st; o.hide_render = False
    o.display_type = 'WIRE'; o.visible_camera = False
    return o
smoke_emitter("EP_LaptopSmoke", Vector((-14.5, -7.4, gl + 0.9)), 586, 640, 40)
# exhaust puff when the engine starts
sc.frame_set(500); bpy.context.view_layer.update()
_ex = smoke_emitter("EP_BikeExhaust", BIKE_C0 + _front * -2.1 + Vector((0, 0, 0.6)), 1098, 1128, 30)
_mw = _ex.matrix_world.copy(); _ex.parent = BIKE; _ex.matrix_world = _mw
sc.frame_set(1249); bpy.context.view_layer.update()
head_top = ARM.matrix_world @ ARM.pose.bones["mixamorig:HeadTop_End"].head
smoke_emitter("EP_HairSmoke", head_top + Vector((0, 0, 0.2)), 1240, 1320, 50, parent_bone="mixamorig:HeadTop_End")

# campfire particles: last the whole video
for n in ("PS_Ember_Campsite_Main", "PS_Ember_Studio", "PS_Smoke_Campsite_Main", "PS_Smoke_Studio"):
    st = bpy.data.particles[n]
    if st.frame_end < F_END + 60:
        st.count = int(st.count * (F_END + 220) / (st.frame_end - st.frame_start)); st.frame_end = F_END + 60
log("props built")


# =====================================================================================
# 5b. Office chair: split from the studio model so it can spin with Tej (S07a)
# =====================================================================================
import bmesh
studio = bpy.data.objects["Studio_Creator_Office"]
CH = (0.4, 0.85)
old = bpy.data.objects.get("EP_Chair")
if not old:
    def islands(bm):
        seen = set(); out = []
        for fa in bm.faces:
            if fa.index in seen: continue
            st = [fa]; isl = []
            while st:
                x = st.pop()
                if x.index in seen: continue
                seen.add(x.index); isl.append(x)
                for e in x.edges: st.extend(e.link_faces)
            out.append(isl)
        return out
    mwS = studio.matrix_world
    bm = bmesh.new(); bm.from_mesh(studio.data); bm.faces.ensure_lookup_table()
    chair_idx = set()
    for isl in islands(bm):
        pts = [mwS @ v.co for fa in isl for v in fa.verts]
        c = sum(pts, Vector()) / len(pts)
        if math.hypot(c.x - CH[0], c.y - CH[1]) < 1.2 and c.z < 3.8: chair_idx |= {fa.index for fa in isl}
    bm.free()
    chair = link(bpy.data.objects.new("EP_Chair", studio.data.copy())); chair.matrix_world = mwS
    for ob, keep_chair in ((chair, True), (studio, False)):
        b2 = bmesh.new(); b2.from_mesh(ob.data); b2.faces.ensure_lookup_table()
        kill = [fa for fa in b2.faces if (fa.index in chair_idx) != keep_chair]
        bmesh.ops.delete(b2, geom=kill, context='FACES'); b2.to_mesh(ob.data); b2.free(); ob.data.update()
    log("chair faces", len(chair_idx))
else:
    chair = old
piv = link(bpy.data.objects.new("EP_ChairPivot", None)); piv.location = (CH[0], CH[1], 0)
bpy.context.view_layer.update(); mwc = chair.matrix_world.copy(); chair.parent = piv; chair.matrix_world = mwc
desk_yaw = math.atan2(3.0 - CH[1], 0.4 - CH[0])
for f in range(861, 1000):
    st = states[f]
    piv.rotation_euler.z = (st["yaw"] - desk_yaw) if (913 <= f <= 990 and st["yaw"] is not None) else (piv.rotation_euler.z if f > 990 else 0.0)
    piv.keyframe_insert("rotation_euler", index=2, frame=f)

# =====================================================================================
# 6. Lights + moon
# =====================================================================================
def light_keys(name, base_e, base_c, events):
    """events: list of (frame, energy or None, color or None). CONSTANT steps. Base restored by caller events."""
    d = bpy.data.objects[name].data
    for f, e, c in events:
        if e is not None: d.energy = e; d.keyframe_insert("energy", frame=f)
        if c is not None: d.color = c; d.keyframe_insert("color", frame=f)
    for fc in fcurves_of(d.animation_data.action):
        if fc.data_path in ("energy", "color"):
            for kp in fc.keyframe_points:
                if kp.co[0] > 2.5: kp.interpolation = 'CONSTANT'
ORANGE, LANT = (1, 0.5, 0.17), (1, 0.72, 0.38)
PARTY = [(1, 0.1, 0.8), (0.1, 0.9, 1), (0.5, 1, 0.1)]
fire_ev = [(1, 2200, ORANGE), (262, 3080, (1, 0.05, 0.03)), (280, 2200, ORANGE),
           (413, 2600, None), (420, 2860, None), (432, 2200, None)]
lant_ev = [(1, 320, LANT), (97, 450, None), (217, 320, None)]
for f in range(576, 601, 3):
    on = (f // 3) % 2 == 0
    fire_ev.append((f, 2200 if on else 440, None)); lant_ev.append((f, 320 if on else 64, None))
fire_ev.append((601, 2200, None)); lant_ev.append((601, 320, None))
for i, f in enumerate(range(601, 715, 6)):
    fire_ev.append((f, None, PARTY[i % 3])); lant_ev.append((f, None, PARTY[(i + 1) % 3]))
fire_ev += [(715, 2200, ORANGE), (1249, 2640, None)]
lant_ev += [(715, 320, LANT), (1249, 450, None)]
light_keys("Fire_Camp_Main", 2200, ORANGE, fire_ev)
light_keys("Lantern_Main", 320, LANT, lant_ev)
light_keys("Screen_Glow", 1800, None, [(1, 1800, None), (800, 1800, None), (860, 2500, None)])
sg = bpy.data.objects["Screen_Glow"].data
for fc in fcurves_of(sg.animation_data.action):
    for kp in fc.keyframe_points:
        if 799 < kp.co[0] < 861: kp.interpolation = 'LINEAR'
ml = bpy.data.objects["Moon_Light"].data
for f, e in ((1, 9), (97, 5), (488, 5), (494, 9), (529, 5), (1151, 9), (1249, 5)):
    ml.energy = e; ml.keyframe_insert("energy", frame=f)
for fc in fcurves_of(ml.animation_data.action):
    for kp in fc.keyframe_points: kp.interpolation = 'LINEAR' if 487 < kp.co[0] < 495 else 'CONSTANT'
for n in ("Moon", "Moon_Glow"):
    o = bpy.data.objects[n]; s0 = o.scale.copy()
    if o.animation_data: o.animation_data_clear()
    for f, k, interp in ((1, 3, 'CONSTANT'), (97, 1, 'CONSTANT'), (486, 1, 'LINEAR'), (500, 4.2, 'LINEAR'),
                         (508, 4.0, 'CONSTANT'), (529, 1, 'CONSTANT'), (1151, 3, 'CONSTANT'), (1249, 1, 'CONSTANT')):
        o.scale = s0 * k; o.keyframe_insert("scale", frame=f)
    for fc in fcurves_of(o.animation_data.action):
        for kp in fc.keyframe_points: kp.interpolation = 'LINEAR' if 485 < kp.co[0] < 507 else 'CONSTANT'
    o.scale = s0
log("lights + moon keyed")

# =====================================================================================
# 7. Cameras (one per shot, bound to markers)
# =====================================================================================
sc.frame_set(1)
aimH = link(bpy.data.objects.new("HERO_AIM", None)); aimH.parent = ARM; aimH.parent_type = 'BONE'; aimH.parent_bone = "mixamorig:Spine2"
bpy.context.view_layer.update(); aimH.matrix_world = Matrix.Translation(ARM.matrix_world @ ARM.pose.bones["mixamorig:Spine2"].head)
sc.frame_set(500); bpy.context.view_layer.update()
aimB = link(bpy.data.objects.new("BIKE_AIM", None)); aimB.parent = BIKE
aimB.matrix_world = Matrix.Translation(BIKE.matrix_world.translation + Vector((0, 0, 1.6)))
aimB.matrix_parent_inverse = Matrix.Identity(4); aimB.location = BIKE_M0.inverted() @ (BIKE_C0 + Vector((0, 0, 1.6))); sc.frame_set(1)

def arc(c, p0, p1, n, z0, z1):
    a0 = math.atan2(p0[1] - c[1], p0[0] - c[0]); a1 = math.atan2(p1[1] - c[1], p1[0] - c[0])
    r0 = math.hypot(p0[0] - c[0], p0[1] - c[1]); r1 = math.hypot(p1[0] - c[0], p1[1] - c[1])
    return [(c[0] + lerp(r0, r1, i / n) * math.cos(lerp(a0, a1, i / n)), c[1] + lerp(r0, r1, i / n) * math.sin(lerp(a0, a1, i / n)), lerp(z0, z1, i / n)) for i in range(n + 1)]

# shot: id, start, loc keys [(f, xyz, interp)], aim ('HERO'|'BIKE'| [(f, xyz)]), lens keys [(f, mm, interp)], shake [(a,b,amp,scale)], dof
o04a = arc((-26.0, -7.5), (-15.0, -17.0), (-28.5, -22.5), 4, 11.5, 15.0)
o07b = arc((4.6, -12.6), (3.47, -19.0), (9.9, -16.3), 4, 2.2, 2.6)
SH = [
 ("S01", 1, [(1, (27.0, 10.5, 18.5), 'BEZIER'), (56, (29.5, 38.9, 31.5), 'CONSTANT')], "BIKE", [(1, 30, 'LINEAR'), (56, 35, 'BEZIER'), (68, 62, 'BEZIER')], [], None),
 ("S02", 97, [(97, (-15.0, -9.1, 2.6), 'BEZIER'), (216, (-17.0, -8.3, 2.6), 'BEZIER')], [(97, (-20.3, -7.0, 2.6)), (216, (-20.3, -7.0, 2.6))],
        [(97, 30, 'CONSTANT')], [], None),
 ("S03", 217, [(217, (-20.6, -14.2, 1.6), 'BEZIER'), (262, (-20.0, -14.4, 1.7), 'BEZIER'), (280, (-19.4, -14.3, 1.8), 'BEZIER'),
               (298, (-17.8, -14.2, 2.6), 'BEZIER'), (316, (-15.9, -14.0, 1.8), 'BEZIER'), (360, (-15.4, -14.0, 1.9), 'BEZIER')],
        "HERO", [(217, 24, 'CONSTANT'), (262, 22, 'CONSTANT'), (280, 24, 'LINEAR'), (345, 26, 'LINEAR'), (360, 26, 'CONSTANT')], [(316, 324, 0.15, 3)], None),
 ("S04a", 361, [(361 + i * 12 if i < 4 else 408, p, 'BEZIER') for i, p in enumerate(o04a)], [(361, (-24.5, -7.5, 3.0)), (408, (-26.0, -7.5, 3.0))], [(361, 24, 'CONSTANT')], [], None),
 ("S04b", 409, [(409, (-21.8, -8.8, 1.6), 'BEZIER'), (456, (-21.0, -8.3, 1.6), 'BEZIER')], [(409, (-14.0, -3.4, 1.9)), (456, (-14.0, -3.3, 1.9))], [(409, 24, 'LINEAR'), (456, 27, 'LINEAR')], [], None),
 ("S04c", 457, [(457, (-21.6, -16.3, 1.2), 'LINEAR'), (487, (-21.7, -16.6, 1.2), 'LINEAR'), (528, (-22.0, -18.9, 1.2), 'LINEAR')], [(457, (-19.8, -6.0, 7.0))],
        [(457, 22, 'LINEAR'), (487, 22.5, 'LINEAR'), (528, 40, 'LINEAR')], [], None),
 ("S05a", 529, [(529, (-12.2, -12.8, 2.5), 'BEZIER'), (600, (-12.5, -12.5, 2.5), 'BEZIER')], [(529, (-15.2, -8.6, 2.1))], [(529, 30, 'LINEAR'), (600, 34, 'LINEAR')], [(576, 600, 0.2, 4)], None),
 ("S05c", 601, [(601, (-9.4, -14.2, 0.6), 'BEZIER'), (647, (-9.4, -14.2, 0.6), 'BEZIER'), (692, (-12.8, -14.6, 2.8), 'BEZIER')],
        [(601, (-16.0, -9.8, 3.5)), (614, (-16.5, -9.6, 11.0)), (647, (-16.5, -9.6, 11.0)), (692, (-16.2, -9.4, 2.2))],
        [(601, 18, 'BEZIER'), (647, 18, 'BEZIER'), (692, 26, 'BEZIER')], [(624, 631, 0.3, 3), (648, 690, 0.1, 4)], None),
 ("S06a", 721, [(721, (-9.6, -11.2, 3.6), 'BEZIER'), (790, (-5.8, -10.2, 3.2), 'BEZIER'), (860, (-2.0, -9.8, 4.2), 'BEZIER')],
        [(721, (-2.5, -7.0, 2.4)), (790, (0.0, -6.0, 2.4)), (860, (1.5, -2.0, 2.2))], [(721, 28, 'CONSTANT')], [(721, 860, 0.03, 20)], None),
 ("S06b", 861, [(861, (0.6, -0.8, 7.5), 'BEZIER'), (885, (4.2, 1.0, 5.0), 'BEZIER'), (912, (4.4, 2.0, 3.3), 'BEZIER')],
        [(861, (0.4, 1.2, 1.5)), (885, (0.4, 1.3, 2.2)), (912, (0.4, 0.85, 2.5))], [(861, 30, 'LINEAR'), (885, 30, 'LINEAR'), (912, 30, 'LINEAR')], [], [(861, 7.5), (885, 4.5), (905, 4.2)]),
 ("S07a", 913, [(913, (0.4, -4.6, 3.0), 'CONSTANT')], [(913, (0.4, 0.5, 2.2)), (925, (0.4, 0.5, 2.4))],
        [(913, 28, 'BEZIER'), (990, 40, 'BEZIER')], [], None),
 ("S07b", 991, [(991 + i * 24, p, 'LINEAR') for i, p in enumerate(o07b)] + [(1104, o07b[-1], 'LINEAR')], [(991, (4.4, -13.0, 2.4)), (1087, (4.4, -13.0, 2.4)), (1096, (4.5, -12.5, 3.8)), (1104, (4.5, -12.2, 3.3))], [(991, 30, 'CONSTANT')], [], None),
 ("S08a", 1105, [(1105, (-1.2, -14.5, 1.2), 'BEZIER'), (1131, (6.5, -15.0, 1.6), 'BEZIER'), (1150, (9.0, -13.6, 2.2), 'BEZIER')], "BIKE", [(1105, 22, 'LINEAR'), (1131, 24, 'LINEAR'), (1150, 32, 'LINEAR')], [(1131, 1137, 0.08, 2)], None),
 ("S08b", 1151, [(1151, (9.05, -13.55, 2.3), 'BEZIER'), (1166, (12.0, -12.5, 11.0), 'BEZIER'), (1205, (6.0, 8.0, 17.0), 'BEZIER'), (1248, (18.0, 26.0, 22.0), 'BEZIER')], "BIKE",
        [(1151, 32, 'LINEAR'), (1166, 28, 'LINEAR'), (1205, 30, 'LINEAR'), (1248, 30, 'LINEAR')], [], None),
 ("S09", 1249, [(1249, (-17.2, -7.8, 2.75), 'BEZIER'), (1440, (-11.8, -8.7, 2.3), 'BEZIER')], [(1249, (-20.3, -7.0, 2.7)), (1440, (-21.5, -7.0, 6.6))],
        [(1249, 45, 'BEZIER'), (1330, 36, 'BEZIER'), (1440, 26, 'BEZIER')], [(1249, 1440, 0.025, 25)], None),
]
for o in [o for o in bpy.data.objects if o.name.startswith(("SHOT_", "AIM_"))]: bpy.data.objects.remove(o, do_unlink=True)
for sid, start, lk, aim, lens, shake, dof in SH:
    cam = link(bpy.data.objects.new("SHOT_" + sid, bpy.data.cameras.new("SHOT_" + sid)))
    cam.data.sensor_fit = 'AUTO'; cam.data.sensor_width = 36; cam.data.clip_end = 2000
    for f, p, interp in lk:
        cam.location = p; cam.keyframe_insert("location", frame=f)
    for fc in fcurves_of(cam.animation_data.action):
        for kp, (_, _, interp) in zip(fc.keyframe_points, lk): kp.interpolation = interp
        for a, b, amp, scl in shake:
            nm = fc.modifiers.new('NOISE'); nm.strength = amp * 2; nm.scale = scl; nm.phase = hash(sid) % 50 + fc.array_index * 7
            nm.use_restricted_range = True; nm.frame_start = a; nm.frame_end = b; nm.blend_in = min(3, (b - a) / 3); nm.blend_out = min(4, (b - a) / 3)
    for f, mm, interp in lens:
        cam.data.lens = mm; cam.data.keyframe_insert("lens", frame=f)
    for fc in fcurves_of(cam.data.animation_data.action):
        if fc.data_path != "lens": continue          # never touch the camera's movement curves
        for kp, (_, _, interp) in zip(fc.keyframe_points, lens): kp.interpolation = interp
    if dof:
        cam.data.dof.use_dof = True; cam.data.dof.aperture_fstop = 2.8
        for f, d in dof: cam.data.dof.focus_distance = d; cam.data.dof.keyframe_insert("focus_distance", frame=f)
    tgt = aimH if aim == "HERO" else aimB if aim == "BIKE" else None
    if tgt is None:
        tgt = link(bpy.data.objects.new("AIM_" + sid, None))
        for f, p in aim: tgt.location = p; tgt.keyframe_insert("location", frame=f)
    c = cam.constraints.new('TRACK_TO'); c.target = tgt; c.track_axis = 'TRACK_NEGATIVE_Z'; c.up_axis = 'UP_Y'
    m = sc.timeline_markers.new(sid, frame=start); m.camera = cam
sc.camera = bpy.data.objects["SHOT_S01"]
log("cameras", len(SH))
# =====================================================================================
# 7b. Character fill light (between the active camera and Tej's face),
#     bike rim light, motion blur on the fast moments
# =====================================================================================
marks_f = sorted(((m.frame, m.camera) for m in sc.timeline_markers), key=lambda x: x[0])
def cam_of(f):
    c = marks_f[0][1]
    for fr, cm in marks_f:
        if fr <= f: c = cm
    return c
fill = link(bpy.data.objects.new("EP_FillLight", bpy.data.lights.new("EP_FillLight", 'POINT')))
fd = fill.data; fd.color = (1.0, 0.9, 0.8); fd.shadow_soft_size = 1.2; fd.use_shadow = False
fd.use_custom_distance = True; fd.cutoff_distance = 4.0
_, cbfill = new_action_for(fill, "AN_Ep01_Fill")
flocs = []
for f in frames:
    cam = cam_of(f); cfc = {fc.array_index: fc for fc in fcurves_of(cam.animation_data.action) if fc.data_path == "location"}
    cp = Vector([cfc[i].evaluate(f) for i in range(3)])
    M = MS[f]; scl = sum(M.to_scale()) / 3.0
    head = M @ (walk_loc(states[f]["wf"]) + Vector((0, 0, 2.5)))
    d = cp - head; dist = d.length; d.normalize()
    flocs.append(head + d * min(1.6 * scl, dist * 0.5) + Vector((0, 0, 0.4 * scl)))
    if 598 <= f <= 664 or f in (97, F_END):
        fd.energy = 80 * scl; fd.keyframe_insert("energy", frame=f)
        fd.cutoff_distance = 4.0 * scl; fd.keyframe_insert("cutoff_distance", frame=f)
for i in range(3): write_curve(cbfill, "location", i, [v[i] for v in flocs], "Object")
fd.energy = 0.0; fd.keyframe_insert("energy", frame=1)          # opening stays a pure silhouette (as in v2)
for fc in fcurves_of(fd.animation_data.action):
    for kp in fc.keyframe_points:
        if kp.co[0] < 97: kp.interpolation = 'CONSTANT'

rim = link(bpy.data.objects.new("EP_BikeRim", bpy.data.lights.new("EP_BikeRim", 'SPOT')))
rim.data.color = (0.6, 0.75, 1.0); rim.data.spot_size = math.radians(70)
rim.location = (5.0, -8.6, 3.4); rim.rotation_mode = 'QUATERNION'
rim.rotation_quaternion = (Vector((4.5, -12.0, 1.0)) - rim.location).to_track_quat('-Z', 'Y')
for f, e in ((1, 0), (991, 1500), (1105, 0)): rim.data.energy = e; rim.data.keyframe_insert("energy", frame=f)
for fc in fcurves_of(rim.data.animation_data.action):
    for kp in fc.keyframe_points: kp.interpolation = 'CONSTANT'
hl_d = bpy.data.objects["EP_Headlight"].data
for fc in fcurves_of(hl_d.animation_data.action):
    for kp in fc.keyframe_points:
        if kp.co[1] > 0: kp.co[1] = 2500
sc.render.use_motion_blur = True
for f, v in ((1, 0.25), (54, 0.0), (280, 0.3), (317, 0.0), (601, 0.25), (700, 0.0), (913, 0.25), (988, 0.0), (1088, 0.2), (1246, 0.0)):
    sc.render.motion_blur_shutter = v; sc.keyframe_insert(data_path="render.motion_blur_shutter", frame=f)
for fc in fcurves_of(sc.animation_data.action):
    if "motion_blur" in fc.data_path:
        for kp in fc.keyframe_points: kp.interpolation = 'CONSTANT'
log("fill light + rim + motion blur")


# =====================================================================================
# 8. Grass: grow only where some shot camera looks (restores full grass first)
# =====================================================================================
from bpy_extras.object_utils import world_to_camera_view
ter = bpy.data.objects["Mountain_Terrain"]; vg = ter.vertex_groups["grass"]; mw = ter.matrix_world
full = [v.index for v in ter.data.vertices for g in v.groups if g.group == vg.index and g.weight > 0.5]
co = {i: mw @ ter.data.vertices[i].co for i in full}
marks = sorted(((m.frame, m.camera) for m in sc.timeline_markers), key=lambda x: x[0])
def cam_at(f):
    c = marks[0][1]
    for fr, cm in marks:
        if fr <= f: c = cm
    return c
seen = set()
for f in range(1, F_END + 1, 3):
    sc.frame_set(f); cam = cam_at(f); sc.camera = cam; cp = cam.matrix_world.translation
    for i, p in co.items():
        if i in seen or (p - cp).length > 70: continue
        x, y, z = world_to_camera_view(sc, cam, p)
        if z > 0 and -0.2 <= x <= 1.2 and -0.2 <= y <= 1.2: seen.add(i)
# no grass under the ramp / NO letters / laptop
for i in list(seen):
    p = co[i]
    if (11 <= p.x <= 15 and -14 <= p.y <= -10) or (math.hypot(p.x + 18.6, p.y + 8.8) < 2.0): seen.discard(i)
vg.add([i for i in full if i not in seen], 0.0, 'REPLACE')
log("grass kept", len(seen), "of", len(full))

# =====================================================================================
# 9. Render settings + save
# =====================================================================================
sc.camera = bpy.data.objects["SHOT_S01"]; sc.frame_set(1)
sc.render.image_settings.file_format = 'PNG'
sc.render.filepath = r"D:\new_2_video\Renders\ep01_frames\frame_"
bpy.ops.wm.save_as_mainfile(filepath=OUT_BLEND, compress=True)
log("SAVED", OUT_BLEND)
