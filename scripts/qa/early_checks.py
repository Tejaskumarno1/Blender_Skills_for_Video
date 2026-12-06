"""Early 3D checks for a grey-box or asset collection (video-blender skill). Runs INSIDE Blender (bpy), e.g. through the Blender MCP:
    exec(open(r"<skill>/scripts/qa/early_checks.py", encoding="utf8").read(), g)   # then call the functions from g
Usage snippet (the MCP namespace is not kept between calls, so import bpy yourself):
    import bpy; g = {"__name__": "early"}; exec(compile(open(PATH, encoding="utf8").read(), "early_checks.py", "exec"), g)
    result = g["floating_check"](bpy.data.collections["COL"], ground_names=("TERRAIN", "PATH", "PLATFORM"))
Conventions: `arm` = shoulder JOINT to FINGERTIP (state it in the report); a reach with margin under 0.02 m is MARGINAL, not a pass;
left/right: facing +Y, the right shoulder is at +X.
Each function returns a plain dict (the MCP wants `result = {...}`). They test POSITIONS, not animation, and every number depends on
the assumptions you pass in (arm length, spine length ...): state them in the report.

reach_3d(shoulder, target, arm)                -> real 3D reach (the plan-distance shortcut ignores height and is wrong)
lean_needed(hip, spine, shoulder_dx, target, arm) -> forward lean in degrees that makes the reach work (None if impossible)
floating_check(collection, support_z, hangers, tol) -> objects whose lowest point is not on a support (finds floats and sunk parts)
frame_check(camera, points, margin)            -> where named world points fall in a camera frame (0..1, negative = outside)
card_visibility(camera, plane_points, ignore_names) -> share of sample points on a card or prop a camera can actually see"""
import math
try:
    import bpy
    from mathutils import Vector
    from bpy_extras.object_utils import world_to_camera_view
except ImportError:      # allow import for the pure-python helpers outside Blender
    bpy = None

def reach_3d(shoulder, target, arm):
    d = math.dist(shoulder, target)
    m = arm - d
    return {"distance_3d": round(d, 3), "arm": arm, "reachable": d <= arm + 1e-3, "margin": round(m, 3), "verdict": "FAIL" if m < -1e-3 else ("MARGINAL" if m < 0.02 else "PASS")}

def lean_needed(hip, spine, shoulder_dx, target, arm, max_deg=85.0):
    def sh(deg):
        t = math.radians(deg); return (hip[0] + shoulder_dx, hip[1] + spine*math.sin(t), hip[2] + spine*math.cos(t))
    if math.dist(sh(0), target) <= arm: return {"lean_deg": 0.0}
    if math.dist(sh(max_deg), target) > arm: return {"lean_deg": None, "note": "unreachable by lean alone; needs a lower hip or a closer mark"}
    lo, hi = 0.0, max_deg
    for _ in range(40):
        mid = (lo + hi) / 2
        lo, hi = (lo, mid) if math.dist(sh(mid), target) <= arm else (mid, hi)
    return {"lean_deg": round(hi, 1)}

def floating_check(collection, support_z=0.0, hangers=(), tol=0.005, ground_names=()):
    """Vertical support test on world-space bounding boxes (fast, good for blocky or low-poly assets).
    An object is SUPPORTED if another object's top (bbox max z) lies within +-tol of its bottom and covers the centre of its footprint,
    or its bottom is within +-tol of support_z. Anything else with its bottom above its nearest support is reported as floating.
    Parts that are fixed sideways (boards on a face, shelves on a wall, hanging lamps, roofs) are not vertical-support parts:
    list their name fragments in `hangers`. Limits: boxes only (a bbox top is not the true surface), no rotation awareness,
    it cannot see sideways penetration. Pass ground_names (name prefixes of terrain, platform, path) for sloped sites. Hidden-in-viewport objects are still tested if not hidden for render; frame_check ignores occlusion."""
    dg = bpy.context.evaluated_depsgraph_get(); boxes = []
    for o in collection.objects:
        if o.type != 'MESH' or o.hide_render: continue
        pts = [o.matrix_world @ Vector(c) for c in o.bound_box]
        boxes.append((o, min(p.x for p in pts), max(p.x for p in pts), min(p.y for p in pts), max(p.y for p in pts), min(p.z for p in pts), max(p.z for p in pts)))
    out = []
    for o, x0, x1, y0, y1, z0, z1 in boxes:
        if any(h in o.name for h in hangers): continue
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        if o.name.startswith(tuple(ground_names)) if ground_names else False: continue      # ground objects are the supports, not tested
        if ground_names:      # sloped terrain: cast a ray down from the footprint centre and use the first ground surface as the support
            ok, loc, _, _, hit, _ = bpy.context.scene.ray_cast(dg, Vector((cx, cy, z1 + 0.5)), Vector((0, 0, -1)), distance=50.0)
            ground_z = loc.z if (ok and hit.name.startswith(tuple(ground_names))) else support_z
        else:
            ground_z = support_z
        if abs(z0 - ground_z) <= tol: continue
        tops = [bz1 for (b, bx0, bx1, by0, by1, bz0, bz1) in boxes if b is not o and bx0 <= cx <= bx1 and by0 <= cy <= by1 and bz1 <= z0 + tol]
        support = max(tops) if tops else ground_z
        gap = z0 - support
        if gap > tol: out.append({"object": o.name, "bottom_z": round(z0, 4), "nearest_support_z": round(support, 4), "gap_m": round(gap, 4)})
    return {"checked": len(boxes), "floating": out}

def frame_check(camera, points, margin=0.0):
    sc = bpy.context.scene; bpy.context.view_layer.update(); res = {}
    for name, p in points.items():
        v = world_to_camera_view(sc, camera, Vector(p)); edges = [e for e, bad in (("left", v.x < margin), ("right", v.x > 1-margin), ("bottom", v.y < margin), ("top", v.y > 1-margin), ("behind camera", v.z <= 0)) if bad]
        res[name] = {"x": round(v.x, 3), "y": round(v.y, 3), "in_frame": not edges, "crossed": edges}
    return res

def card_visibility(camera, plane_points, ignore_names=()):
    dg = bpy.context.evaluated_depsgraph_get(); sc = bpy.context.scene; seen = 0; cl = camera.matrix_world.translation
    for p in plane_points:
        d = Vector(p) - cl; ok, loc, nor, idx, obj, _ = sc.ray_cast(dg, cl, d.normalized(), distance=d.length + 5)
        seen += 1 if (ok and (obj.name in ignore_names)) else 0
    return {"visible_percent": round(100.0 * seen / max(1, len(plane_points)), 1), "samples": len(plane_points)}


def cameras_from_json(path, collection_name="CAMERAS", skip_room=True, update_existing=False):
    """Create (or update) one Blender camera per shot from cameras.json (film/PROTOCOL.md section 20): name = shot ID, start block only.
    Returns created names, skipped room shots and existing objects left untouched (pass update_existing=True to move them). Room shots (room=true) are skipped because their numbers are room-local. Run inside Blender."""
    import json
    data = json.load(open(path, encoding="utf8"))
    col = bpy.data.collections.get(collection_name) or bpy.data.collections.new(collection_name)
    if col.name not in [c.name for c in bpy.context.scene.collection.children]: bpy.context.scene.collection.children.link(col)
    made, skipped, existing = [], [], []
    for sid, e in data.items():
        b = e.get("start")
        if not b or (skip_room and e.get("room")): skipped.append(sid); continue
        o = bpy.data.objects.get(sid)
        if o is not None and not update_existing: existing.append(sid); continue      # never move an existing camera unless asked
        if o is None:
            cd = bpy.data.cameras.new(sid); o = bpy.data.objects.new(sid, cd); col.objects.link(o)
        o.data.lens = b["mm"]; o.data.sensor_width = 36; o.location = Vector(b["cam"])
        o.rotation_euler = (Vector(b["aim"]) - o.location).to_track_quat('-Z', 'Y').to_euler(); made.append(sid)
    return {"cameras": made, "skipped": skipped, "existing_not_touched": existing}


def camera_obstruction(cameras, near=0.5, fill=2.0, ignore=("TERRAIN", "VALLEY")):
    """For each camera object: cast rays through the frame centre and four points near the edges (at 80 percent of half-frame) and report
    the first hit. Flags: 'touching' = a ray hits something within `near` metres (camera inside or against geometry); 'close_centre_hit' = the
    centre ray hits a non-ignored object closer than `fill` metres (a near object fills the middle of the frame; may be intended, e.g. a counter).
    Positions only; it cannot know the subject. Hits on objects whose name starts with an `ignore` prefix are still reported but not flagged
    as blocked (terrain is often legitimately in front of far shots). Run inside Blender; returns a dict per camera."""
    dg = bpy.context.evaluated_depsgraph_get(); sc = bpy.context.scene; out = {}
    for cam in cameras:
        mw = cam.matrix_world; origin = mw.translation
        fwd = -(mw.to_3x3() @ Vector((0, 0, 1))).normalized()
        right = (mw.to_3x3() @ Vector((1, 0, 0))).normalized(); up = (mw.to_3x3() @ Vector((0, 1, 0))).normalized()
        sw = cam.data.sensor_width; lens = cam.data.lens; hx = 0.8 * (sw / 2) / lens; hy = hx * 540 / 960
        rays = {"centre": fwd, "left": (fwd - right * hx).normalized(), "right": (fwd + right * hx).normalized(),
                "top": (fwd + up * hy).normalized(), "bottom": (fwd - up * hy).normalized()}
        res = {}
        for k, d in rays.items():
            ok, loc, nor, idx, obj, _ = sc.ray_cast(dg, origin, d, distance=500.0)
            res[k] = {"hit": obj.name if ok else None, "dist": round((loc - origin).length, 2) if ok else None}
        flags = []
        if any(v["dist"] is not None and v["dist"] < near for v in res.values()): flags.append("touching")
        c = res["centre"]
        if c["hit"] and c["dist"] is not None and not c["hit"].startswith(tuple(ignore)) and c["dist"] < fill: flags.append("close_centre_hit")
        out[cam.name] = {"rays": res, "flags": flags}
    return out
