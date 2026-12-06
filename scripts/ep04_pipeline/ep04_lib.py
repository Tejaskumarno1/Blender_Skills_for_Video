"""Shared animation library for Ep04 (exec'd by the build/test scripts):
 - scene object helpers (materials, boxes, cylinders, text)
 - Blender-5 layered-action curve writing
 - a direction-based pose solver for the Mixamo rigs (same idea as the Ep03 pose_quats_for)
 - a gesture pose library, a foot-locked procedural FK walk cycle, and smooth path following
"""
import bpy, bmesh, math
from mathutils import Vector, Matrix, Quaternion
from bpy_extras import anim_utils
D = bpy.data; sc = bpy.context.scene
TAU = 2 * math.pi
FPS = 24

def smooth(t): t = max(0.0, min(1.0, t)); return t * t * (3 - 2 * t)
def lerp(a, b, t): return a + (b - a) * t
def seg(f, a, b): return (f - a) / float(b - a)
def F(t):
    """'m:ss' or seconds (float) -> frame number (frame 1 = 0:00)."""
    if isinstance(t, str):
        m, s = t.split(":"); t = int(m) * 60 + float(s)
    return int(round(t * FPS)) + 1

# ---------------------------------------------------------------- scene object helpers
def mat(name, rgb, rough=0.5, emit=0.0, metallic=0.0):
    m = D.materials.get(name)
    if m: return m
    m = D.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*rgb, 1); b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metallic
    if emit:
        b.inputs["Emission Color"].default_value = (*rgb, 1); b.inputs["Emission Strength"].default_value = emit
    return m
def box(name, x0, x1, y0, y1, z0, z1, material, parent=None):
    me = D.meshes.new(name)
    v = [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0), (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)]
    f = [(0, 1, 2, 3), (4, 7, 6, 5), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)]
    me.from_pydata(v, [], f); me.materials.append(material)
    o = D.objects.new(name, me); sc.collection.objects.link(o)
    if parent: o.parent = parent
    return o
def cyl(name, x, y, z0, z1, radius, material, segs=16, parent=None):
    me = D.meshes.new(name); bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=segs, radius1=radius, radius2=radius, depth=z1 - z0)
    bm.to_mesh(me); bm.free(); me.materials.append(material)
    o = D.objects.new(name, me); sc.collection.objects.link(o); o.location = (x, y, (z0 + z1) / 2)
    if parent: o.parent = parent
    return o
def torus(name, major, minor, material, parent=None):
    me = D.meshes.new(name); bm = bmesh.new()
    segs, rsegs = 40, 8
    verts = []
    for i in range(segs):
        a = TAU * i / segs
        for j in range(rsegs):
            b = TAU * j / rsegs
            r = major + minor * math.cos(b)
            verts.append(bm.verts.new((r * math.cos(a), r * math.sin(a), minor * math.sin(b))))
    for i in range(segs):
        for j in range(rsegs):
            a0, a1 = i, (i + 1) % segs; b0, b1 = j, (j + 1) % rsegs
            bm.faces.new((verts[a0 * rsegs + b0], verts[a1 * rsegs + b0], verts[a1 * rsegs + b1], verts[a0 * rsegs + b1]))
    bm.to_mesh(me); bm.free(); me.materials.append(material)
    o = D.objects.new(name, me); sc.collection.objects.link(o)
    if parent: o.parent = parent
    return o
def txt(name, body, size, loc, rot, material, extrude=0.01, parent=None):
    cu = D.curves.new(name, 'FONT'); cu.body = body; cu.size = size
    cu.align_x = 'CENTER'; cu.align_y = 'CENTER'; cu.extrude = extrude; cu.materials.append(material)
    o = D.objects.new(name, cu); sc.collection.objects.link(o); o.location = loc; o.rotation_euler = rot
    if parent: o.parent = parent
    return o
def grp(name, loc, s=1.0, rot=(0, 0, 0), parent=None):
    e = D.objects.new(name, None); sc.collection.objects.link(e); e.location = loc; e.scale = (s, s, s); e.rotation_euler = rot
    if parent: e.parent = parent
    return e

# ---------------------------------------------------------------- Blender 5 action writing
def fcurves_of(action):
    out = []
    for layer in action.layers:
        for strip in layer.strips:
            for cb in strip.channelbags: out += list(cb.fcurves)
    return out
def new_action_for(obj, name):
    if obj.animation_data: obj.animation_data_clear()
    act = D.actions.new(name); slot = act.slots.new(id_type='OBJECT', name=obj.name)
    obj.animation_data_create(); obj.animation_data.action = act; obj.animation_data.action_slot = slot
    return act, anim_utils.action_ensure_channelbag_for_slot(act, slot)
def write_curve(cb, path, index, values, group="", interp='LINEAR', start=1):
    fc = cb.fcurves.find(path, index=index) or cb.fcurves.new(path, index=index, group_name=group)
    fc.keyframe_points.clear(); fc.keyframe_points.add(len(values)); co = []
    for i, v in enumerate(values): co += [i + start, v]
    fc.keyframe_points.foreach_set("co", co)
    for kp in fc.keyframe_points: kp.interpolation = interp
    fc.update(); return fc
def set_interp(obj, path, frame, index=-1, interp='LINEAR'):
    for fc in fcurves_of(obj.animation_data.action):
        if fc.data_path == path and (index < 0 or fc.array_index == index):
            for kp in fc.keyframe_points:
                if abs(kp.co.x - frame) < 0.001: kp.interpolation = interp
def key(o, path, frame, value=None, index=-1, interp='LINEAR'):
    if value is not None:
        if index >= 0:
            cur = list(getattr(o, path)); cur[index] = value; setattr(o, path, cur)
        else:
            setattr(o, path, value)
    o.keyframe_insert(data_path=path, frame=frame, index=index)
    set_interp(o, path, frame, index, interp)

# ---------------------------------------------------------------- rig + pose solver
ARM_NAMES = {"Tej": "Hero_Armature", "Meera": "ARM_Meera", "Arjun": "ARM_Arjun", "Sana": "ARM_Sana"}
ARMS = {k: D.objects[v] for k, v in ARM_NAMES.items()}
R_, L_ = "mixamorig:RightArm", "mixamorig:LeftArm"; RF, LF = "mixamorig:RightForeArm", "mixamorig:LeftForeArm"
HEAD = "mixamorig:Head"; RH, LH = "mixamorig:RightHand", "mixamorig:LeftHand"
LU, LL, LFT = "mixamorig:LeftUpLeg", "mixamorig:LeftLeg", "mixamorig:LeftFoot"
RU, RL, RFT = "mixamorig:RightUpLeg", "mixamorig:RightLeg", "mixamorig:RightFoot"

def setup_rig(arm):
    arm.animation_data_clear()
    for b in arm.pose.bones:
        b.rotation_mode = 'QUATERNION'; b.rotation_quaternion = (1, 0, 0, 0); b.location = (0, 0, 0); b.scale = (1, 1, 1)
        for c in b.constraints:
            if c.type == 'IK': c.mute = True       # the leg IK targets were not carried over; FK legs only

def frame_axes(arm):
    pb = arm.pose.bones
    fwd = Vector()
    for s in ("Left", "Right"): fwd += pb["mixamorig:%sToeBase" % s].head - pb["mixamorig:%sFoot" % s].head
    up = (pb["mixamorig:Head"].head - pb["mixamorig:Hips"].head).normalized()
    fwd = (fwd - up * fwd.dot(up)).normalized(); right = fwd.cross(up).normalized()
    return fwd, right, up

_PSIGN = {}
def palm_sign(arm, side):
    k = (arm.name, side)
    if k not in _PSIGN:
        bl = arm.data.bones; H_ = lambda n: bl["mixamorig:%s%s" % (side, n)].head_local
        up_r = (bl["mixamorig:Head"].head_local - bl["mixamorig:Hips"].head_local).normalized()
        n_r = (H_("HandIndex1") - H_("HandPinky1")).cross(H_("HandMiddle1") - H_("Hand"))
        _PSIGN[k] = 1.0 if n_r.dot(-up_r) > 0 else -1.0
    return _PSIGN[k]

SOLVE_ORDER = [R_, RF, L_, LF, "mixamorig:Neck", HEAD, "mixamorig:Spine", LU, LL, RU, RL, LFT, RFT, RH, LH]
def solve_pose(arm, spec):
    """spec: bone -> ('dir',(fwd,right,up)) | ('rot',axis,deg) | ('palm',(fwd,right,up)).
    Returns bone -> local quaternion (relative to the rest pose)."""
    for b in arm.pose.bones: b.rotation_quaternion = (1, 0, 0, 0)
    bpy.context.view_layer.update()
    pb = arm.pose.bones
    fwd, right, up = frame_axes(arm); axes = {"fwd": fwd, "right": right, "up": up}
    out = {}
    for bname in SOLVE_ORDER:
        if bname not in spec: continue
        b = pb[bname]; kind = spec[bname]; m = b.matrix.copy(); head = m.translation.copy(); rot = m.to_3x3()
        if kind[0] == "dir":
            c = kind[1]; d = (fwd * c[0] + right * c[1] + up * c[2]).normalized()
            new = rot.col[1].normalized().rotation_difference(d).to_matrix() @ rot
        elif kind[0] == "palm":
            c = kind[1]; d = (fwd * c[0] + right * c[1] + up * c[2]).normalized(); side = "Right" if "Right" in bname else "Left"
            P = lambda n: pb["mixamorig:%s%s" % (side, n)].head
            ax = rot.col[1].normalized(); nrm = (P("HandIndex1") - P("HandPinky1")).cross(P("HandMiddle1") - head) * palm_sign(arm, side)
            a1 = nrm - ax * nrm.dot(ax); a2 = d - ax * d.dot(ax)
            if a1.length < 1e-6 or a2.length < 1e-6: new = rot
            else:
                a1.normalize(); a2.normalize(); new = Matrix.Rotation(math.atan2(a1.cross(a2).dot(ax), a1.dot(a2)), 3, ax) @ rot
        else:
            new = Matrix.Rotation(math.radians(kind[2]), 3, axes[kind[1]]) @ rot
        b.matrix = Matrix.Translation(head) @ new.to_4x4(); bpy.context.view_layer.update()
        out[bname] = b.rotation_quaternion.copy()
    for b in pb: b.rotation_quaternion = (1, 0, 0, 0)
    bpy.context.view_layer.update()
    return out

# gesture library (character-relative directions: fwd, right, up)
SPECS = {
    "base":      {R_: ("dir", (0.05, 0.32, -1.0)), L_: ("dir", (0.05, -0.32, -1.0)), RF: ("dir", (0.15, 0.25, -1.0)), LF: ("dir", (0.15, -0.25, -1.0))},
    "wave_a":    {R_: ("dir", (0.25, 0.95, 0.0)), RF: ("dir", (0.3, 0.75, 0.6)), RH: ("palm", (1.0, 0.0, 0.0))},
    "wave_b":    {R_: ("dir", (0.25, 0.95, 0.0)), RF: ("dir", (0.3, 0.95, 0.05)), RH: ("palm", (1.0, 0.0, 0.0))},
    "shock":     {R_: ("dir", (0.45, 0.65, 0.6)), RF: ("dir", (0.15, 0.25, 1.0)), L_: ("dir", (0.45, -0.65, 0.6)), LF: ("dir", (0.15, -0.25, 1.0)),
                  "mixamorig:Spine": ("rot", "right", 14), HEAD: ("rot", "right", -10), RH: ("palm", (1.0, 0.0, 0.0)), LH: ("palm", (1.0, 0.0, 0.0))},
    "reach":     {R_: ("dir", (0.8, 0.25, -0.1)), RF: ("dir", (1.0, 0.05, 0.1)), L_: ("dir", (0.8, -0.25, -0.1)), LF: ("dir", (1.0, -0.05, 0.1))},
    "reach_low": {R_: ("dir", (0.75, 0.2, -0.6)), RF: ("dir", (1.0, 0.0, -0.1)), L_: ("dir", (0.75, -0.2, -0.6)), LF: ("dir", (1.0, 0.0, -0.1))},
    "gesture":   {R_: ("dir", (0.4, 0.9, -0.15)), RF: ("dir", (0.55, 0.8, 0.1))},
    "gesture2":  {L_: ("dir", (0.4, -0.9, -0.15)), LF: ("dir", (0.55, -0.8, 0.1)), R_: ("dir", (0.35, 0.8, -0.3)), RF: ("dir", (0.5, 0.7, 0.1))},
    "point":     {R_: ("dir", (0.75, 0.55, 0.15)), RF: ("dir", (0.9, 0.35, 0.2))},
    "point_up":  {R_: ("dir", (0.6, 0.5, 0.55)), RF: ("dir", (0.7, 0.35, 0.6))},
    "stop_hand": {R_: ("dir", (0.85, 0.3, 0.05)), RF: ("dir", (0.45, 0.1, 0.9)), RH: ("palm", (1.0, 0.0, 0.0))},
    "shrug":     {R_: ("dir", (0.15, 0.75, -0.65)), RF: ("dir", (0.45, 0.55, 0.7)), L_: ("dir", (0.15, -0.75, -0.65)), LF: ("dir", (0.45, -0.55, 0.7)), HEAD: ("rot", "fwd", 8)},
    "thumbs":    {R_: ("dir", (0.75, 0.35, -0.2)), RF: ("dir", (0.6, 0.1, 0.8))},
    "cheer":     {R_: ("dir", (0.1, 0.55, 0.85)), RF: ("dir", (0.05, 0.25, 1.0)), L_: ("dir", (0.1, -0.55, 0.85)), LF: ("dir", (0.05, -0.25, 1.0))},
    "recoil":    {R_: ("dir", (0.2, 0.9, 0.35)), RF: ("dir", (0.15, 0.75, 0.6)), L_: ("dir", (0.2, -0.9, 0.35)), LF: ("dir", (0.15, -0.75, 0.6)), HEAD: ("rot", "right", 12)},
    "facepalm":  {R_: ("dir", (0.6, 0.12, 0.1)), RF: ("dir", (0.15, -0.4, 0.9)), HEAD: ("rot", "right", 14)},
    "arms_out":  {R_: ("dir", (0.1, 1.0, 0.25)), RF: ("dir", (0.1, 1.0, 0.35)), L_: ("dir", (0.1, -1.0, 0.25)), LF: ("dir", (0.1, -1.0, 0.35))},
    "head_tilt": {HEAD: ("rot", "fwd", 10)},
    "shake_a":   {HEAD: ("rot", "up", 24)}, "shake_b": {HEAD: ("rot", "up", -24)},
    "nod_a":     {HEAD: ("rot", "right", -9)}, "nod_b": {HEAD: ("rot", "right", 4)},
}
OSC = {"wave": ("wave_a", "wave_b", 12), "shake": ("shake_a", "shake_b", 10), "nod": ("nod_a", "nod_b", 14)}

# ---------------------------------------------------------------- walk cycle (procedural, foot-locked)
WALK_N = 8                    # key poses per cycle (slerped)
THETA = math.radians(36)      # thigh swing amplitude
KNEE = math.radians(48)       # swing-leg knee flex
ARM_AMP = math.radians(30)
def _leg_state(phi):
    """left leg: (thigh angle, knee flex) at cycle phase phi in [0,1)"""
    phi %= 1.0
    if phi < 0.5:
        u = phi * 2; return THETA * (1 - 2 * u), math.radians(3)           # stance: front -> back
    u = (phi - 0.5) * 2; return THETA * (2 * u - 1), KNEE * math.sin(math.pi * u)   # swing: back -> front
def walk_spec(phi, foot_rest):
    aL, kL = _leg_state(phi); aR, kR = _leg_state(phi + 0.5)
    def leg(a, k, side):
        return ("dir", (math.sin(a), side * 0.05, -math.cos(a))), ("dir", (math.sin(a - k), side * 0.04, -math.cos(a - k)))
    sp = {}
    sp[LU], sp[LL] = leg(aL, kL, -1); sp[RU], sp[RL] = leg(aR, kR, 1)
    sp[LFT] = ("dir", foot_rest["L"]); sp[RFT] = ("dir", foot_rest["R"])
    def arm(alpha, side):
        beta = alpha + math.radians(20)
        return ("dir", (math.sin(alpha), side * 0.30, -math.cos(alpha))), ("dir", (math.sin(beta), side * 0.26, -math.cos(beta)))
    sp[L_], sp[LF] = arm(ARM_AMP * (aR / THETA), -1); sp[R_], sp[RF] = arm(ARM_AMP * (aL / THETA), 1)
    return sp
def foot_rest_dirs(arm):
    setup_pose_rest(arm)
    pb = arm.pose.bones; fwd, right, up = frame_axes(arm)
    out = {}
    for s, k in (("Left", "L"), ("Right", "R")):
        v = (pb["mixamorig:%sToeBase" % s].head - pb["mixamorig:%sFoot" % s].head).normalized()
        out[k] = (v.dot(fwd), v.dot(right), v.dot(up))
    return out
def setup_pose_rest(arm):
    for b in arm.pose.bones: b.rotation_quaternion = (1, 0, 0, 0)
    bpy.context.view_layer.update()
def leg_length(arm):
    setup_pose_rest(arm)
    mw = arm.matrix_world; pb = arm.pose.bones
    return ((mw @ pb["mixamorig:LeftFoot"].head) - (mw @ pb["mixamorig:LeftUpLeg"].head)).length

class Rig:
    """Everything per-character that the baker needs."""
    def __init__(self, who):
        self.who = who; self.arm = ARMS[who]
        setup_rig(self.arm)
        self.L = leg_length(self.arm)
        self.stride = 2 * self.L * math.sin(THETA)          # distance covered per STEP (two steps per cycle)
        self.foot = foot_rest_dirs(self.arm)
        self.Q = {n: solve_pose(self.arm, sp) for n, sp in SPECS.items()}
        self.walkQ = [solve_pose(self.arm, walk_spec(k / WALK_N, self.foot)) for k in range(WALK_N)]
        self.bones = sorted({b for q in self.Q.values() for b in q} | {b for q in self.walkQ for b in q})
        # measured hip bob: lower/raise the body so the lowest foot joint stays at its standing height
        rest = self._low_foot({})
        self.bobtab = [rest - self._low_foot(q) for q in self.walkQ]
    def _low_foot(self, q):
        pb = self.arm.pose.bones
        for b in pb: b.rotation_quaternion = (1, 0, 0, 0)
        for bn, v in q.items(): pb[bn].rotation_quaternion = v
        bpy.context.view_layer.update()
        mw = self.arm.matrix_world
        return min((mw @ pb["mixamorig:%sToeBase" % s].head).z for s in ("Left", "Right"))
    def walk_pose(self, phi):
        x = (phi % 1.0) * WALK_N; i = int(x) % WALK_N; t = x - int(x); a, b = self.walkQ[i], self.walkQ[(i + 1) % WALK_N]
        return {bn: slerp(a[bn], b[bn], t) for bn in a}
    def bob(self, phi):
        x = (phi % 1.0) * WALK_N; i = int(x) % WALK_N; t = x - int(x); s = (1 - math.cos(math.pi * t)) / 2
        return lerp(self.bobtab[i], self.bobtab[(i + 1) % WALK_N], s)
def slerp(q0, q1, t):
    if q0.dot(q1) < 0: q1 = -q1
    return q0.slerp(q1, t)

# ---------------------------------------------------------------- paths
class Path:
    """Polyline with rounded corners, sampled densely; at(d) -> (x, y, heading)."""
    def __init__(self, pts, radius=1.3):
        P = [Vector((p[0], p[1])) for p in pts]; out = [P[0]]
        for i in range(1, len(P) - 1):
            a, b, c = P[i - 1], P[i], P[i + 1]
            d0 = (a - b); d1 = (c - b); r = min(radius, d0.length * 0.45, d1.length * 0.45)
            p0 = b + d0.normalized() * r; p2 = b + d1.normalized() * r
            for k in range(0, 13):
                t = k / 12.0; out.append((1 - t) ** 2 * p0 + 2 * (1 - t) * t * b + t * t * p2)
        out.append(P[-1])
        self.pts = [out[0]]; self.cum = [0.0]
        for p in out[1:]:
            if (p - self.pts[-1]).length > 1e-6:
                self.cum.append(self.cum[-1] + (p - self.pts[-1]).length); self.pts.append(p)
        self.length = self.cum[-1]
    def at(self, d):
        d = max(0.0, min(self.length, d)); lo, hi = 0, len(self.cum) - 1
        while hi - lo > 1:
            m = (lo + hi) // 2
            if self.cum[m] <= d: lo = m
            else: hi = m
        t = (d - self.cum[lo]) / max(1e-9, self.cum[hi] - self.cum[lo]); p = self.pts[lo].lerp(self.pts[hi], t)
        v = self.pts[min(hi + 1, len(self.pts) - 1)] - self.pts[max(lo - 1, 0)]
        return p.x, p.y, math.atan2(v.y, v.x)
def trapezoid_progress(length, vmax, ease=0.14):
    """per-frame distances along a path: eased start/stop, cruise at vmax (units per frame)"""
    n = max(8, int(length / vmax * 1.12)); xs = []
    prof = [min(1.0, (i + 0.5) / (n * ease), (n - i - 0.5) / (n * ease)) for i in range(n)]
    tot = sum(prof); d = 0.0; ds = [0.0]
    for p in prof: d += p / tot * length; ds.append(d)
    return ds       # len n+1, ds[-1] == length
