"""Face stickers for Ep04 (exec'd by build_ep04_v4.py after the storyboard code).
 * Tej: the original sticker system (mouth 0-19 visemes, eyes, brows, fx) is APPENDED from Ep05_TejSource.blend (same Hero rig/mesh) and
   re-parented to his head bone using the saved relative matrices (face_rel.json).
 * Meera / Arjun / Sana: the same mouth stickers are cloned onto their heads (placed by a ray cast to the face, sized by head width);
   closed mouth = viseme -1 (no sticker, the painted mouth shows).
 * lipsync(): loudness of every voice clip -> viseme per frame (closed / small / syllable cycle), held >= 2 frames.
 * Eyes: blinks every 2-4 s; per-beat emotion for Tej (brows, eyes, fx)."""
import json, math, random
SRC_TEJ = r"D:\NotJustTej_Ep05\Scenes\Ep05_TejSource.blend"
REL = json.load(open(r"D:\NotJustTej_Ep04_v2\Scripts\face_rel.json"))
TOP = ["A_BrowL", "A_BrowR", "A_CheekL", "A_CheekR", "A_EyeL", "A_EyeR", "A_Forehead", "A_Top", "Face_Control", "Mouth_Anchor"]
def _mat(rows): return Matrix([list(r) for r in rows])
def parent_to_head(obj, arm, world):
    """parent `obj` to the arm's head bone so that its world matrix == `world` (in the current pose)"""
    obj.parent = arm; obj.parent_type = 'BONE'; obj.parent_bone = "mixamorig:Head"; obj.matrix_parent_inverse = Matrix.Identity(4); obj.matrix_basis = Matrix.Identity(4)
    bpy.context.view_layer.update(); P = obj.matrix_world.copy(); obj.matrix_parent_inverse = P.inverted() @ world
def load_tej_stickers():
    arm = ARMS["Tej"]; setup_pose_rest(arm); bpy.context.view_layer.update()
    with bpy.data.libraries.load(SRC_TEJ, link=False) as (src, dst):
        dst.objects = [n for n in src.objects if n.startswith(("A_", "Brow_", "Eye_", "Mouth_", "FX_")) or n in ("Face_Control",)]
    new = [o for o in dst.objects if o is not None]
    for o in new: sc.collection.objects.link(o)
    byname = {o.name: o for o in new}
    P = arm.matrix_world @ arm.pose.bones["mixamorig:Head"].matrix
    for nm in TOP:
        if nm in byname and nm in REL: parent_to_head(byname[nm], arm, P @ _mat(REL[nm]))
    return byname
def head_geom(who):
    arm = ARMS[who]; setup_pose_rest(arm); bpy.context.view_layer.update()
    mesh = next(o for o in D.objects if o.parent == arm and o.type == 'MESH'); vg = mesh.vertex_groups.get("mixamorig:Head"); gi = vg.index
    M = arm.matrix_world.inverted() @ mesh.matrix_world; pts = []
    for v in mesh.data.vertices:
        for g in v.groups:
            if g.group == gi and g.weight > 0.5: pts.append(M @ v.co); break
    xs = [p.x for p in pts]; ys = [p.y for p in pts]; zs = [p.z for p in pts]
    return dict(mesh=mesh, arm=arm, minx=min(xs), maxx=max(xs), miny=min(ys), maxy=max(ys), minz=min(zs), maxz=max(zs), n=len(pts))
def add_teammate_mouths(tej_objs):
    gT = head_geom("Tej"); armT = ARMS["Tej"]
    P_T = armT.matrix_world @ armT.pose.bones["mixamorig:Head"].matrix
    mo_world = P_T @ _mat(REL["Mouth_Anchor"]); mo_local = armT.matrix_world.inverted() @ mo_world            # Tej's mouth centre in armature space
    fz = (mo_local.translation.z - gT["minz"]) / (gT["maxz"] - gT["minz"]); fx = (mo_local.translation.x - (gT["minx"] + gT["maxx"]) / 2) / (gT["maxx"] - gT["minx"])
    R_rel = _mat(REL["Mouth_Anchor"]).to_3x3(); wT = gT["maxx"] - gT["minx"]; mouths = [o for n, o in tej_objs.items() if n.startswith("Mouth_") and n != "Mouth_Anchor"]
    anchors = {"Tej": tej_objs["Mouth_Anchor"]}
    for who in ("Meera", "Arjun", "Sana"):
        g = head_geom(who); arm = g["arm"]; mesh = g["mesh"]
        x = (g["minx"] + g["maxx"]) / 2 + fx * (g["maxx"] - g["minx"]); z = g["minz"] + fz * (g["maxz"] - g["minz"])
        Mi = mesh.matrix_world.inverted() @ arm.matrix_world; org = Mi @ Vector((x, g["miny"] - 3.0, z)); dirv = (Mi.to_3x3() @ Vector((0, 1, 0))).normalized()
        hit, loc, nrm, idx = mesh.ray_cast(org, dirv)
        if not hit: log("WARNING: no face hit for", who); loc = Mi.inverted() @ Vector((x, g["miny"], z)) if False else mesh.matrix_world.inverted() @ arm.matrix_world @ Vector((x, g["miny"], z)); nrm = Vector((0, -1, 0))
        hit_w = mesh.matrix_world @ loc; nrm_w = (mesh.matrix_world.to_3x3() @ nrm).normalized()
        ratio = (g["maxx"] - g["minx"]) / wT; P = arm.matrix_world @ arm.pose.bones["mixamorig:Head"].matrix
        world = Matrix.Translation(hit_w + nrm_w * 0.006 * arm.scale[0]) @ (P.to_3x3() @ R_rel).to_4x4() @ Matrix.Diagonal((ratio, ratio, ratio, 1.0))
        anc = D.objects.new("MA_" + who, None); sc.collection.objects.link(anc); anc["viseme"] = -1; parent_to_head(anc, arm, world); anchors[who] = anc
        for m in mouths:
            c = m.copy(); sc.collection.objects.link(c); c.animation_data_clear(); c.name = "MO_%s_%s" % (who, m.name); c.parent = anc; c.matrix_parent_inverse = Matrix.Identity(4)
            c.location = m.location; c.rotation_euler = m.rotation_euler; c.scale = m.scale; idxn = int(m.name.split("_")[1])
            for prop in ("hide_render", "hide_viewport"):
                fcv = c.driver_add(prop); d = fcv.driver; d.type = 'SCRIPTED'; v = d.variables.new(); v.name = "v"; v.type = 'SINGLE_PROP'
                v.targets[0].id = anc; v.targets[0].data_path = '["viseme"]'; d.expression = "int(round(v))!=%d" % idxn
        log("mouth stickers for", who, "head w %.3f ratio %.2f hit %s" % (g["maxx"] - g["minx"], ratio, hit))
    return anchors
def voice_envelope(path):
    import aud, numpy as np
    snd = aud.Sound(path); a = snd.data(); rate = snd.specs[0]; mono = np.abs(a).mean(axis=1) if a.ndim > 1 else np.abs(a)
    win = rate / 24.0; n = int(len(mono) / win)
    e = np.array([mono[int(i * win):int((i + 1) * win)].mean() for i in range(n)]); p = np.percentile(e[e > e.max() * 0.05], 90) if (e > e.max() * 0.05).any() else 1.0
    return e / max(p, 1e-6)
CYCLE = [3, 4, 3, 5, 3, 2, 4]
def lipsync(anchors, lines, timeline, idle_tej=1):
    keys = {w: {} for w in anchors}
    for t in timeline:
        if not t["line"]: continue
        L = next(x for x in lines if x["id"] == t["line"]); who = L["speaker"]; env = voice_envelope(r"D:\NotJustTej_Ep04_v2\Audio\vo_v4\%s.mp3" % L["id"]); fv = t["voice_frame"]
        cur = None; hold = 0; syl = 0; prev_open = False
        for i, e in enumerate(env):
            f = fv + i
            if e < 0.12: v = 0 if who == "Tej" else -1; prev_open = False
            elif e < 0.35: v = 2; prev_open = True
            elif e > 1.05: v = 13 if False else 3; prev_open = True
            else:
                if not prev_open: syl += 1
                v = CYCLE[syl % len(CYCLE)]; prev_open = True
            if v != cur and hold >= 2 or cur is None: cur = v; hold = 0; keys[who][f] = v
            hold += 1
        keys[who][fv + len(env) + 1] = (idle_tej if who == "Tej" else -1)
    return keys
def write_keys(obj, prop, kv, last_frame):
    obj[prop] = kv[min(kv)] if kv else 0
    for f in sorted(kv): obj[prop] = kv[f]; obj.keyframe_insert('["%s"]' % prop, frame=f)
    if obj.animation_data and obj.animation_data.action:
        for fc in fcurves_of(obj.animation_data.action):
            if fc.data_path == '["%s"]' % prop:
                for kp in fc.keyframe_points: kp.interpolation = 'CONSTANT'
# per-beat emotion for Tej: (eye, brow, fx name or None, mouth when silent)
EMO = {1: (4, 2, None, 13), 2: (4, 2, None, 13), 3: (4, 2, "exclaim", 13), 4: (5, 4, None, 14), 5: (5, 4, None, 14), 6: (5, 4, "sweat", 14), 7: (4, 2, "exclaim", 13),
       8: (0, 1, None, 1), 9: (0, 1, None, 1), 10: (0, 1, None, 1), 11: (5, 4, None, 14), 12: (4, 2, "exclaim", 13), 13: (3, 3, "sweat", 8), 14: (0, 1, None, 1),
       15: (1, 2, None, 10), 16: (1, 2, None, 10), 17: (5, 4, None, 14), 18: (5, 4, None, 14), 19: (5, 4, "sweat", 14), 20: (3, 3, "sweat", 8), 21: (3, 3, None, 8),
       22: (10, 2, "sparkle", 12), 23: (1, 2, None, 10), 24: (1, 2, None, 10), 25: (1, 2, "note", 10), 26: (0, 1, None, 1), 27: (1, 2, "sparkle", 10),
       28: (1, 2, None, 10), 29: (0, 1, None, 1), 30: (1, 2, "sparkle", 10)}
def face_control_keys(fc, F0, FEND):
    props = ["eye_l", "eye_r", "brow_l", "brow_r", "fx_tears", "fx_blush", "fx_sweat", "fx_anger", "fx_exclaim", "fx_question", "fx_hearts", "fx_sparkle", "fx_zzz", "fx_note"]
    data = {p: {} for p in props}; rng = random.Random(3); blinks = []
    t = 40
    while t < FEND:
        blinks.append(t); t += int(rng.uniform(48, 96))
    for i in range(len(F0) - 1):
        b = i + 1; eye, brow, fx, _m = EMO.get(b, (0, 1, None, 1)); fa = F0[i]
        for p in props: data[p][fa] = 0
        data["eye_l"][fa] = data["eye_r"][fa] = eye; data["brow_l"][fa] = data["brow_r"][fa] = brow
        if fx: data["fx_" + fx][fa] = 1
    for fb in blinks:                                                  # 3-frame blink on the open-eye beats
        beat = max(i for i in range(len(F0) - 1) if F0[i] <= fb) + 1; eye = EMO.get(beat, (0, 1, None, 1))[0]
        if eye in (0, 1, 10): data["eye_l"][fb] = data["eye_r"][fb] = 2; data["eye_l"][fb + 3] = data["eye_r"][fb + 3] = eye
    for p in props:
        if data[p]: write_keys(fc, p, data[p], FEND)
