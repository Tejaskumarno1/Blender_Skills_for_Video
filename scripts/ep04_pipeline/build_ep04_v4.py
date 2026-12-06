"""NOT JUST TEJ - Ep04 v4 ANIMATION builder (silent; the voice track is added afterwards).
Re-uses the 30 storyboard beats (storyboard_ep04_v4.py: set dressing, character set-ups, cameras) and animates them:
  * every beat is timed by Audio\\vo_v4\\timeline.json (beat length = its voice line), so the existing voice stays valid
  * characters: real foot-locked walking / running between set-ups (teammates WALK IN), pose blends, run-in-place on a scrolling track,
    the collapse on the track, frozen mid-air sprinter for the hook, wave loop for the finale
  * props: each beat's props appear at the whip and vanish at the next one; tickets explode out of Meera's stack / the bag; BANG pops after the burst
  * camera: ONE continuous take = TrackTo + keyed aim + keyed lens; each beat holds its storyboard framing with a slow push, whips to the next one
  blender -b D:\\NotJustTej_Ep04_v2\\Scenes\\Ep04_Office.blend -P build_ep04_v4.py --factory-startup
  -> D:\\NotJustTej_Ep04_v2\\Scenes\\Ep04_Animation_v4.blend"""
import bpy, math, json, time, os
T0 = time.time()
def log(*a): print("BUILD4 [%4ds]" % (time.time() - T0), *a, flush=True)
SRC = open(r"D:\NotJustTej_Ep04_v2\Scripts\storyboard_ep04_v4.py", encoding="utf-8").read()
MARK = "# ------------------------------------------------------------------ render"
assert SRC.count(MARK) == 1
exec(compile(SRC[:SRC.index(MARK)], "storyboard_ep04_v4.py", "exec"))       # set dressing, rigs, props, beats B[]
OUT = r"D:\NotJustTej_Ep04_v2\Scenes\Ep04_Animation_v4.blend"
TAU = 2 * math.pi
TL = json.load(open(r"D:\NotJustTej_Ep04_v2\Audio\vo_v4\timeline.json"))
sc.render.fps = 24; FPS = 24
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 1080, 1920, 100
F0 = [t["frame"] for t in TL] + [TL[-1]["frame"] + TL[-1]["len"]]          # beat start frames (+ end)
FEND = F0[-1] + 12; sc.frame_start, sc.frame_end = 1, FEND
log("beats", len(B), "frames", FEND, "= %.1f s" % (FEND / 24))
ARR = 3            # frame offset after a beat starts at which characters have arrived in their set-up (the whip is over)

# ------------------------------------------------------------------ capture every beat: characters, camera, props
_orig_place = place
LASTNAMES = {}
def place(who, x, y, yaw, names=("base",), z=0.04, lie=False):          # noqa: F811  (rebinds the global the beat functions call)
    LASTNAMES[who] = tuple(names); _orig_place(who, x, y, yaw, names, z, lie)
RIGQ = {w: R for w, R in RIGS.items()}

# ------------------------------------------------------------------ a proper RUN cycle (replaces the walk-with-a-lean that read as "girl running")
# big knee drive, heel kick, elbows bent ~88 degrees pumping close to the body, forward lean, head level
RUN_N = 12
STUMBLE = {LU: ("dir", (0.55, -0.05, -0.8)), LL: ("dir", (0.35, -0.05, -0.93)), RU: ("dir", (-0.7, 0.05, -0.7)), RL: ("dir", (-0.98, 0.05, -0.1)),
           R_: ("dir", (0.7, 0.55, 0.5)), RF: ("dir", (0.9, 0.4, 0.25)), L_: ("dir", (0.6, -0.55, 0.5)), LF: ("dir", (0.85, -0.4, 0.2)),
           "mixamorig:Spine": ("rot", "right", -38), HEAD: ("rot", "right", 12)}
BRACE = {LU: ("dir", (0.45, -0.05, -0.88)), LL: ("dir", (-0.55, -0.05, -0.83)), RU: ("dir", (0.2, 0.05, -0.97)), RL: ("dir", (-0.85, 0.05, -0.5)),
         R_: ("dir", (0.55, 0.28, -0.78)), RF: ("dir", (0.45, 0.15, -0.88)), L_: ("dir", (0.55, -0.28, -0.78)), LF: ("dir", (0.45, -0.15, -0.88)),
         "mixamorig:Spine": ("rot", "right", -62), HEAD: ("rot", "right", 20)}
def _run_leg(phi):
    phi %= 1.0
    a = math.radians(12 + 47 * math.cos(TAU * (phi - 0.8)))
    if 0.3 <= phi < 0.8: k = math.radians(22 + 85 * math.sin(math.pi * (phi - 0.3) / 0.5))
    else:
        u = ((phi - 0.8) % 1.0) / 0.5; k = math.radians(22 + 14 * math.sin(math.pi * u))
    return a, k
def run_spec(phi, foot):
    aL, kL = _run_leg(phi); aR, kR = _run_leg(phi + 0.5); sp = {}
    def leg(a, k, side): return ("dir", (math.sin(a), side * 0.05, -math.cos(a))), ("dir", (math.sin(a - k), side * 0.04, -math.cos(a - k)))
    sp[LU], sp[LL] = leg(aL, kL, -1); sp[RU], sp[RL] = leg(aR, kR, 1)
    sp[LFT] = ("dir", foot["L"]); sp[RFT] = ("dir", foot["R"])
    def arm(alpha, side):
        beta = alpha + math.radians(88)
        return ("dir", (math.sin(alpha), side * 0.16, -math.cos(alpha))), ("dir", (math.sin(beta), side * 0.10, -math.cos(beta)))
    aRm = math.radians(6 + 44 * math.cos(TAU * (phi - 0.8))); aLm = math.radians(6 + 44 * math.cos(TAU * (phi + 0.5 - 0.8)))
    sp[R_], sp[RF] = arm(aRm, 1); sp[L_], sp[LF] = arm(aLm, -1)
    sp["mixamorig:Spine"] = ("rot", "right", -12); sp[HEAD] = ("rot", "right", 7)
    return sp
for _w, _rg in RIGQ.items():
    _rg.runQ = [solve_pose(_rg.arm, run_spec(k / RUN_N, _rg.foot)) for k in range(RUN_N)]
    _rest = _rg._low_foot({}); _rg.runbobtab = [_rest - _rg._low_foot(q) for q in _rg.runQ]
    _rg.rstride = _rg.L * 1.34
    _rg.Q["stumble"] = solve_pose(_rg.arm, STUMBLE); _rg.Q["brace"] = solve_pose(_rg.arm, BRACE)
def run_pose(rig, phi):
    x = (phi % 1.0) * RUN_N; i = int(x) % RUN_N; t = x - int(x); a, b = rig.runQ[i], rig.runQ[(i + 1) % RUN_N]
    return {bn: slerp(a[bn], b[bn], t) for bn in a}
def run_bob(rig, phi):
    x = (phi % 1.0) * RUN_N; i = int(x) % RUN_N; t = x - int(x); s_ = (1 - math.cos(math.pi * t)) / 2
    return lerp(rig.runbobtab[i], rig.runbobtab[(i + 1) % RUN_N], s_)
log("run cycle ready; Tej leg %.2f run-stride %.2f" % (RIGQ["Tej"].L, RIGQ["Tej"].rstride))
LOOP_CALLS = []; LOOPS = {}
_BL = build_loop
def build_loop(*a, **k):                      # noqa: F811  (the beat functions call this global)
    r_ = _BL(*a, **k); LOOP_CALLS.append(r_); return r_
# glass: EEVEE screen-space transmission shimmers frame to frame at preview sample counts -> plain alpha glass, blended (no noise)
for _m in D.materials:
    if _m.use_nodes:
        _n = _m.node_tree.nodes.get("Principled BSDF")
        if _n and "Transmission Weight" in _n.inputs and _n.inputs["Transmission Weight"].default_value > 0.001:
            _n.inputs["Transmission Weight"].default_value = 0.0; _n.inputs["Alpha"].default_value = 0.28 if "Frosted" in _m.name else 0.14
            _n.inputs["Roughness"].default_value = 0.1; _m.surface_render_method = 'BLENDED'; _m.use_backface_culling = True
# ------------------------------------------------------------------ STYLE: the office was a cool desaturated grey-blue with black gear; the characters are warm,
# saturated, matte "vinyl toys". Re-tint the whole set to a warm toy palette (still readable), lift the blacks, calm the glossy reflections.
import colorsys
WARM = {"EP4_Wall": (0.86, 0.66, 0.50), "EP4_Floor": (0.70, 0.52, 0.34), "EP4_Ceiling": (0.93, 0.89, 0.82), "EP4_Carpet": (0.26, 0.52, 0.56), "EP4_Acoustic": (0.40, 0.62, 0.62),
        "EP4_DoorPanel": (0.62, 0.42, 0.30), "EP4_DeskFrame": (0.36, 0.25, 0.22), "EP4_DeskTop": (0.80, 0.56, 0.34), "EP4_Trim": (0.45, 0.30, 0.24), "OFF_DarkWood": (0.42, 0.26, 0.16)}
for _m in D.materials:
    if not _m.use_nodes or _m.name.startswith(("tripo_", "MAT_Studio", "SB4_", "A_", "Mouth", "Brow", "Eye", "FX")): continue
    if not (_m.name.startswith("EP4_") or _m.name.startswith("OFF_")): continue
    _n = _m.node_tree.nodes.get("Principled BSDF")
    if not _n or any(x.type == "TEX_IMAGE" for x in _m.node_tree.nodes): continue
    if _n.inputs["Emission Strength"].default_value > 0.05: continue
    if "Glass" in _m.name or "FrostedGlass" in _m.name: continue
    r_, g_, b_, _a = _n.inputs["Base Color"].default_value
    if _m.name in WARM: r_, g_, b_ = WARM[_m.name]
    else:
        h_, s_, v_ = colorsys.rgb_to_hsv(r_, g_, b_)
        if s_ < 0.22: r_, g_, b_ = colorsys.hsv_to_rgb(0.07, 0.16 + s_ * 0.4, max(0.30, v_ * 0.9 + 0.20))             # grey/white gear -> warm cream / warm grey, no pure blacks
        else: r_, g_, b_ = colorsys.hsv_to_rgb(h_, min(1.0, s_ * 1.18), max(0.30, v_ * 1.06))                           # coloured props: a little richer
    _n.inputs["Base Color"].default_value = (r_, g_, b_, 1.0)
    _n.inputs["Roughness"].default_value = max(0.55, _n.inputs["Roughness"].default_value)
log("environment re-tinted to the warm toy palette")
exec(compile(open(r"D:\NotJustTej_Ep04_v2\Scripts\faces_ep04.py", encoding="utf-8").read(), "faces_ep04.py", "exec"))
TEJ_FACE = load_tej_stickers(); ANCH = add_teammate_mouths(TEJ_FACE); log("face stickers ready:", len(TEJ_FACE), "objects")
SNAP_CH = {w: [] for w in ARMS}; CAMKEYS = []; PROPS = []; EXTRA = {}
for i, b in enumerate(B):
    park(); LASTNAMES.clear(); REG.clear(); before = set(D.objects.keys()); sc.view_settings.exposure = 0.0; bpy.context.view_layer.update()
    _nl = len(LOOP_CALLS); b["fn"](); bpy.context.view_layer.update(); LOOPS[i] = LOOP_CALLS[-1] if len(LOOP_CALLS) > _nl else None
    new = [n for n in D.objects.keys() if n not in before]
    for w, a in ARMS.items():
        off = a.location.x < -50
        SNAP_CH[w].append(dict(loc=Vector(a.location), rot=tuple(a.rotation_euler), off=off, names=LASTNAMES.get(w, ("base",)),
                               q={bn: a.pose.bones[bn].rotation_quaternion.copy() for bn in RIGQ[w].bones}))
    loc = b["loc"](); aim = b["aim"](); CAMKEYS.append((Vector(loc), Vector(aim), b["lens"], b["exp"]))
    PROPS.append(dict(new=new, bang=list(REG.get("bang", []))))
# treadmill run is in place at x = 2.0 (beats 5-6); the run through the tape (beats 18-19) is one continuous run along a path
for _k in (4, 5): SNAP_CH["Tej"][_k]["loc"] = Vector((2.0, SNAP_CH["Tej"][_k]["loc"].y, SNAP_CH["Tej"][_k]["loc"].z))
SPEED_WALK = 3.4; SPEED_RUN = 3.0 * RIGQ["Tej"].rstride          # 1.5 run cycles per second
RUN_PATH = Path([(7.7, 26.0), (10.8, 26.0), (13.2, 28.2), (13.6, 30.3)], radius=1.4)
RUN_DS = trapezoid_progress(RUN_PATH.length, SPEED_RUN * 1.05 / FPS, ease=0.3); RUN_N_FR = len(RUN_DS) - 1
STRIKES = []
RS = F0[17] - 2; RE = RS + RUN_N_FR; FC = RS + next(i_ for i_, d_ in enumerate(RUN_DS) if d_ >= 0.7)      # FC = the frame he breaks the tape
_hx, _hy, _hd = RUN_PATH.at(RUN_PATH.length)
_q_end = {bn: v.copy() for bn, v in RIGQ["Tej"].Q["base"].items()}
for bn, v in RIGQ["Tej"].Q["dejected"].items(): _q_end[bn] = v.copy()
SNAP_CH["Tej"][18].update(loc=Vector((_hx, _hy, 0.04)), rot=(0.0, 0.0, _hd + math.pi / 2), names=("dejected",), q={bn: _q_end.get(bn, Quaternion((1, 0, 0, 0))) for bn in RIGQ["Tej"].bones})
log("run-through: %d frames (%d..%d), tape tears at frame %d, speed %.1f u/s" % (RUN_N_FR, RS, RE, FC, SPEED_RUN))
log("captured", {w: sum(1 for s in v if not s["off"]) for w, v in SNAP_CH.items()}, "on-stage beats")

# ------------------------------------------------------------------ characters: bake
def lerp_angle(a, b, t):
    d = (b - a + math.pi) % TAU - math.pi; return a + d * t
ARRIVE_X = {"Meera": -10.5, "Arjun": -10.5, "Tej": 10.5, "Sana": 10.5}      # they enter from the frame edges, two from each side
LATE = {27: 76}                                                                   # beat 28: arrive near its end so the walk plays ON screen
RUN_BEATS = {5, 6}                                   # Tej sprints in place on a scrolling track
def make_plan(w):
    S = SNAP_CH[w]; n = len(S); t_arr = [F0[i] + LATE.get(i, ARR) for i in range(n)]; TR = [None] * n
    for k in range(1, n):
        A, Bk = S[k - 1], S[k]; W1 = t_arr[k]; prev_arrive = t_arr[k - 1]
        pa = Vector((A["loc"].x, A["loc"].y)); pb = Vector((Bk["loc"].x, Bk["loc"].y)); sprint = "sprint" in Bk["names"]
        snap = dict(kind="snap", W0=F0[k] - 2, W1=F0[k] - 2)
        if A["off"] and Bk["off"]: TR[k] = snap; continue
        if Bk["off"]: TR[k] = snap; continue
        if A["off"]:                                                    # teammate walks in from the west
            pa = Vector((ARRIVE_X[w], pb.y)); A = dict(A); A["loc"] = Vector((pa.x, pa.y, 0.04)); A["rot"] = (0, 0, math.atan2(pb.y - pa.y, pb.x - pa.x) + math.pi / 2)
            A["q"] = {bn: Quaternion((1, 0, 0, 0)) for bn in A["q"]}; S[k - 1] = dict(S[k - 1], arrive=A)
        d = (pb - pa).length
        if d < 0.35: TR[k] = dict(kind="blend", W0=W1 - 10, W1=W1); continue
        spd = SPEED_RUN if sprint else SPEED_WALK
        path = Path([pa, pb], radius=1.0); ds = trapezoid_progress(path.length, spd / FPS); need = len(ds) - 1
        W0 = W1 - need
        if W0 < prev_arrive + 2:
            avail = W1 - (prev_arrive + 2)
            if avail >= need * 0.85 and not A.get("off") and d < 14: ds = trapezoid_progress(path.length, path.length / max(8, avail) * 1.25 * 0 + path.length / max(8, avail - 2)); need = len(ds) - 1; W0 = W1 - need
            else: TR[k] = snap; continue
        TR[k] = dict(kind="walk", W0=W0, W1=W1, path=path, ds=ds, n=need, sprint=sprint, A=A)
    return t_arr, TR
def bake_character(w):
    rig = RIGQ[w]; S = SNAP_CH[w]; arm = rig.arm; t_arr, TR = make_plan(w); n = len(S)
    xs, ys, zs, rxs, rzs = [], [], [], [], []; quat = {bn: [] for bn in rig.bones}
    sprintQ = rig.Q["sprint"]; last_rz = None
    def pose_of(s): return s["q"]
    for f in range(1, FEND + 1):
        idx = 0
        for k in range(1, n):
            if TR[k] and f >= TR[k]["W0"]: idx = k
        s = S[idx]; tr = TR[idx] if idx > 0 else None
        loc = Vector(s["loc"]); rot = list(s["rot"]); q = {bn: v.copy() for bn, v in pose_of(s).items()}; bobz = 0.0
        if tr and f < tr["W1"]:
            A = tr.get("A") or S[idx - 1]; Bs = s
            if tr["kind"] == "blend":
                u = smooth((f - tr["W0"]) / max(1, tr["W1"] - tr["W0"]))
                loc = A["loc"].lerp(Bs["loc"], u); rot = [lerp_angle(A["rot"][c], Bs["rot"][c], u) if c == 2 else lerp(A["rot"][c], Bs["rot"][c], u) for c in range(3)]
                q = {bn: slerp(A["q"][bn], Bs["q"][bn], u) for bn in rig.bones}
            else:                                                       # walk / run
                i = max(0, min(tr["n"], f - tr["W0"])); d = tr["ds"][i]; x, y, hd = tr["path"].at(d)
                ww = smooth(min(1.0, (f - tr["W0"] + 1) / 7.0, (tr["W1"] - f + 1) / 7.0)); phi = d / (2 * rig.stride)
                u = (f - tr["W0"]) / max(1, tr["W1"] - tr["W0"]); loc = Vector((x, y, lerp(A["loc"].z, Bs["loc"].z, smooth(u))))
                base = A["q"] if u < 0.5 else Bs["q"]; wq = rig.walk_pose(phi)
                if tr["sprint"]: wq = run_pose(rig, d / (2 * rig.rstride))
                q = {bn: slerp(base[bn], wq.get(bn, base[bn]), ww) for bn in rig.bones}
                yaw0 = A["rot"][2] - math.pi / 2 if u < 0.5 else Bs["rot"][2] - math.pi / 2
                yaw = lerp_angle(yaw0, hd, ww) if ww < 1 else hd
                rot = [lerp(A["rot"][0], Bs["rot"][0], smooth(u)), 0.0, yaw + math.pi / 2]; bobz = (run_bob(rig, d / (2 * rig.rstride)) if tr['sprint'] else rig.bob(phi)) * ww
        # ---- Tej: continuous motion (treadmill run -> trip -> brace -> collapse, and the run through the tape)
        if w == "Tej":
            Fa = F0[4] + ARR; Fk0 = F0[6] - 14; Fk1 = F0[6] - 6; Fk2 = F0[6] + 3; Fk3 = F0[6] + 9; Fk4 = F0[6] + 20
            xr = S[4]["loc"].x; yr = S[4]["loc"].y; xc = S[6]["loc"].x; zc = S[6]["loc"].z
            def runq(ff): return run_pose(rig, (ff - Fa) * SPEED_RUN / FPS / (2 * rig.rstride))
            if Fa <= f < Fk0:                                                                   # sprinting in place on the track
                wr = smooth((f - Fa + 1) / 8.0); qr = runq(f)
                q = {bn: slerp(q[bn], qr.get(bn, q[bn]), wr) for bn in rig.bones}; bobz = run_bob(rig, (f - Fa) * SPEED_RUN / FPS / (2 * rig.rstride)) * wr
                if int(((f - Fa) * SPEED_RUN / FPS / (2 * rig.rstride)) * 2) != int(((f - 1 - Fa) * SPEED_RUN / FPS / (2 * rig.rstride)) * 2): STRIKES.append(f)
            elif Fk0 <= f <= Fk4:                                                               # the trip and the fall
                zb = (0.04 + zc) / 2 + 0.2; ex = lambda u: smooth(max(0.0, min(1.0, u)))
                if f < Fk1: u = ex((f - Fk0) / (Fk1 - Fk0)); A, B_, xa, xb, za, zb_ = runq(Fk0), rig.Q["stumble"], xr, xr + 0.25, run_bob(rig, (Fk0 - Fa) * SPEED_RUN / FPS / (2 * rig.rstride)), 0.04
                elif f < Fk2: u = ex((f - Fk1) / (Fk2 - Fk1)); A, B_, xa, xb, za, zb_ = rig.Q["stumble"], rig.Q["brace"], xr + 0.25, xr + 0.75, 0.04, zb
                else: u = ex((f - Fk2) / (Fk3 - Fk2)); A, B_, xa, xb, za, zb_ = rig.Q["brace"], S[6]["q"], xr + 0.75, xc, zb, zc
                q = {bn: slerp(A.get(bn, Quaternion((1, 0, 0, 0))), B_.get(bn, Quaternion((1, 0, 0, 0))), u) for bn in rig.bones}
                loc = Vector((lerp(xa, xb, u), yr, lerp(za, zb_, u)))
                if f > Fk3: loc.z = zc + 0.14 * math.sin(math.pi * (f - Fk3) / (Fk4 - Fk3)) * (1 - (f - Fk3) / (Fk4 - Fk3))
                bobz = 0.0
            if RS - 1 <= f <= RE + 8:                                                           # sprint through the finish tape and into the dark
                i = min(RUN_N_FR, max(0, f - RS)); d = RUN_DS[i]; x_, y_, hd_ = RUN_PATH.at(d); ph_ = d / (2 * rig.rstride)
                qrun = run_pose(rig, ph_)
                if f <= RE and i > 0 and int(ph_ * 2) != int((RUN_DS[i - 1] / (2 * rig.rstride)) * 2): STRIKES.append(f)
                if f <= RE:
                    wr = smooth((f - RS + 1) / 6.0); q = {bn: slerp(q[bn], qrun.get(bn, q[bn]), wr) for bn in rig.bones}
                    loc = Vector((x_, y_, 0.04)); rot = [0.0, 0.0, hd_ + math.pi / 2]; bobz = run_bob(rig, ph_) * wr
                else:
                    w_ = smooth((f - RE) / 8.0); qe = run_pose(rig, RUN_PATH.length / (2 * rig.rstride)); q = {bn: slerp(qe.get(bn, q[bn]), q[bn], w_) for bn in rig.bones}
        # ---- idle life: breathing, weight shift, head micro-looks (never on a walking/overridden frame)
        _walk = bool(tr and f < tr["W1"]); _tej_ovr = (w == "Tej") and ((F0[4] + ARR) <= f <= F0[6] + 20 or RS - 1 <= f <= RE + 8)
        if not _walk and not _tej_ovr:
            ph0 = {"Tej": 0.0, "Meera": 1.1, "Arjun": 2.3, "Sana": 3.4}[w]
            def addrot(bn, axis, ang):
                if bn in q: q[bn] = q[bn] @ Quaternion(axis, ang)
            addrot("mixamorig:Spine", (1, 0, 0), 0.016 * math.sin(f / 72.0 * TAU + ph0))
            addrot("mixamorig:Spine", (0, 0, 1), 0.012 * math.sin(f / 150.0 * TAU + ph0))
            addrot(HEAD, (0, 0, 1), 0.05 * math.sin(f / 130.0 * TAU + ph0 * 1.7) + 0.02 * math.sin(f / 41.0 * TAU + ph0))
            addrot(HEAD, (1, 0, 0), 0.025 * math.sin(f / 90.0 * TAU + ph0 * 0.6))
            addrot(R_, (0, 0, 1), 0.02 * math.sin(f / 60.0 * TAU + ph0)); addrot(L_, (0, 0, 1), -0.02 * math.sin(f / 60.0 * TAU + ph0 + 0.8))
            bobz += 0.012 * math.sin(f / 72.0 * TAU + ph0)
        # wave loop for the finale (beat 28 -> index 27) and the closing line-up
        if "wave_a" in s["names"] and not (tr and f < tr["W1"]):
            ph = (math.sin((f - 1) / 14.0 * TAU + {"Tej": 0, "Meera": 1.3, "Arjun": 2.6, "Sana": 3.9}[w]) + 1) / 2
            for bn in rig.Q["wave_a"]: q[bn] = slerp(rig.Q["wave_a"][bn], rig.Q["wave_b"][bn], ph)
        # frozen mid-air sprinter (hook): a slow hover so the freeze is alive
        if w == "Tej" and idx in (0, 1) and not (tr and f < tr["W1"]): bobz += 0.06 * math.sin((f - 1) / 36.0 * TAU)
        rz = rot[2]
        if last_rz is not None:
            while rz - last_rz > math.pi: rz -= TAU
            while rz - last_rz < -math.pi: rz += TAU
        last_rz = rz
        xs.append(loc.x); ys.append(loc.y); zs.append(loc.z + bobz); rxs.append(rot[0]); rzs.append(rz)
        for bn in rig.bones:
            v = q[bn]
            if quat[bn] and quat[bn][-1].dot(v) < 0: v = -v
            quat[bn].append(v)
    _, cb = new_action_for(arm, "AN4_" + w); arm.rotation_mode = 'XYZ'
    for i_, vals in enumerate((xs, ys, zs)): write_curve(cb, "location", i_, vals, "Object")
    write_curve(cb, "rotation_euler", 0, rxs, "Object"); write_curve(cb, "rotation_euler", 2, rzs, "Object")
    for bn in rig.bones:
        pth = 'pose.bones["%s"].rotation_quaternion' % bn
        for k in range(4): write_curve(cb, pth, k, [v[k] for v in quat[bn]], bn)
    return xs, ys
BAKED = {}
for w in ("Tej", "Meera", "Arjun", "Sana"):
    BAKED[w] = bake_character(w); log("baked", w)

# ------------------------------------------------------------------ props: visible during their beat; effects
def hidden_keys(o, show, hide):
    o.hide_render = True; o.hide_viewport = True; o.keyframe_insert("hide_render", frame=1); o.keyframe_insert("hide_viewport", frame=1)
    for prop, v, f in (("hide_render", False, show), ("hide_viewport", False, show), ("hide_render", True, hide), ("hide_viewport", True, hide)):
        setattr(o, prop, v); o.keyframe_insert(prop, frame=f)
    for prop in ("hide_render", "hide_viewport"):
        for fc in fcurves_of(o.animation_data.action):
            if fc.data_path == prop:
                for kp in fc.keyframe_points: kp.interpolation = 'CONSTANT'
SHIFT = {18: FC - (F0[17] - 2)}                 # the tape tears the moment he breaks through it
BANG_DELAY = 4
for i, P in enumerate(PROPS):
    show = max(1, F0[i] - 2 + SHIFT.get(i + 1, 0)); hide = F0[i + 1] - 2 + SHIFT.get(i + 2, 0) if i + 1 < len(PROPS) else FEND + 5
    for n in P["new"]:
        o = D.objects[n]; sh = show + (BANG_DELAY if n in P["bang"] else 0)
        hidden_keys(o, sh, hide)
        # treadmill: the ticks of the endless track scroll under the sprinter at EXACTLY his foot-lock speed; the belt slows as he trips
        if i + 1 in (5, 6, 7) and n.startswith("SB4_tick"):
            Fa_ = F0[4] + ARR; Fk0_ = F0[6] - 14; Fk1_ = F0[6] - 6
            def spd(ff): return 0.0 if ff < Fa_ else SPEED_RUN * (1.0 - smooth((ff - Fk1_) / 16.0))
            def offs(ff):
                tot = 0.0
                for q_ in range(Fa_, ff): tot += spd(q_) / FPS
                return tot
            f_a = max(show, Fa_ if i + 1 == 5 else show); f_b = min(hide, FEND)
            base = offs(f_a); shift = 1.15 * math.floor(base / 1.15)
            for ff in range(f_a, f_b + 1, 2): key(o, "location", ff, -(offs(ff) - shift), index=0, interp='LINEAR')
        # beat 29 (the tease): the padlock sways, the mystery tickets orbit it, so the long line never sits on a frozen picture
        if i + 1 == 29 and n.startswith("SB4_lock") and o.type == 'EMPTY' and o.parent is None:
            for ff in range(show, hide + 1, 3):
                key(o, "rotation_euler", ff, math.radians(24) * math.sin((ff - show) / 24.0 * TAU / 4.5), index=2, interp='BEZIER')
        if i + 1 == 29 and n.startswith("SB4_tk") and o.type == 'EMPTY' and o.parent is None and any(c.type == 'FONT' for c in o.children):
            _k = sum(1 for m_ in P["new"] if m_.startswith("SB4_tk") and D.objects[m_].type == 'EMPTY' and D.objects[m_].parent is None and any(c.type == 'FONT' for c in D.objects[m_].children) and m_ < n)
            for ff in range(show, hide + 1, 3):
                ang = math.radians(_k * 120 + 25.0 * (ff - show) / FPS)
                for j_, v_ in enumerate((0.0 + 3.6 * math.cos(ang), 27.2 + 1.4 * math.sin(ang), 2.7 + 0.45 * math.sin(ang * 2 + _k))): key(o, "location", ff, v_, index=j_, interp='LINEAR')
        # beat 22: the paper glider flies from Tej's hand to the NEXT SPRINT tray (it used to just hang there)
        if i + 1 == 22 and n.startswith("SB4_gl") and o.type == 'EMPTY' and o.parent is None:
            for ff in range(show + 3, min(hide, show + 3 + 46), 2):
                u = (ff - show - 3) / 44.0; u_ = smooth(min(1.0, u))
                pos = (lerp(10.7, 13.0, u_), 26.1 - 0.5 * math.sin(math.pi * u_), lerp(2.9, 3.05, u_) + 0.55 * math.sin(math.pi * u_))
                for j_, v_ in enumerate(pos): key(o, "location", ff, v_, index=j_, interp='LINEAR')
                key(o, "rotation_euler", ff, math.radians(60 + 25 * math.sin(u_ * 6.0)), index=0, interp='LINEAR'); key(o, "rotation_euler", ff, math.radians(18 * math.sin(u_ * 5.0)), index=2, interp='LINEAR')
        # beat 30: the NOT JUST TEJ sign pops on as the sign-off starts
        if i + 1 == 30 and n.startswith("SB4_neon") and o.type == 'EMPTY' and o.parent is None:
            key(o, "scale", show + 6, (0.01, 0.01, 0.01), interp='BEZIER'); key(o, "scale", show + 20, (1.6, 1.6, 1.6), interp='BEZIER'); key(o, "scale", show + 30, (1.45, 1.45, 1.45), interp='BEZIER')
        # ticket groups burst out (beat 3 from Meera's stack, beat 12 from the bag)
        if i + 1 in (3, 12) and n.startswith("SB4_tk") and o.type == 'EMPTY' and o.parent is None:
            c = Vector((-3.0, 26.5, 2.7)) if i + 1 == 3 else Vector((0.0, 26.0, 1.9)); fin = Vector(o.location); t0 = show + ARR
            for j in range(3): key(o, "location", t0, c[j], index=j, interp='BEZIER'); key(o, "location", t0 + 12, fin[j], index=j, interp='BEZIER')
            key(o, "scale", t0, (0.4, 0.4, 0.4), interp='BEZIER'); key(o, "scale", t0 + 12, (1.0, 1.0, 1.0), interp='BEZIER')
            for c_ in range(3):
                key(o, "rotation_euler", t0, 0.0, index=c_, interp='BEZIER'); key(o, "rotation_euler", t0 + 12, o.rotation_euler[c_], index=c_, interp='BEZIER')
# ---- the Scrum loop (beats 27-28): stations orbit the ring clockwise; each lights as its word is spoken; a spark travels station to station
OMEGA = 22.0; Fl0 = F0[26]; VOICE0 = Fl0 + 4; SPEECH = 122
TW = [VOICE0 + int(fr * SPEECH) for fr in (0.0, 0.20, 0.40, 0.58, 0.80)]
def theta_at(f): return THETA0 - OMEGA * max(0, f - Fl0) / FPS
def sprog(f):
    if f < TW[0]: return 0.0
    for i_ in range(4):
        if TW[i_] <= f < TW[i_ + 1]: return i_ + smooth((f - TW[i_]) / float(TW[i_ + 1] - TW[i_]))
    return 4.0 + (f - TW[4]) / 36.0
for idx in (26, 27):
    L_ = LOOPS.get(idx)
    if not L_: continue
    f_s = max(1, F0[idx] - 2); f_e = F0[idx + 1] - 2
    for ff in range(f_s, f_e + 1, 2):
        th = theta_at(ff)
        key(L_["root"], "rotation_euler", ff, math.radians(th - THETA0), index=2, interp='LINEAR')
        for i_, nm in enumerate(STN_NAMES):
            pp = station_pos(i_, th)
            for j_ in range(3): key(L_["stations"][nm], "location", ff, pp[j_], index=j_, interp='LINEAR')
    for i_, nm in enumerate(STN_NAMES):
        g_ = L_["stations"][nm]; t_ = TW[i_]
        for ff, sv in ((t_ - 8, 1.0), (t_ + 3, 1.38), (t_ + 22, 1.12)):
            if f_s <= ff <= f_e: key(g_, "scale", ff, (sv, sv, sv), interp='BEZIER')
        if f_s <= f_s: key(g_, "scale", f_s, (1.0, 1.0, 1.0) if idx == 26 and f_s < t_ - 8 else (1.12, 1.12, 1.12), interp='BEZIER')
for i_, nm in enumerate(STN_NAMES):
    L_ = LOOPS.get(26)
    if not L_: break
    sock = L_["plats"][nm].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]; t_ = TW[i_]
    for ff, ev in ((1, 0.3), (t_ - 8, 0.3), (t_ + 2, 5.0), (t_ + 30, 1.4)):
        sock.default_value = ev; sock.keyframe_insert("default_value", frame=ff)
# the travelling spark
_bm = bmesh.new(); bmesh.ops.create_icosphere(_bm, subdivisions=2, radius=0.3); _me = D.meshes.new("SB4_spark"); _bm.to_mesh(_me); _bm.free()
_me.materials.append(mat("SB4_sparkmat", (0.7, 0.95, 1.0), 0.3, 9.0)); spark = D.objects.new("SB4_spark", _me); sc.collection.objects.link(spark)
fs0 = max(1, F0[26] - 2); fs1 = F0[28] - 2
hidden_keys(spark, fs0, fs1)
for ff in range(fs0, fs1 + 1, 2):
    th = theta_at(ff); a_ = math.radians(th - 72.0 * sprog(ff)); pz = 0.75 + 0.12 * math.sin(ff * 0.35)
    for j_, v_ in enumerate((LOOP_C.x + LOOP_R * math.cos(a_), LOOP_C.y + LOOP_R * math.sin(a_), pz)): key(spark, "location", ff, v_, index=j_, interp='LINEAR')
log("loop animated")
LINES_J = json.load(open(r"D:\\NotJustTej_Ep04_v2\\Audio\\vo_v4\\lines.json"))
def lipsync_all():
    kk = lipsync(ANCH, LINES_J, TL)
    for i_ in range(len(F0) - 1): kk["Tej"].setdefault(F0[i_], EMO.get(i_ + 1, (0, 1, None, 1))[3])      # silent Tej shows the beat's emotion mouth
    for who_, kv_ in kk.items(): write_keys(ANCH[who_], "viseme", kv_, FEND)
    face_control_keys(TEJ_FACE["Face_Control"], F0, FEND)
lipsync_all(); log("lip-sync + blinks + emotions keyed")
log("props keyed")

# ------------------------------------------------------------------ camera: one continuous take
AIM = D.objects.new("EP4_AnimAim", None); sc.collection.objects.link(AIM)
tc = CAM.constraints.new('TRACK_TO'); tc.target = AIM; tc.track_axis = 'TRACK_NEGATIVE_Z'; tc.up_axis = 'UP_Y'
def rot_about(p, c, deg):
    r_ = math.radians(deg); d = p - c; return Vector((c.x + d.x * math.cos(r_) - d.y * math.sin(r_), c.y + d.x * math.sin(r_) + d.y * math.cos(r_), p.z))
# ================================================================== CINEMATOGRAPHY
# longer lenses (camera pulled back to keep the framing), shallow depth of field, arcing parallax moves, handheld shake with impact punches,
# key + rim lights that follow the camera (mood per beat), motion blur (extra on whips), exposure flash on the BANG
import random
random.seed(7)
BOUNDS = (-15.0, 15.0, 1.0, 33.0, 0.5, 5.9)
_dg = bpy.context.evaluated_depsgraph_get()
def inside(p): return BOUNDS[0] <= p.x <= BOUNDS[1] and BOUNDS[2] <= p.y <= BOUNDS[3] and BOUNDS[4] <= p.z <= BOUNDS[5]
def safe_cam(c, a_, lens, lens0):
    """keep the camera in the room and its line of sight clear (walls, big props); shrink the lens with the distance so the framing holds"""
    d = c - a_; dist0 = d.length
    if dist0 < 0.3: return c, lens
    for _ in range(16):
        if inside(c): break
        c = a_ + (c - a_) * 0.88
    d = c - a_; dist = d.length; dn = d.normalized()
    org = a_ + dn * 0.9; left = max(0.1, dist - 0.9)
    for _try in range(8):                       # only REAL office obstacles count (walls, furniture), not props/characters/lights of the shots
        hit, loc_, nrm, idx_, ob_, mx = sc.ray_cast(_dg, org, dn, distance=left)
        if not hit: break
        nm = ob_.name
        if nm.startswith("OFF_") or (nm.startswith("EP4_") and not nm.startswith(("EP4_Anim", "EP4_Cine", "EP4_Shake"))):
            c = a_ + dn * max(1.6, (loc_ - a_).length - 0.5); dist = (c - a_).length; break
        step = (loc_ - org).length + 0.02; org = org + dn * step; left -= step
        if left <= 0.05: break
    return c, max(18.0, lens0 * dist / dist0) if lens is None else lens * dist / dist0
def fstop_for(lens): return 1.8 if lens >= 55 else 2.4 if lens >= 40 else 3.5 if lens >= 30 else 6.5
CAM.data.dof.use_dof = True; CAM.data.dof.focus_object = AIM
ENERGY = [10, 10, 4, 4, 8, 8, 7, 3, 3, 3, 9, 9, 4, 4, 4, 4, 8, 8, 7, 1, 1, 9, 8, 8, 5, 5, 9, 9, 10, 10]
def make_light(name, color, energy, size):
    ld = D.lights.new(name, 'AREA'); ld.energy = energy; ld.size = size; ld.color = color
    o = D.objects.new(name, ld); sc.collection.objects.link(o)
    tc_ = o.constraints.new('TRACK_TO'); tc_.target = AIM; tc_.track_axis = 'TRACK_NEGATIVE_Z'; tc_.up_axis = 'UP_Y'; return o
HEAD = D.objects.new("EP4_CineHead", D.lights.new("EP4_CineHead", 'AREA')); sc.collection.objects.link(HEAD)
HEAD.data.energy = 420; HEAD.data.size = 2.2; HEAD.data.color = (1.0, 0.95, 0.88); HEAD.parent = CAM; HEAD.location = (0.0, 0.25, 0.15)      # points along the camera's -Z
KEY = make_light("EP4_CineKey", (1.0, 0.84, 0.66), 600, 3.0); RIM = make_light("EP4_CineRim", (0.62, 0.78, 1.0), 900, 2.5)
def put_lights(f, c, a_, i_):
    d = Vector((a_.x - c.x, a_.y - c.y, 0.0))
    if d.length < 1e-4: d = Vector((0, 1, 0))
    d.normalize(); right = Vector((d.y, -d.x, 0.0))
    kp = c - right * 2.2 + Vector((0, 0, 1.8)); rp = a_ + d * 3.4 + right * 1.2 + Vector((0, 0, 2.4))
    for j in range(3):
        KEY.location[j] = kp[j]; KEY.keyframe_insert("location", index=j, frame=f); RIM.location[j] = rp[j]; RIM.keyframe_insert("location", index=j, frame=f)
def put(f, c, a_, lens):
    for j in range(3):
        CAM.location[j] = c[j]; CAM.keyframe_insert("location", index=j, frame=f); AIM.location[j] = a_[j]; AIM.keyframe_insert("location", index=j, frame=f)
    CAM.data.lens = lens; CAM.data.keyframe_insert("lens", frame=f)
    CAM.data.dof.aperture_fstop = fstop_for(lens); CAM.data.dof.keyframe_insert("aperture_fstop", frame=f)
exp_keys = []; WHIPS = []; light_keys = []; prev_end = None; AMP = []; CAMDBG = []; DIST = []
for i, (c, a_, lens, ex) in enumerate(CAMKEYS):
    f_in = F0[i] + (1 if i == 0 else 3); f_out = F0[i + 1] - 6
    lens0 = lens
    if i != 0:                                                   # beat 1 keeps the owner-approved hook camera exactly
        _low = (a_.z - c.z) > 1.2                                   # looking UP at something high (glider, sign): keep the lens, no pull-back
        if a_.z >= 0.4: a_ = Vector((a_.x, a_.y, max(0.4, a_.z - min(0.9, 0.07 * (c - a_).length))))
        nl = lens if _low else min(75.0, max(28.0, lens * 1.45)); c2 = a_ + (c - a_) * (nl / lens); c, lens = safe_cam(c2, a_, nl, lens0 * 1.0)
    if i == 0: c_end = rot_about(c, Vector((0.0, 26.0, c.z)), 32); a_end = a_
    else:
        arc = 9.0 if i % 2 == 0 else -9.0; push = 0.24 if i == 28 else (0.08 if i % 2 == 0 else 0.05)
        c_end = rot_about(c, a_, arc); c_end = c_end + (a_ - c_end) * push; c_end, _l = safe_cam(c_end, a_, lens, lens); a_end = a_
    DIST.append(float((c - a_).length))
    put(f_in, c, a_, lens); put(f_out, c_end, a_end, lens * (1.0 if i else 0.95))
    CAMDBG.append((i + 1, f_in, f_out, [round(v, 1) for v in c], [round(v, 1) for v in c_end], [round(v, 1) for v in a_], round(lens, 1)))
    put_lights(f_in, c, a_, i); put_lights(f_out, c_end, a_end, i)
    exp_keys.append((max(1, F0[i] - 2), ex + (0.05 if i in (19, 20) else 0.22)))
    light_keys.append((max(1, F0[i] - 2), i))
    if prev_end is not None: WHIPS.append((F0[i] - 7, float((c - prev_end).length), i))
    prev_end = c_end
    AMP.append(0.05 if i in (3, 4, 5, 6, 11, 16, 17, 18) else (0.006 if i in (19, 20) else (0.012 if i in (0, 29) else 0.02)))
# light mood per beat (constant keys): warm + bright at peaks, dim + cool at the lowest point, orange at dusk
for f_, i_ in light_keys:
    e = ENERGY[i_]; dusk = i_ in (16, 17, 18); low = i_ in (19, 20)
    kc = (1.0, 0.55, 0.28) if dusk else ((0.72, 0.82, 1.0) if low else ((1.0, 0.86, 0.68) if e >= 8 else (0.95, 0.9, 0.85)))
    fd_ = max(0.10, min(1.0, (DIST[i_] / 9.0) ** 2))          # close-ups need far less light than wide shots (inverse-square)
    HEAD.data.energy = (200 if low else 380 + e * 22) * fd_; HEAD.data.keyframe_insert("energy", frame=f_)
    KEY.data.energy = (170 if low else 300 + e * 38) * max(0.2, fd_); KEY.data.color = kc; RIM.data.energy = 260 if low else 420 + e * 85
    for ld in (KEY.data, RIM.data):
        ld.keyframe_insert("energy", frame=f_); ld.keyframe_insert("color", frame=f_)
# impacts: exposure flash + camera punch
BANG_F = F0[11] - 2 + BANG_DELAY; FALL_F = F0[6] + 9; TAPE_F = FC; NEON_F = F0[29] - 2 + 6
exp_keys += [(BANG_F, CAMKEYS[11][3] + 1.8), (BANG_F + 2, CAMKEYS[11][3] + 0.22)]
IMPACTS = [(BANG_F, 0.38), (FALL_F, 0.30), (TAPE_F, 0.14), (1, 0.12), (F0[2] + ARR, 0.10), (F0[11] + ARR, 0.10)]
# handheld rig: camera and aim hang under shake empties with per-frame noise (calm on holds, livelier on action, a spike on impacts)
SH = D.objects.new("EP4_ShakeCam", None); sc.collection.objects.link(SH); SH2 = D.objects.new("EP4_ShakeAim", None); sc.collection.objects.link(SH2)
CAM.parent = SH; AIM.parent = SH2
PHs = [[random.uniform(0, TAU) for _ in range(3)] for __ in range(6)]
def nz(f, ax, k): return 0.55 * math.sin(f / 24.0 * TAU * 0.45 + PHs[k][0 + ax % 3]) + 0.3 * math.sin(f / 24.0 * TAU * 1.3 + PHs[k][(1 + ax) % 3]) + 0.15 * math.sin(f / 24.0 * TAU * 3.1 + PHs[k][(2 + ax) % 3])
def amp_at(f):
    pos = [(F0[i] + F0[i + 1]) / 2.0 for i in range(len(AMP))]
    if f <= pos[0]: return AMP[0]
    for i in range(len(pos) - 1):
        if pos[i] <= f <= pos[i + 1]: u = smooth((f - pos[i]) / (pos[i + 1] - pos[i])); return lerp(AMP[i], AMP[i + 1], u)
    return AMP[-1]
shx, shy, shz, sax, say, saz = [], [], [], [], [], []
for f in range(1, FEND + 1):
    A_ = amp_at(f); sp = 0.0
    for fe, mg in IMPACTS:
        if f >= fe: sp += mg * math.exp(-(f - fe) / 5.0) * math.sin(0.9 * (f - fe) + 1.3)
    shx.append(A_ * nz(f, 0, 0) + sp); shy.append(A_ * nz(f, 1, 1) + sp * 0.4); shz.append(A_ * 0.7 * nz(f, 2, 2) + sp * 0.6)
    sax.append(A_ * 0.8 * nz(f, 0, 3)); say.append(A_ * 0.8 * nz(f, 1, 4)); saz.append(A_ * 0.5 * nz(f, 2, 5))
for ob, arrs in ((SH, (shx, shy, shz)), (SH2, (sax, say, saz))):
    _, cbk = new_action_for(ob, "AN4_" + ob.name)
    for ii_, vals in enumerate(arrs): write_curve(cbk, "location", ii_, vals, "Object")
# motion blur: on everywhere (shutter 0.5; livelier on action), a long smear on the whips
sc.render.use_motion_blur = True
shut = [(1, 0.45)]
for i in range(len(CAMKEYS)):
    shut.append((max(1, F0[i] - 2), 0.5 if i in (3, 4, 5, 6, 16, 17, 18) else 0.4))
for fw, dist, i_ in WHIPS: shut += [(fw, min(0.75, 0.5 + dist * 0.03)), (F0[i_] + 3, 0.4)]
for f_, v_ in sorted(shut):
    sc.render.motion_blur_shutter = v_; sc.render.keyframe_insert("motion_blur_shutter", frame=f_)
if sc.animation_data and sc.animation_data.action:
    for fc in fcurves_of(sc.animation_data.action):
        if fc.data_path.endswith("motion_blur_shutter") or fc.data_path.endswith("energy") or fc.data_path.endswith("color"):
            for kp in fc.keyframe_points: kp.interpolation = 'CONSTANT'
for ld in (KEY.data, RIM.data):
    if ld.animation_data and ld.animation_data.action:
        for fc in fcurves_of(ld.animation_data.action):
            if fc.data_path in ("energy", "color"):
                for kp in fc.keyframe_points: kp.interpolation = 'CONSTANT'
json.dump(CAMDBG, open(r"D:/NotJustTej_Ep04_v2/Scripts/cam_debug.json", "w"))
json.dump({"strikes": STRIKES, "whips": [(f, d) for f, d, i in WHIPS if d > 4.0], "bang": BANG_F, "fall": FALL_F, "tape": TAPE_F, "neon": NEON_F,
           "tw": TW if "TW" in globals() else [], "beats": F0, "burst": [F0[2] + ARR, F0[11] + ARR], "lock": F0[29] - 2}, open(r"D:\NotJustTej_Ep04_v2\Scripts\sfx_events.json", "w"))
for f_, ex in exp_keys:
    sc.view_settings.exposure = ex; sc.view_settings.keyframe_insert("exposure", frame=f_)
if sc.animation_data and sc.animation_data.action:
    for fc in fcurves_of(sc.animation_data.action):
        if fc.data_path.endswith("exposure"):
            for kp in fc.keyframe_points: kp.interpolation = 'CONSTANT'
log("camera:", len(CAMKEYS) * 2, "waypoints, one take")
for ob in ARMS.values(): ob.hide_render = False
json.dump({"fps": FPS, "frames": FEND, "beats": F0, "chars": {w_: {"x": BAKED[w_][0], "y": BAKED[w_][1]} for w_ in BAKED}}, open(r"D:\NotJustTej_Ep04_v2\Scripts\ep04_v4_states.json", "w"))
sc.frame_set(1)
bpy.ops.wm.save_as_mainfile(filepath=OUT)
log("SAVED", OUT); print("DONE")
