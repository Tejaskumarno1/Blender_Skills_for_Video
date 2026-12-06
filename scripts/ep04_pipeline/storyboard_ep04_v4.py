"""Ep04 v4 STORYBOARD stills (30 beats) from the real office + real, posed characters + placeholder props.
Characters are posed with the gesture/pose library from ep04_lib.py. Nothing is saved back to the .blend.
  blender -b D:\\NotJustTej_Ep04_v2\\Scenes\\Ep04_Office.blend -P storyboard_ep04_v4.py
    -> D:\\NotJustTej_Ep04_v2\\Renders\\storyboard_v4\\sb_XX.png + sb_proj.json"""
import bpy, math, json, os, random
exec(open(r"D:\NotJustTej_Ep04_v2\Scripts\ep04_lib.py", encoding="utf-8").read())
from bpy_extras.object_utils import world_to_camera_view
OUT = r"D:\NotJustTej_Ep04_v2\Renders\storyboard_v4"; os.makedirs(OUT, exist_ok=True)
r = sc.render; r.resolution_x, r.resolution_y, r.resolution_percentage = 540, 960, 100
sc.eevee.taa_render_samples = 8; r.use_motion_blur = False; r.threads_mode = 'FIXED'; r.threads = 8
r.image_settings.file_format = 'PNG'
for m in sc.timeline_markers: m.camera = None
random.seed(4)

# storyboard-only poses (added BEFORE the rigs solve every spec)
SPECS.update({
    "sprint": {LU: ("dir", (0.85, -0.05, -0.5)), LL: ("dir", (0.15, -0.05, -0.99)), RU: ("dir", (-0.6, 0.05, -0.8)), RL: ("dir", (-0.95, 0.05, 0.3)),
               R_: ("dir", (0.6, 0.25, -0.7)), RF: ("dir", (0.75, 0.2, 0.6)), L_: ("dir", (-0.55, -0.25, -0.75)), LF: ("dir", (-0.3, -0.2, 0.9)),
               "mixamorig:Spine": ("rot", "right", -16)},
    "dejected": {HEAD: ("rot", "right", 22), R_: ("dir", (0.0, 0.3, -1.0)), L_: ("dir", (0.0, -0.3, -1.0))},
    "collapse": {LU: ("dir", (0.1, -0.05, -1.0)), LL: ("dir", (-0.98, -0.05, -0.12)), RU: ("dir", (0.1, 0.05, -1.0)), RL: ("dir", (-0.98, 0.05, -0.12)),
                 R_: ("dir", (0.8, 0.35, -0.55)), RF: ("dir", (1.0, 0.25, -0.2)), L_: ("dir", (0.8, -0.35, -0.55)), LF: ("dir", (1.0, -0.25, -0.2)),
                 "mixamorig:Spine": ("rot", "right", -78), HEAD: ("rot", "right", -8)},
    "hand_on": {R_: ("dir", (0.85, 0.35, 0.05)), RF: ("dir", (0.95, 0.25, 0.05))},
    "hold_up": {R_: ("dir", (0.55, 0.4, 0.55)), RF: ("dir", (0.3, 0.2, 0.95)), L_: ("dir", (0.55, -0.4, 0.55)), LF: ("dir", (0.3, -0.2, 0.95))},
})
RIGS = {w: Rig(w) for w in ARMS}
for w, R in RIGS.items(): setup_pose_rest(R.arm)
for w in ("Meera", "Arjun", "Sana"): ARMS[w].scale = tuple(c * 1.17 for c in ARMS[w].scale)
CAM = D.objects.new("SB4_CAM", D.cameras.new("SB4_CAM")); sc.collection.objects.link(CAM); sc.camera = CAM; CAM.data.clip_start = 0.05
SNAP = set(D.objects.keys())

def pose(who, names=("base",)):
    R = RIGS[who]; q = dict(R.Q["base"])
    for n in names: q.update(R.Q[n])
    for b in R.arm.pose.bones: b.rotation_quaternion = (1, 0, 0, 0)
    for bn, v in q.items(): R.arm.pose.bones[bn].rotation_quaternion = v
def place(who, x, y, yaw, names=("base",), z=0.04, lie=False):
    a = ARMS[who]; a.location = (x, y, z); a.rotation_euler = (math.radians(90) if lie else 0.0, 0.0, math.radians(yaw + 90)); pose(who, names)
def park():
    for i, w in enumerate(ARMS): place(w, -70 + i * 3, 26, 0)
def lowz(who, zone=None):
    bpy.context.view_layer.update(); a = ARMS[who]; dg = bpy.context.evaluated_depsgraph_get(); best = 1e9
    for o in D.objects:
        if o.parent == a and o.type == 'MESH':
            e = o.evaluated_get(dg); rest = o.data.vertices; hmax = max(v.co.z for v in rest)
            for i, v in enumerate(e.data.vertices):
                if zone == "head" and rest[i].co.z < 0.78 * hmax: continue
                if zone == "feet" and rest[i].co.z > 0.07 * hmax: continue
                best = min(best, (e.matrix_world @ v.co).z)
    return best
def lie_down(who, x, y, yaw, names=("dejected",), floor=0.05):
    """face-down on the floor: pick the body pitch where the big head and the toes touch together, then drop to the floor"""
    place(who, x, y, yaw, names, z=2.0, lie=True); a = ARMS[who]; bestA, bestE = 90, 1e9
    for ang in range(72, 112, 2):
        a.rotation_euler.x = math.radians(ang); d_ = abs(lowz(who, "head") - lowz(who, "feet"))
        if d_ < bestE: bestE, bestA = d_, ang
    a.rotation_euler.x = math.radians(bestA); a.location.z += floor - lowz(who); bpy.context.view_layer.update()
def collapse(who, x, y, yaw, floor=0.05):
    place(who, x, y, yaw, ("collapse",), z=2.0); a = ARMS[who]; a.location.z += floor - lowz(who); bpy.context.view_layer.update()
def hp(who, dz=0.5):
    bpy.context.view_layer.update(); a = ARMS[who]; return a.matrix_world @ a.pose.bones["mixamorig:Head"].head + Vector((0, 0, dz))

# ------------------------------------------------------------------ materials + props (v4b: bevels, details, collision registry)
import bmesh
C = dict(red=(0.9, 0.08, 0.06), white=(0.95, 0.95, 0.95), black=(0.02, 0.02, 0.02), yel=(1, 0.78, 0.1), green=(0.15, 0.85, 0.3), cyan=(0.2, 0.8, 1),
         orange=(1, 0.4, 0.05), grey=(0.4, 0.4, 0.45), brown=(0.55, 0.35, 0.18), teal=(0.1, 0.55, 0.6), track=(0.62, 0.22, 0.16), track2=(0.5, 0.16, 0.12),
         purple=(0.55, 0.1, 0.55), navy=(0.05, 0.05, 0.08), gold=(1, 0.7, 0.15), dteal=(0.05, 0.32, 0.36), paper=(0.98, 0.93, 0.78), dgreen=(0.04, 0.42, 0.14), dred=(0.55, 0.05, 0.05), dblue=(0.05, 0.2, 0.55), dorange=(0.7, 0.28, 0.02), bpblue=(0.10, 0.27, 0.62), bpdark=(0.05, 0.12, 0.30), bporange=(0.95, 0.45, 0.08))
def M(k, emit=0.0, rough=0.5): return mat("SB4_%s_%s" % (k, emit), C[k], rough, emit)
def T(body, size, loc, k="white", emit=0.0, rot=(math.radians(90), 0, 0), parent=None, bev=0.0):
    o = txt("SB4_T", body, size, loc, rot, M(k, emit), size * 0.05, parent)
    if bev: o.data.bevel_depth = bev; o.data.bevel_resolution = 2
    return o
def label(body, size, loc, textk="white", platek="navy", emit=1.5, plate_emit=0.0, parent=None, rot=(math.radians(90), 0, 0)):
    """text with its OWN solid background plate so it reads on any wall/board (owner: labels were invisible on light backgrounds)"""
    x, y, z = loc; w = size * 0.62 * len(body) + 0.55 * size; h = size * 1.55
    pl = bv(box("SB4_lp", x - w / 2, x + w / 2, y + 0.03, y + 0.10, z + size * 0.38 - h / 2, z + size * 0.38 + h / 2, M(platek, plate_emit), parent), min(0.08, size * 0.2), 2)
    return T(body, size, (x, y - 0.01, z), textk, emit, rot=rot, parent=parent, bev=0.01)
def bv(o, w=0.03, seg=2):
    m = o.modifiers.new("bv", 'BEVEL'); m.width = w; m.segments = seg; m.limit_method = 'ANGLE'; return o
REG = {}
def fix_board_headers():
    for nme, k in (("OFF_BoardHead0", "dblue"), ("OFF_BoardHead1", "dorange"), ("OFF_BoardHead2", "purple"), ("OFF_BoardHead3", "dgreen")):
        o = D.objects.get(nme)
        if not o: continue
        x, y, z = o.location; w = o.dimensions.x + 0.5 if o.dimensions.x > 0.1 else 3.0
        bv(box("SB4_hdr_" + nme, x - w / 2, x + w / 2, y - 0.015, y + 0.01, z - 0.12, z + 0.5, M(k, 0.25)), 0.03, 2)
        o.location.y = y - 0.05; o.data.materials[0] = M("white", 1.2)
def prop(tag):
    def deco(fn):
        def w(*a, **k):
            before = set(D.objects.keys()); r_ = fn(*a, **k)
            REG.setdefault(tag, []).extend(n for n in D.objects.keys() if n not in before); return r_
        return w
    return deco
def ticket(loc, s=1.0, rot=(0, 0, 0), label=None, k="yel"):
    g = grp("SB4_tk", loc, s, rot)
    bv(box("SB4_c", -0.26, 0.26, -0.014, 0.014, -0.19, 0.19, M(k, 0.25), g), 0.02)
    box("SB4_t", -0.26, 0.26, -0.016, 0.016, 0.13, 0.19, M("orange", 0.3), g)
    for j in range(3): box("SB4_ln", -0.19, 0.12 - 0.04 * (j % 2) * 4, -0.017, -0.015, 0.03 - j * 0.07, 0.045 - j * 0.07, M("black"), g)
    if label: T(label, 0.3, (0, -0.03, -0.02), "black", 0.0, parent=g)
    return g
def scatter_tickets(center, n=12, spread=(1.4, 1.2, 1.2), scale=1.0):
    for k in range(n):
        p = Vector(center) + Vector((random.uniform(-spread[0], spread[0]), random.uniform(-spread[1], spread[1]), random.uniform(-spread[2], spread[2])))
        ticket(p, scale, (random.uniform(-0.6, 0.6), random.uniform(-0.6, 0.6), random.uniform(0, 6.28)))
def track_long():
    bv(box("SB4_trk", -40, 40, 24.8, 27.2, 0.0, 0.04, M("track")), 0.01)
    for i in range(-30, 31): box("SB4_tick", i * 1.15 - 0.03, i * 1.15 + 0.03, 24.8, 27.2, 0.04, 0.05, M("white"))
    box("SB4_ln", -40, 40, 25.6, 25.65, 0.04, 0.05, M("white")); box("SB4_ln", -40, 40, 26.4, 26.45, 0.04, 0.05, M("white"))
def track_short(glow_last=False):
    for i in range(14):
        x0 = -8.0 + i * 1.15
        bv(box("SB4_tile", x0, x0 + 1.1, 24.8, 27.2, 0.0, 0.05, M("track" if i % 2 == 0 else "track2", 1.5 if (glow_last and i == 13) else 0.0)), 0.015)
        T(str(i + 1), 0.7, (x0 + 0.55, 26.0, 0.08), "white", 0.0, rot=(0, 0, 0))
@prop("tape")
def tape(torn=False):
    for yy in (24.55, 27.45):
        cyl("SB4_post", 8.3, yy, 0.0, 1.9, 0.07, M("white"))
        for z0 in (0.2, 0.6, 1.0, 1.4): cyl("SB4_ps", 8.3, yy, z0, z0 + 0.2, 0.075, M("red"))
        cyl("SB4_pc", 8.3, yy, 1.9, 2.0, 0.1, M("yel", 0.6), 12)
    if not torn:
        for i in range(8): box("SB4_tape", 8.26, 8.34, 24.6 + i * 0.35, 24.6 + (i + 1) * 0.35, 1.3, 1.42, M("red" if i % 2 == 0 else "white", 1.2))
    else:
        for yy, rz, z in ((24.9, 0.5, 1.5), (27.1, -0.6, 1.9)):
            o = box("SB4_tape", 8.26, 8.34, -0.9, 0.9, -0.06, 0.06, M("red", 1.2)); o.location = (8.9 if yy > 26 else 8.6, yy, z); o.rotation_euler = (0.4, 0.2, rz)
@prop("bag")
def backpack(loc, stuffed=True, closed=False, s=1.0):
    """a real school backpack: rounded dome top, front zip pocket, orange strap + buckle, grab handle, side bottle pocket. No face-like details."""
    g = grp("SB4_bp", loc, s)
    W, Dp = 1.1, 0.7
    bv(box("SB4_b", -W / 2, W / 2, -Dp / 2, Dp / 2, 0.0, 1.05, M("bpblue"), g), 0.2, 4)
    dome = cyl("SB4_dome", 0, 0, -Dp / 2, Dp / 2, W / 2, M("bpblue"), 28, g); dome.location = (0, 0, 1.05); dome.rotation_euler = (math.radians(90), 0, 0)
    bv(box("SB4_base", -W / 2 - 0.01, W / 2 + 0.01, -Dp / 2 - 0.01, Dp / 2 + 0.01, 0.0, 0.16, M("bpdark"), g), 0.07, 3)
    bv(box("SB4_pk", -0.42, 0.42, -0.5, -0.33, 0.2, 0.78, M("bpdark", 0, 0.7), g), 0.1, 3)
    box("SB4_zp", -0.4, 0.4, -0.512, -0.498, 0.74, 0.78, M("yel", 0.2), g)
    bv(box("SB4_zpull", 0.28, 0.38, -0.54, -0.5, 0.62, 0.8, M("yel", 0.2), g), 0.02)
    bv(box("SB4_str", -0.075, 0.075, -0.40, -0.35, 0.78, 1.62, M("bporange"), g), 0.03)
    bv(box("SB4_bk", -0.13, 0.13, -0.42, -0.38, 0.86, 1.0, M("gold", 0.4), g), 0.02)
    for sx, bott in ((-1, True), (1, False)):
        bv(box("SB4_sp", sx * (W / 2 + 0.02) - (0.0 if sx > 0 else 0.22), sx * (W / 2 + 0.02) + (0.22 if sx > 0 else 0.0), -0.26, 0.26, 0.12, 0.62, M("bpdark", 0, 0.7), g), 0.06)
        if bott: cyl("SB4_btl", -(W / 2 + 0.12), 0.0, 0.12, 0.98, 0.115, M("cyan", 0.5, 0.3), 14, g)
    t = torus("SB4_hd", 0.2, 0.045, M("bpdark"), g); t.location = (0, 0, 1.64); t.rotation_euler = (math.radians(90), 0, 0)
    for z0 in (0.3, 0.52): box("SB4_stch", -0.5, 0.5, -0.352, -0.349, z0 + 0.9, z0 + 0.92, M("yel", 0.1), g)
    return g
@prop("cal")
def calendar_exam(loc):
    g = grp("SB4_cal", loc, 1.0)
    bv(box("SB4_cb", -1.3, 1.3, -0.08, 0.08, -1.1, 1.1, M("white"), g), 0.06)
    bv(box("SB4_ch", -1.3, 1.3, -0.1, 0.1, 0.62, 1.1, M("red"), g), 0.04)
    for i in range(6): cyl("SB4_rg", -1.0 + i * 0.4, -0.12, 0.96, 1.2, 0.05, M("black"), 8, g)
    T("EXAM DAY", 0.42, (0, -0.13, 0.78), "white", 0.0, parent=g, bev=0.01)
    for i in range(7):
        for j in range(4):
            k = j * 7 + i; cx = -1.15 + i * 0.35; z0 = 0.35 - j * 0.37
            box("SB4_cc", cx, cx + 0.31, -0.1, -0.09, z0, z0 + 0.32, M("grey" if k % 2 else "white"), g)
            if k < 13: box("SB4_x", cx + 0.04, cx + 0.27, -0.11, -0.105, z0 + 0.14, z0 + 0.18, M("red"), g)
    bv(box("SB4_circ", 0.9, 1.24, -0.12, -0.1, -0.4, -0.02, M("red", 1.5), g), 0.02)
    return g
@prop("glider")
def glider(loc, s=1.5, rot=(math.radians(60), 0, 0)):
    g = grp("SB4_gl", loc, s, rot)
    for sg in (1, -1):
        w = box("SB4_gw", -0.34, 0.34, -0.2, 0.2, -0.006, 0.006, M("yel", 0.6), g); w.rotation_euler = (math.radians(14 * sg), 0, 0)
    return g
@prop("curtain")
def curtain(loc):
    g = grp("SB4_cur", loc, 1.0)
    box("SB4_rod", -1.05, 1.05, -0.04, 0.0, 0.78, 0.84, M("gold"), g)
    for sx in (-1, 1):
        for j in range(3):
            a = sx * (0.55 + 0.13 * j); bv(box("SB4_cf", min(a, a + sx * 0.14), max(a, a + sx * 0.14), 0.02 * (j % 2), 0.05 + 0.02 * (j % 2), -0.8, 0.8, M("purple", 0.15), g), 0.02)
    return g
def sticky(loc, k):
    o = bv(box("SB4_st", -0.17, 0.17, -0.012, 0.012, -0.17, 0.17, M(k, 0.6)), 0.01); o.location = loc; return o
@prop("bulb")
def bulb(loc):
    g = grp("SB4_bulb", loc, 1.3); cyl("SB4_bg", 0, 0, -0.14, 0.14, 0.14, M("yel", 5), 16, g); cyl("SB4_bb", 0, 0, -0.26, -0.14, 0.07, M("grey"), 10, g); return g
@prop("minical")
def mini_cal(loc):
    g = grp("SB4_mc", loc, 1.4); bv(box("SB4_mp", -0.32, 0.32, -0.015, 0.015, -0.24, 0.24, M("white"), g), 0.015)
    box("SB4_mh", -0.32, 0.32, -0.018, 0.018, 0.1, 0.24, M("red"), g)
    for i in range(7): box("SB4_mb", -0.26 + i * 0.086 - 0.032, -0.26 + i * 0.086 + 0.032, -0.02, -0.014, -0.12, 0.03, M("grey"), g)
    T("MY SPRINT", 0.07, (0, -0.03, 0.17), "white", 0.0, parent=g)
@prop("lock")
def padlock(loc, s=1.0):
    """a proper padlock: rounded brass body, thick steel U-shackle (a curve, not a ring), keyhole, screws"""
    g = grp("SB4_lock", loc, s)
    steel = mat("SB4_steel", (0.8, 0.82, 0.88), 0.22, 0.0, 1.0); brass = mat("SB4_brass", (0.92, 0.62, 0.10), 0.32, 0.0, 1.0)
    cu = D.curves.new("SB4_shackle", 'CURVE'); cu.dimensions = '3D'; sp = cu.splines.new('POLY'); R = 0.3; pts = []
    for k in range(5): pts.append((-R, 0.0, 0.18 + 0.11 * k))
    for k in range(1, 12): a = math.pi - math.pi * k / 12.0; pts.append((R * math.cos(a), 0.0, 0.62 + R * math.sin(a)))
    for k in range(5): pts.append((R, 0.0, 0.62 - 0.11 * k))
    sp.points.add(len(pts) - 1)
    for i_, (x, y, z) in enumerate(pts): sp.points[i_].co = (x, y, z, 1.0)
    cu.bevel_depth = 0.075; cu.bevel_resolution = 5; cu.use_fill_caps = True; cu.materials.append(steel)
    sh = D.objects.new("SB4_shackle", cu); sc.collection.objects.link(sh); sh.parent = g
    bv(box("SB4_lb", -0.55, 0.55, -0.24, 0.24, -0.52, 0.3, brass, g), 0.2, 5)
    bv(box("SB4_lf", -0.5, 0.5, -0.255, -0.23, -0.47, 0.25, M("gold", 0.0, 0.25), g), 0.15, 4)
    kh = cyl("SB4_kh", 0, -0.262, -0.01, 0.01, 0.1, M("black"), 16, g); kh.location = (0, -0.262, -0.08); kh.rotation_euler = (math.radians(90), 0, 0)
    box("SB4_ks", -0.03, 0.03, -0.266, -0.25, -0.36, -0.08, M("black"), g)
    for sx in (-0.4, 0.4):
        sc_ = cyl("SB4_scr", sx, -0.262, -0.01, 0.01, 0.045, steel, 10, g); sc_.location = (sx, -0.262, 0.17); sc_.rotation_euler = (math.radians(90), 0, 0)
    return g
@prop("neon")
def neon(loc):
    g = grp("SB4_neon", loc, 1.0); bv(box("SB4_np", -2.4, 2.4, -0.015, 0.015, -0.55, 0.55, M("navy"), g), 0.05); T("NOT JUST TEJ", 0.4, (0, -0.04, 0), "cyan", 5.0, parent=g); return g

def star_mesh(name, cx, cz, y, r_out, r_in, n, k, rot=0.0, thick=0.05, jitter=0.0):
    """spiky comic burst in the XZ plane (faces the camera at -Y), extruded in Y"""
    ring = []
    for i in range(2 * n):
        a = rot + math.pi * i / n; rr = (r_out if i % 2 == 0 else r_in) * (1 + random.uniform(-jitter, jitter))
        ring.append((cx + rr * math.cos(a), cz + rr * math.sin(a)))
    vs = [(cx, y - thick, cz), (cx, y + thick, cz)] + [(x, y - thick, z) for (x, z) in ring] + [(x, y + thick, z) for (x, z) in ring]
    m = 2 * n; fs = []
    for i in range(m):
        j = (i + 1) % m
        fs.append((0, 2 + j, 2 + i)); fs.append((1, 2 + m + i, 2 + m + j)); fs.append((2 + i, 2 + j, 2 + m + j, 2 + m + i))
    me = D.meshes.new(name); me.from_pydata(vs, [], fs); me.update(); o = D.objects.new(name, me); sc.collection.objects.link(o)
    o.data.materials.append(M(k, 2.0 if k in ("yel", "orange") else 0.5)); return o
@prop("bang")
def bang(cx, y, cz, s=1.0):
    random.seed(11)
    star_mesh("SB4_bg1", cx, cz, y + 0.14, 2.9 * s, 1.5 * s, 11, "black", 0.1, 0.05, 0.08)
    star_mesh("SB4_bg2", cx, cz, y + 0.07, 2.65 * s, 1.35 * s, 11, "red", 0.1, 0.05, 0.08)
    star_mesh("SB4_bg3", cx, cz, y, 2.15 * s, 1.1 * s, 11, "yel", 0.1, 0.05, 0.06)
    for i in range(9):
        a = i * 40.0 + 12
        o = box("SB4_sl", 3.1 * s, 3.9 * s, y + 0.02, y + 0.06, -0.05 * s, 0.05 * s, M("black")); o.location = (cx, 0, cz); o.rotation_euler = (0, -math.radians(a), 0)
    rot = (math.radians(90), math.radians(8), math.radians(-12))
    for dx, dz in ((0.09, 0.09), (-0.09, 0.09), (0.09, -0.09), (-0.09, -0.09), (0.0, 0.12), (0.0, -0.12)):
        T("BANG!", 1.35 * s, (cx + dx * s, y - 0.12, cz + dz * s - 0.35 * s), "black", 0.0, rot=rot, bev=0.04)
    T("BANG!", 1.35 * s, (cx, y - 0.2, cz - 0.35 * s), "white", 2.5, rot=rot, bev=0.05)
    for sx, sz, r2 in ((-2.5, 1.9, 0.35), (2.7, 1.4, 0.3), (-2.9, -1.6, 0.25), (2.4, -2.0, 0.28)):
        star_mesh("SB4_sp", cx + sx * s, cz + sz * s, y - 0.05, r2 * s, r2 * 0.45 * s, 4, "yel", 0.3, 0.03)
@prop("title")
def day4_title(cx, y, cz, k=1.0):
    """DAY 4 title card: dark plate, gold frame, glowing halo + rays, red DAY ribbon, giant extruded gold 4."""
    _b4 = set(D.objects.keys())
    for i in range(16):
        a = i * 22.5; o = box("SB4_ry", 2.7, 4.8, y + 0.3, y + 0.34, -0.14, 0.14, M("gold", 1.2 if i % 2 == 0 else 0.5)); o.location = (cx, 0, cz); o.rotation_euler = (0, -math.radians(a), 0)
    h = torus("SB4_halo", 3.0, 0.1, M("yel", 5.0)); h.location = (cx, y + 0.2, cz); h.rotation_euler = (math.radians(90), 0, 0)
    bv(box("SB4_fr", cx - 3.3, cx + 3.3, y + 0.05, y + 0.25, cz - 3.2, cz + 3.2, M("gold", 1.5, 0.3)), 0.2, 3)
    bv(box("SB4_pl", cx - 3.15, cx + 3.15, y - 0.04, y + 0.26, cz - 3.05, cz + 3.05, M("navy")), 0.12, 3)
    bv(box("SB4_rb", cx - 2.7, cx + 2.7, y - 0.12, y - 0.02, cz + 1.65, cz + 2.75, M("red", 0.6)), 0.08, 3)
    T("DAY", 1.35, (cx, y - 0.32, cz + 2.2 - 0.45), "white", 0.5, bev=0.04)
    for dx, dz in ((0.12, -0.12), (-0.12, -0.12), (0.12, 0.12), (-0.12, 0.12)):
        T("4", 4.0, (cx + dx, y - 0.32, cz - 2.0 + dz), "black", 0.0, bev=0.1)
    T("4", 4.0, (cx, y - 0.5, cz - 2.0), "gold", 3.5, bev=0.14)
    E = D.objects.new("SB4_title_root", None); sc.collection.objects.link(E); E.scale = (k, k, k); E.location = Vector((cx, y, cz)) * (1 - k)
    for n in [n for n in D.objects.keys() if n not in _b4 and n != "SB4_title_root"]: D.objects[n].parent = E

@prop("title")
def day4_big(cx, y, cz):
    """DAY 4 v2: no plate. Chunky comic letters: a glowing gold 3D '4' with a thick black outline and a white 'DAY' on a tilt, plus a halo ring."""
    h = torus("SB4_halo", 1.9, 0.07, M("orange", 4.0)); h.location = (cx, y + 0.5, cz); h.rotation_euler = (math.radians(90), 0, 0)
    rot = (math.radians(90), 0, math.radians(-6))
    for k, (dx, dz) in enumerate(((0.0, 0.0),)):
        o = T("4", 3.9, (cx, y + 0.12, cz - 1.5), "black", 0.0, rot=rot, bev=0.35); o.data.extrude = 0.25
    f = T("4", 3.6, (cx, y - 0.25, cz - 1.4), "gold", 1.0, rot=rot, bev=0.16); f.data.extrude = 0.3
    ob = T("DAY", 1.25, (cx - 0.05, y + 0.1, cz + 1.2), "black", 0.0, rot=rot, bev=0.2); ob.data.extrude = 0.2
    w = T("DAY", 1.15, (cx, y - 0.2, cz + 1.25), "white", 1.5, rot=rot, bev=0.1); w.data.extrude = 0.2

fix_board_headers(); SNAP = set(D.objects.keys())

# ------------------------------------------------------------------ beats
B = []
def beat(loc, aim, lens, tags=(), exp=0.0):
    def d(fn): B.append(dict(loc=loc, aim=aim, lens=lens, tags=tags, exp=exp, fn=fn)); return fn
    return d
V = lambda *a: (lambda: Vector(a))
HEADFN = lambda w, dx=0, dy=0, dz=0.0: (lambda: hp(w) + Vector((dx, dy, dz)))

# ---- H1
@beat(V(-1.5, 19.0, 3.0), V(-0.6, 26.5, 3.0), 22, exp=-1.1)
def b1():
    place("Tej", 0, 26, 0, ("sprint",), z=2.2)
    for k in range(12): ticket((-1.2 - 0.28 * k, 26 + random.uniform(-1.1, 1.1), 1.0 + random.uniform(0, 2.8)), 1.1, (random.uniform(-.5, .5), random.uniform(-.5, .5), random.uniform(0, 6.28)))
    day4_big(-3.3, 31.0, 3.4)
@beat(HEADFN("Tej", 2.4, -1.8, 0.1), HEADFN("Tej", 0, 0, 0.0), 40)
def b2():
    place("Tej", 0, 26, 0, ("sprint",), z=2.2)
    for k in range(12): ticket((-1.0 - 0.22 * k, 26 + random.uniform(-0.9, 0.9), 1.4 + random.uniform(0, 2.4)), 1.1, (random.uniform(-.5, .5), random.uniform(-.5, .5), random.uniform(0, 6.28)))
# ---- low: rewind
@beat(V(0.5, 20.6, 3.8), V(-2.0, 26.5, 2.4), 24, tags=("Meera",))
def b3():
    place("Meera", -3.0, 26.5, 0, ("reach_low",)); place("Tej", -0.4, 26.2, 180, ("shock",))
    scatter_tickets((-3.0, 26.5, 3.0), 12, (1.8, 1.2, 1.1))
    label("<< REWIND", 0.9, (-1.5, 29.5, 4.6), "cyan", "navy", 4.0)
@beat(V(1.0, 21.0, 2.2), V(0.0, 26.0, 2.0), 30)
def b4():
    place("Tej", -0.8, 26, 0, ("sprint",)); ticket((-0.4, 25.6, 2.2), 1.0, (0, 0, 0.3)); ticket((0.2, 25.6, 1.8), 1.0, (0, 0, -0.3))
# ---- H2 mistake 1
@beat(V(7.0, 21.5, 2.4), V(3.0, 26.0, 2.3), 28)
def b5():
    track_long(); place("Tej", 3.0, 26, 0, ("sprint",))
    for k in range(7): ticket((-0.6 - 0.7 * k, 26 + random.uniform(-0.9, 0.9), 1.3 + random.uniform(0, 1.8)), 1.1, (0, random.uniform(-.4, .4), random.uniform(0, 6)))
@beat(V(4.6, 23.4, 0.55), V(3.0, 26.0, 0.6), 24)
def b6():
    track_long(); place("Tej", 3.0, 26, 0, ("sprint",))
@beat(V(7.5, 21.0, 1.8), V(3.0, 26.0, 1.2), 24)
def b7():
    track_long(); collapse("Tej", 3.0, 26, 0); ticket((2.7, 26, 1.7), 1.1, (1.2, 0, 0.3))
# ---- low: fix 1
@beat(V(-1.0, 17.5, 4.2), V(0.5, 26.0, 0.5), 16)
def b8():
    track_short(); tape(); place("Tej", -7.6, 26, 0, ("base",))
@beat(V(10.8, 21.0, 2.6), V(7.2, 28.0, 3.0), 24)
def b9():
    track_short(); tape(); calendar_exam((8.3, 29.4, 4.0)); place("Tej", 5.8, 25.6, 0, ("shrug",))
@beat(V(5.0, 21.5, 2.4), V(9.0, 26.0, 1.4), 24)
def b10():
    track_short(True); tape(); place("Tej", 6.2, 25.4, 0, ("gesture",))
# ---- H3 mistake 2
@beat(V(-0.5, 21.0, 2.6), V(0.0, 26.0, 1.4), 30)
def b11():
    track_short(); backpack((0, 26, 0.05)); place("Tej", -1.7, 25.5, 0, ("reach_low",))
    for k in range(9): ticket((random.uniform(-0.3, 0.3), 26 + random.uniform(-0.15, 0.15), 1.6 + 0.13 * k), 1.0, (random.uniform(-.5, .5), random.uniform(-.3, .3), random.uniform(0, 3)))
@beat(V(1.5, 20.0, 3.0), V(0.0, 27.0, 2.8), 28, tags=("Arjun",))
def b12():
    track_short(); backpack((0, 26, 0.05)); place("Arjun", -1.6, 26.7, 0, ("reach_low",)); place("Tej", 1.6, 26.0, 180, ("shock",))
    scatter_tickets((0, 26, 1.8), 14, (2.2, 1.4, 1.2)); bang(0.0, 28.6, 4.6, 0.75)
# ---- low: fix 2
@beat(V(-2.5, 22.0, 2.6), V(0.4, 26.0, 1.3), 28)
def b13():
    track_short(); backpack((0, 26, 0.05), stuffed=False); place("Tej", -1.7, 25.4, 0, ("gesture",))
    for k in range(12): ticket((1.5 + 0.02 * k, 26.2, 0.2 + 0.05 * k), 1.0, (1.5, 0, 0.05 * k))
@beat(V(-1.0, 22.0, 3.0), V(-1.0, 26.4, 2.8), 34, tags=("Sana",))
def b14():
    track_short(); place("Sana", -1.0, 26.4, -90, ("hold_up",))
    for i, (lab, k) in enumerate((("S", "green"), ("M", "yel"), ("L", "orange"))): label(lab, 0.9, (-2.3 + i * 1.3, 26.3, 4.2), "black", k, 0.0, 0.6)
    for i in range(5): ticket((-2.3 + i * 0.7, 25.0, 1.2), 0.9, (0, 0, 0))
@beat(V(0.5, 21.2, 2.2), V(0.0, 26.0, 1.4), 30)
def b15():
    track_short(); backpack((0, 26, 0.05), stuffed=False, closed=True); place("Tej", -1.7, 25.5, 0, ("thumbs",))
@beat(V(0.0, 21.0, 2.0), V(0.0, 26.0, 1.6), 30)
def b16():
    track_short(); backpack((0, 26, 0.05), stuffed=False, closed=True); label("OK", 1.0, (0, 25.2, 2.4), "white", "dgreen", 2.0, 0.3)
# ---- H4 mistake 3 (dusk)
@beat(V(4.0, 20.5, 3.0), V(8.4, 26.0, 1.8), 24, exp=-0.9)
def b17():
    track_short(True); tape(); place("Tej", 7.7, 26, 0, ("reach",)); ticket((8.35, 25.6, 2.0), 1.1, (0, 0, 0))
@beat(V(6.5, 23.0, 1.8), V(9.5, 26.0, 1.8), 28, exp=-1.2)
def b18():
    track_short(); tape(True); place("Tej", 9.6, 26, 0, ("sprint",))
@beat(V(5.0, 22.0, 1.8), V(10.5, 26.0, 1.6), 26, exp=-1.2)
def b19():
    track_short(); tape(True); place("Tej", 12.5, 26, 0, ("sprint",), z=1.2)
# ---- LOWEST point
@beat(V(7.0, 24.0, 2.7), V(10.2, 26.4, 2.4), 40, tags=("Arjun",), exp=-1.4)
def b20():
    place("Tej", 9.4, 26.4, -90, ("dejected",)); place("Arjun", 12.4, 26.4, 180, ("hand_on",)); tape(True)
@beat(V(9.6, 22.0, 2.4), V(9.6, 26.0, 1.9), 38, exp=-1.4)
def b21():
    place("Tej", 9.6, 26.4, -90, ("dejected",)); ticket((9.9, 25.4, 1.25), 1.2, (0, 0, 0.15))
# ---- H5 payoff
@beat(V(6.8, 21.8, 2.6), V(11.4, 26.2, 2.9), 30, exp=-0.3)
def b22():
    place("Tej", 9.0, 26.4, 0, ("point",)); glider((10.7, 26.1, 2.9)); box("SB4_tray", 12.2, 13.8, 26.0, 26.5, 2.15, 2.4, M("cyan", 1.5)); label("NEXT SPRINT", 0.5, (13.0, 26.0, 3.6), "white", "dblue", 2.0)
@beat(V(0.5, 20.0, 3.0), V(0.5, 30.5, 2.8), 24, tags=("Meera", "Arjun", "Sana"))
def b23():
    for w, x in (("Meera", -4.0), ("Arjun", -1.2), ("Tej", 1.6), ("Sana", 4.6)): place(w, x, 30.5, -90, ("base",))
    curtain((4.875, 33.2, 4.9)); sticky((-1.4, 29.2, 5.0), "red"); sticky((4.4, 29.2, 5.0), "green")
    for k in range(4): ticket((4.2 + 0.25 * k, 33.3, 3.4), 0.8)
@beat(V(1.4, 24.5, 3.0), V(1.4, 30.5, 3.2), 30, tags=("Arjun", "Sana"))
def b24():
    place("Arjun", 0.2, 30.5, -90, ("gesture2",)); place("Sana", 2.6, 30.5, -90, ("thumbs",)); sticky((0.0, 29.3, 5.0), "red"); sticky((2.8, 29.3, 5.0), "green")
# ---- low: steal this
@beat(V(1.2, 26.0, 3.4), V(1.8, 30.5, 3.3), 32)
def b25():
    place("Tej", 1.6, 30.5, -90, ("gesture",)); bulb((1.6, 29.8, 5.0)); mini_cal((3.0, 29.6, 3.4))
@beat(V(2.0, 24.0, 3.0), V(1.5, 30.5, 3.0), 24)
def b26():
    place("Tej", 5.0, 30.0, -90, ("point",))
    box("SB4_fp", -2.0, -1.94, 30.5, 30.56, 1.8, 4.0, M("white")); box("SB4_fl", -1.94, -1.0, 30.5, 30.52, 3.2, 4.0, M("red", 2.0))
    backpack((0, 30.5, 2.0), stuffed=False, closed=True, s=0.9); curtain((2.0, 30.5, 3.0))
# ---- H6 the loop + ending
STN_NAMES = ["PLAN", "WORK", "SHOW", "IMPROVE", "REPEAT"]
STN_COL = {"PLAN": "dblue", "WORK": "dorange", "SHOW": "purple", "IMPROVE": "dgreen", "REPEAT": "dred"}
LOOP_R = 5.2; LOOP_C = Vector((0.0, 27.0, 0.0)); THETA0 = 200.0
def station_pos(i, theta_deg):
    a = math.radians(theta_deg - 72.0 * i); return Vector((LOOP_C.x + LOOP_R * math.cos(a), LOOP_C.y + LOOP_R * math.sin(a), 0.0))
def cone(name, radius, depth, material, parent=None):
    me = D.meshes.new(name); bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=16, radius1=radius, radius2=0.0, depth=depth)
    bm.to_mesh(me); bm.free(); me.materials.append(material); o = D.objects.new(name, me); sc.collection.objects.link(o)
    if parent: o.parent = parent
    return o
def chevron(name, x, y, a, parent):
    """flat arrowhead on the floor pointing clockwise (tangent) at ring angle a"""
    tx, ty = math.sin(a), -math.cos(a); nx, ny = math.cos(a), math.sin(a)
    tip = (x + tx * 0.38, y + ty * 0.38, 0.3); l = (x - tx * 0.18 + nx * 0.3, y - ty * 0.18 + ny * 0.3, 0.3); r_ = (x - tx * 0.18 - nx * 0.3, y - ty * 0.18 - ny * 0.3, 0.3)
    m_ = (x - tx * 0.02, y - ty * 0.02, 0.3)
    me = D.meshes.new(name); me.from_pydata([tip, l, m_, r_], [], [(0, 1, 2), (0, 2, 3)]); me.update(); me.materials.append(M("cyan", 4.0))
    o = D.objects.new(name, me); sc.collection.objects.link(o); o.parent = parent; return o
def build_loop(light=5, theta=THETA0):
    """The Scrum loop as a rotating carousel: a glowing ring with clockwise arrows and 5 stations (each: platform + icon + label plate).
    Returns handles so the animation can rotate the stations and light them up one word at a time."""
    root = grp("SB4_ringroot", (LOOP_C.x, LOOP_C.y, 0.0))
    ring = torus("SB4_ring", LOOP_R, 0.11, M("cyan", 3.0), root); ring.location = (0, 0, 0.22)
    chevs = []
    for k in range(10):
        a = TAU * (k + 0.5) / 10.0; chevs.append(chevron("SB4_chev", LOOP_R * math.cos(a), LOOP_R * math.sin(a), a, root))
    stations = {}; plats = {}
    for i, name in enumerate(STN_NAMES):
        p = station_pos(i, theta); g = grp("SB4_stn_" + name, p); stations[name] = g
        pm = mat("SB4_plat_" + name, C[STN_COL[name]], 0.4, 0.3); plats[name] = pm
        cyl("SB4_pl", 0, 0, 0.0, 0.16, 1.05, pm, 40, g)
        cyl("SB4_plr", 0, 0, 0.16, 0.19, 0.9, M("white", 0.0, 0.3), 40, g)
        if name == "PLAN":
            b = backpack((0, 0, 0.19), stuffed=False, closed=True, s=0.95); b.parent = g
        elif name == "WORK":
            for j in range(3): bv(box("SB4_wt", -0.85 + j * 0.58, -0.3 + j * 0.58, -0.42, 0.42, 0.19, 0.27, M("track" if j % 2 == 0 else "track2"), g), 0.02)
            cyl("SB4_pole", 0.78, 0.0, 0.19, 1.7, 0.035, M("white"), 8, g); box("SB4_flag", 0.78, 1.3, -0.01, 0.01, 1.2, 1.65, M("red", 0.8), g)
            sw = cyl("SB4_swf", -0.2, -0.05, -0.03, 0.03, 0.42, M("white", 0.3), 28, g); sw.location = (-0.1, -0.1, 1.15); sw.rotation_euler = (math.radians(90), 0, 0)
            sr = torus("SB4_swr", 0.42, 0.045, M("black"), g); sr.location = (-0.1, -0.13, 1.15); sr.rotation_euler = (math.radians(90), 0, 0)
            box("SB4_swh", -0.12, -0.08, -0.16, -0.14, 1.15, 1.46, M("red"), g); box("SB4_swh2", -0.1, 0.1, -0.16, -0.14, 1.13, 1.17, M("black"), g)
        elif name == "SHOW":
            c = curtain((0, 0, 1.0)); c.parent = g; cyl("SB4_stage", 0, 0, 0.19, 0.3, 0.9, M("gold", 0.2), 28, g)
        elif name == "IMPROVE":
            s1 = sticky((-0.35, 0.0, 0.95), "green"); s1.parent = g; s2 = sticky((0.3, 0.0, 0.7), "red"); s2.parent = g
            b2 = bulb((0.0, 0.0, 1.65)); b2.parent = g
        else:
            t2 = torus("SB4_rp", 0.52, 0.075, M("cyan", 2.0), g); t2.location = (0, 0, 1.05); t2.rotation_euler = (math.radians(90), 0, 0)
            ah = cone("SB4_rah", 0.2, 0.4, M("cyan", 2.0), g); ah.location = (0.52, 0.0, 1.0); ah.rotation_euler = (math.radians(180), 0, 0)
        label(name, 0.5, (0, -0.05, 2.45), "gold", "navy", 3.0, 0.0, parent=g)
    return dict(root=root, ring=ring, chevs=chevs, stations=stations, plats=plats)
@beat(V(0.0, 12.0, 5.7), V(0.0, 27.2, 0.5), 22)
def b27():
    build_loop(5)
@beat(V(0.0, 11.5, 3.3), V(0.0, 24.0, 2.9), 17, tags=("Meera", "Arjun", "Sana"))
def b28():
    build_loop(5)
    for w, x in (("Meera", -3.9), ("Arjun", -1.3), ("Tej", 1.3), ("Sana", 3.9)): place(w, x, 19.8, -90, ("wave_a",))
@beat(V(-1.0, 20.0, 3.2), V(0.0, 27.0, 3.0), 26)
def b29():
    t = torus("SB4_ring", 5.5, 0.14, M("cyan", 4.0)); t.location = (0, 27.0, 0.15)
    padlock((0, 27, 3.0), 1.5); ticket((0.0, 26.3, 3.9), 1.2, (0, 0, 0)); T("3?", 0.5, (0.0, 26.27, 3.9), "red", 3.0)
    for i, lab in enumerate(("5", "8", "?")): ticket((-3.2 + i * 1.6 + (3.0 if i == 2 else 0), 28.0, 2.2 + 0.5 * i), 1.0, (0, 0, 0.3 * i), label=lab)
@beat(V(0.0, 17.0, 2.6), V(0.0, 28.0, 3.4), 20)
def b30():
    t = torus("SB4_ring", 5.5, 0.14, M("cyan", 4.0)); t.location = (0, 27.0, 0.15)
    place("Tej", -2.6, 24.5, 0, ("sprint",), z=2.2); ng = neon((3.4, 33.3, 4.4)); ng.scale = (1.45, 1.45, 1.45); padlock((-6.0, 33.2, 4.4), 0.9)

# ------------------------------------------------------------------ collision check (3D bounding boxes: characters vs props, character vs character, prop vs prop)
ALLOW = {frozenset(x) for x in (("tape", "Tej"), ("tape", "ticket"), ("bag", "ticket"), ("glider", "ticket"))}
def bbox_of(names):
    lo = Vector((1e9, 1e9, 1e9)); hi = Vector((-1e9, -1e9, -1e9)); dg = bpy.context.evaluated_depsgraph_get(); n = 0
    for nm in names:
        o = D.objects.get(nm)
        if not o or o.type not in ('MESH', 'FONT', 'CURVE'): continue
        e = o.evaluated_get(dg)
        for c in e.bound_box:
            w = e.matrix_world @ Vector(c); n += 1
            for k in range(3): lo[k] = min(lo[k], w[k]); hi[k] = max(hi[k], w[k])
    return (lo, hi) if n else None
def char_bbox(who):
    a = ARMS[who]; return bbox_of([o.name for o in D.objects if o.parent == a and o.type == 'MESH'])
def collisions(idx):
    boxes = {t: bbox_of(v) for t, v in REG.items() if t != "ticket"}
    for w in ARMS:
        if ARMS[w].location.x > -50: boxes[w] = char_bbox(w)
    keys = [k for k, v in boxes.items() if v]; out = []
    for i, a in enumerate(keys):
        for b_ in keys[i + 1:]:
            if frozenset((a, b_)) in ALLOW: continue
            A, B_ = boxes[a], boxes[b_]; tol = 0.02
            if all(A[0][k] < B_[1][k] - tol and B_[0][k] < A[1][k] - tol for k in range(3)): out.append((a, b_))
    for pr in out: print("SB4 COLLIDE beat %02d: %s x %s" % (idx, pr[0], pr[1]), flush=True)
    return out
# ------------------------------------------------------------------ render
proj = {}
ONLY = set(int(x) for x in os.environ.get("SB_ONLY", "").split(",") if x)
for i, b in enumerate(B, 1):
    if ONLY and i not in ONLY: continue
    park(); sc.view_settings.exposure = b["exp"]; bpy.context.view_layer.update()
    REG.clear(); b["fn"](); bpy.context.view_layer.update(); collisions(i)
    loc = b["loc"](); aim = b["aim"]()
    CAM.location = loc; CAM.data.lens = b["lens"]; CAM.rotation_euler = (aim - loc).to_track_quat('-Z', 'Y').to_euler(); bpy.context.view_layer.update()
    tags = {}
    for w in b["tags"]:
        u, v, z = world_to_camera_view(sc, CAM, hp(w, 0.9))
        if z > 0 and 0.02 < u < 0.98 and 0.02 < v < 0.98: tags[w] = (u * 540, (1 - v) * 960, z)
    proj["%02d" % i] = tags
    r.filepath = os.path.join(OUT, "sb_%02d.png" % i)
    import time
    for _try in range(6):
        try: bpy.ops.render.render(write_still=True); break
        except RuntimeError as ex: print("SB4 retry", i, ex, flush=True); time.sleep(3)
    if os.environ.get("SB_SAVE"):
        os.makedirs(r"D:\NotJustTej_Ep04_v2\Scenes\storyboard_v4_beats", exist_ok=True)
        bpy.ops.wm.save_as_mainfile(filepath=r"D:\NotJustTej_Ep04_v2\Scenes\storyboard_v4_beats\beat_%02d.blend" % i, copy=True)
    for n in set(D.objects.keys()) - SNAP: D.objects.remove(D.objects[n], do_unlink=True)
    print("SB4 beat %02d done" % i, flush=True)
sc.view_settings.exposure = 0.0
_pf = os.path.join(OUT, "sb_proj.json"); _old = json.load(open(_pf)) if (ONLY and os.path.exists(_pf)) else {}
_old.update(proj); json.dump(_old, open(_pf, "w"), indent=1)
print("SB4 ALL DONE", len(B))
