"""v10: wave palm facing forward, smooth flip (no hold), physical NO fall, signboard behind the neon."""
import shutil
p = r"D:\new_2_video\Scripts\build_ep01.py"
shutil.copy(p, r"D:\new_2_video\Scripts\build_ep01_v9_backup.py")
s = open(p).read()
def R(a, b, n=1):
    global s
    assert s.count(a) == n, "MISSING/AMBIG(%d): %s" % (s.count(a), a[:110]); s = s.replace(a, b)

# ---------- 1. palm: hand points fingers up, twisted so the thumb faces the body centre (palm toward camera) ----------
R("""    for bname in ("mixamorig:RightArm", "mixamorig:RightForeArm", "mixamorig:LeftArm", "mixamorig:LeftForeArm",
                  "mixamorig:Neck", "mixamorig:Head"):""",
"""    for bname in ("mixamorig:RightArm", "mixamorig:RightForeArm", "mixamorig:RightHand", "mixamorig:LeftArm", "mixamorig:LeftForeArm",
                  "mixamorig:Neck", "mixamorig:Head"):""")
R("""        if kind[0] == "dir":
            c = kind[1]; d = (fwd * c[0] + right * c[1] + up * c[2]).normalized()
            q = rot.col[1].normalized().rotation_difference(d)
            new = q.to_matrix() @ rot""",
"""        if kind[0] in ("dir", "palm"):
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
                new = best[1]""")
R("""    "wave_a":     {R: ("dir", (0.25, 0.95, 0.0)), RF: ("dir", (0.3, 0.9, 0.45))},
    "wave_b":     {R: ("dir", (0.25, 0.95, 0.0)), RF: ("dir", (0.3, 0.95, -0.2))},""",
"""    "wave_a":     {R: ("dir", (0.25, 0.95, 0.0)), RF: ("dir", (0.3, 0.75, 0.6)), "mixamorig:RightHand": ("palm", (0.15, 0.35, 1.0))},
    "wave_b":     {R: ("dir", (0.25, 0.95, 0.0)), RF: ("dir", (0.3, 0.95, 0.05)), "mixamorig:RightHand": ("palm", (0.15, 0.7, 0.75))},""")

# ---------- 2. flip: one smooth jump - crouch, take off, rotate, land (no mid-air hold) ----------
a = s[s.index("        if 280 < f <= 286:"):s.index("        elif f > 316:")]
R(a, """        if 280 < f <= 316:
            u = seg(f, 280, 316)                                   # one continuous arc
            S.update(pos=at(smooth(u)), lift=4.2 * 4 * u * (1 - u), flip=math.radians(360) * smooth(u))
            st = max(0.0, 1 - u / 0.2)                             # stretch on take-off, back to normal in the air
            S["scale"] = (lerp(1, 0.9, st), lerp(1, 0.9, st), lerp(1, 1.15, st)) if u < 0.2 else (1, 1, 1)
""")
R("""(296, (-17.8, -14.1, 2.4), 'LINEAR'), (304, (-14.5, -12.8, 3.0), 'BEZIER'), (316, (-15.9, -14.0, 1.8), 'BEZIER'),""",
  """(298, (-17.8, -14.2, 2.6), 'BEZIER'), (316, (-15.9, -14.0, 1.8), 'BEZIER'),""")

# ---------- 3. NO falls like a real object: tips slowly, accelerates, hits, small bounce, rests ----------
R("""for f, rx in ((1, 90), (330, 90), (345, 178)):
    NO.rotation_euler.x = math.radians(rx); NO.keyframe_insert("rotation_euler", index=0, frame=f)
hide_keys(NO, [(258, 350)])""",
"""NO.rotation_euler.x = math.radians(90); NO.keyframe_insert("rotation_euler", index=0, frame=1)
_fall = [(326 + i, 90 + 88 * (i / 14.0) ** 2) for i in range(15)] + [(341, 170), (343, 176), (345, 172), (347, 178)]
for f, rx in _fall:
    NO.rotation_euler.x = math.radians(rx); NO.keyframe_insert("rotation_euler", index=0, frame=f)
hide_keys(NO, [(258, 360)])""")

# ---------- 4. signboard: dark wooden board + neon-lit frame on two roof posts, behind the letters ----------
R("""for dy in (-3.2, 3.2):
    hide_keys(box("EP_SignPost", (0.12, 0.12, 5.6), SIGN_POS + Vector((-0.2, dy, -3.8)), post_mat), [(1249, F_END)])""",
"""bpy.context.view_layer.update()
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
    hide_keys(box("EP_SignPost", (0.18, 0.18, _ph), Vector((_bc.x, dy + _bc.y, _post_bottom + _ph / 2)), post_mat), [(1249, F_END)])""")
# the frame glows together with the letters
R("""for mat in (cyan, mag):
    sock = mat.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]""",
"""for mat in (cyan, mag, _frame_mat):
    sock = mat.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]""")
open(p, "w").write(s); print("patched OK")
