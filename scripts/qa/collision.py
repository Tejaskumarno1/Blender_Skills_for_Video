"""Collision and ground contact for keyframed puppets (video-blender skill). Runs INSIDE Blender (bpy), headless or through the MCP.

WHY: keyed figures have no physics. In the Ninth Cup test, figures stood inside each other (eight regulars at a 2.2 m counter, walkers crossing seated
people) and feet went below the ground (walk cycles keyed at a flat z while the ground was a slope; legs asked to reach farther than their length).
Three tools, all position-only (no simulation):

  GroundMap(objs)                      BVH of the ground meshes; .z(x, y) = height of the top surface (None if nothing there)
  report(puppets, frames, ground, statics)   per-frame check: character vs character capsule penetration, character vs static boxes, foot below ground.
                                       Returns a dict you can print; nothing is changed.
  solve(puppets, frames, ground, statics, props)   correction layer: per-frame root offsets (push apart, lift out of the ground, out of static boxes)
                                       smoothed over time and keyed on each puppet's root empty (puppet.root); carried props follow.

A puppet is any object with: .root (empty that all its parts are parented to, at identity), .o (dict name -> part object), .r (dict limb name -> radius),
.name (string). The parts are cylinders (depth 2, radius 1, scaled: limbs) and blobs (spheres or boxes).
Limits: capsules approximate bodies; hats, tails, cloth and props are ignored; the correction moves whole bodies (feet may slide a little); a pair that is
static against a static (two seated people) is reported but not moved; the tolerances below are starting values, state them in the report."""
import bpy, math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import bmesh

class GroundMap:
    def __init__(self, objs, z_top=80.0):
        self.trees = []; self.z_top = z_top; dg = bpy.context.evaluated_depsgraph_get()
        for o in objs:
            if o.type != 'MESH': continue
            ev = o.evaluated_get(dg); bm = bmesh.new(); bm.from_mesh(ev.to_mesh()); bm.transform(o.matrix_world); bmesh.ops.triangulate(bm, faces=bm.faces)
            self.trees.append(BVHTree.FromBMesh(bm)); bm.free(); ev.to_mesh_clear()
    def z(self, x, y):
        best = None
        for t in self.trees:
            hit = t.ray_cast(Vector((x, y, self.z_top)), Vector((0, 0, -1)))
            if hit[0] is not None and (best is None or hit[0].z > best): best = hit[0].z
        return best

def _seg_seg(p1, q1, p2, q2):
    """Closest points of two segments (Ericson). Returns (distance, point on 1, point on 2)."""
    d1, d2, r = q1 - p1, q2 - p2, p1 - p2; a, e, f = d1.dot(d1), d2.dot(d2), d2.dot(r); eps = 1e-9
    if a <= eps and e <= eps: return r.length, p1, p2
    if a <= eps: s, t = 0.0, max(0.0, min(1.0, f / e))
    else:
        c = d1.dot(r)
        if e <= eps: t, s = 0.0, max(0.0, min(1.0, -c / a))
        else:
            b = d1.dot(d2); den = a * e - b * b
            s = max(0.0, min(1.0, (b * f - c * e) / den)) if den > eps else 0.0
            t = (b * s + f) / e
            if t < 0.0: t, s = 0.0, max(0.0, min(1.0, -c / a))
            elif t > 1.0: t, s = 1.0, max(0.0, min(1.0, (b - c) / a))
    c1, c2 = p1 + d1 * s, p2 + d2 * t
    return (c1 - c2).length, c1, c2

BODY = ("torso", "neck", "legL_u", "legR_u", "legL_l", "legR_l", "armL_u", "armR_u", "armL_l", "armR_l")

def capsules(p, names=BODY):
    """World-space capsules (p0, p1, radius, part) of a puppet at the current frame, from its evaluated part transforms."""
    out = []
    for n in names:
        o = p.o.get(n)
        if o is None or o.hide_render: continue
        mw = o.matrix_world; a, b = mw @ Vector((0, 0, -1)), mw @ Vector((0, 0, 1)); r = p.r[n]; ax = b - a
        if ax.length > 2 * r + 1e-6: u = ax.normalized() * r; a, b = a + u, b - u          # inset: the end caps stay inside the cylinder (a seated torso is flat on the hips)
        else: m = (a + b) / 2; a = b = m
        out.append((a, b, r, n))
    head = p.o.get("head")
    if head is not None and not head.hide_render:
        c = head.matrix_world.translation; out.append((c, c, 0.5 * max(head.dimensions), "head"))
    return out

SEATED_Z = 0.65          # hips below this height = seated
SEATED_ARM_ALLOW = 0.10  # metres: arm-to-arm / arm-to-torso contact allowed between two people sitting shoulder to shoulder (people on a bench do touch)

def allow(n0, n1, za, zb, seated_allow):
    """Allowed overlap for a part pair: only between two seated people and only when at least one part is an arm."""
    if za < SEATED_Z and zb < SEATED_Z and (n0.startswith("arm") or n1.startswith("arm")): return seated_allow
    return 0.0

def feet_points(p):
    out = []
    for n in ("footL", "footR"):
        o = p.o.get(n)
        if o is not None and not o.hide_render: out.append((o.matrix_world.translation.copy(), o.dimensions.z / 2, n))
    return out

def _box_pen(pt, r, bmin, bmax):
    c = Vector((max(bmin.x, min(pt.x, bmax.x)), max(bmin.y, min(pt.y, bmax.y)), max(bmin.z, min(pt.z, bmax.z))))
    d = pt - c
    if d.length > 1e-9: return r - d.length, d.normalized()
    # centre inside the box: push out along the shortest axis (horizontal only)
    opts = [(pt.x - bmin.x, Vector((-1, 0, 0))), (bmax.x - pt.x, Vector((1, 0, 0))), (pt.y - bmin.y, Vector((0, -1, 0))), (bmax.y - pt.y, Vector((0, 1, 0)))]
    m = min(opts, key=lambda t: t[0]); return r + m[0], m[1]

def static_boxes(objs):
    out = []
    for o in objs:
        pts = [o.matrix_world @ Vector(c) for c in o.bound_box]
        out.append((o.name, Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts))), Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))))
    return out

def report(puppets, frames, ground, statics=(), tol=0.02, sink_tol=0.01, near=1.6, sample_step=1, seated_allow=SEATED_ARM_ALLOW):
    """Check every `sample_step`-th frame. Returns {'pairs': {(a,b): {'frames': n, 'max_pen': m, 'first': f}}, 'statics': {...}, 'sink': {puppet: {'frames': n, 'max_sink': m, 'first': f}}}.
    tol: character-character and character-static penetration (metres) below which nothing is reported; sink_tol: foot below ground."""
    sc = bpy.context.scene; res = {"pairs": {}, "statics": {}, "sink": {}, "frames_checked": 0, "tolerances": {"pen": tol, "sink": sink_tol}}
    for f in frames[::sample_step]:
        sc.frame_set(f); res["frames_checked"] += 1
        caps = {p.name: capsules(p) for p in puppets}; hips = {p.name: p.o["hips"].matrix_world.translation for p in puppets if "hips" in p.o and not p.o["hips"].hide_render}
        names = [n for n in caps if n in hips]
        for i in range(len(names)):
            for j in range(i + 1, len(names)):
                a, b = names[i], names[j]
                if (hips[a].xy - hips[b].xy).length > near or abs(hips[a].z - hips[b].z) > 1.6: continue
                worst = 0.0; wp = None
                for (p0, q0, r0, n0) in caps[a]:
                    for (p1, q1, r1, n1) in caps[b]:
                        d, _, _ = _seg_seg(p0, q0, p1, q1); pen = r0 + r1 - d - allow(n0, n1, hips[a].z, hips[b].z, seated_allow)
                        if pen > worst: worst = pen; wp = n0 + "~" + n1
                if worst > tol:
                    e = res["pairs"].setdefault((a, b), {"frames": 0, "max_pen": 0.0, "first": f, "last": f, "parts": {}}); e["frames"] += 1; e["last"] = f; e["max_pen"] = max(e["max_pen"], worst)
                    e["parts"][wp] = e["parts"].get(wp, 0) + 1
        for name, bmin, bmax in statics:
            for pn in names:
                worst = 0.0
                for (p0, q0, r0, part) in caps[pn]:
                    for k in range(5):
                        pt = p0 + (q0 - p0) * (k / 4.0); pen, _ = _box_pen(pt, r0, bmin, bmax)
                        if pen > worst: worst = pen
                if worst > tol:
                    e = res["statics"].setdefault((pn, name), {"frames": 0, "max_pen": 0.0, "first": f}); e["frames"] += 1; e["max_pen"] = max(e["max_pen"], worst)
        for p in puppets:
            for pt, half, n in feet_points(p):
                g = ground.z(pt.x, pt.y) if ground else None
                if g is None: continue
                sink = g - (pt.z - half)
                if sink > sink_tol:
                    e = res["sink"].setdefault(p.name, {"frames": 0, "max_sink": 0.0, "first": f}); e["frames"] += 1; e["max_sink"] = max(e["max_sink"], sink)
    return res

def summarize(res, top=8):
    lines = [f"frames checked {res['frames_checked']}; tolerances {res['tolerances']}"]
    for key, label in (("pairs", "character/character"), ("statics", "character/static"), ("sink", "foot below ground")):
        d = res[key]; lines.append(f"{label}: {len(d)} {'pairs' if key != 'sink' else 'puppets'}, {sum(v['frames'] for v in d.values())} frame hits")
        for k, v in sorted(d.items(), key=lambda kv: -kv[1].get("max_pen", kv[1].get("max_sink", 0)))[:top]:
            extra = ""
            if v.get("parts"): extra = ", frames " + str(v["first"]) + "-" + str(v["last"]) + ", parts " + str(sorted(v["parts"].items(), key=lambda kv: -kv[1])[:2])
            lines.append(f"   {k}: frames {v['frames']}, worst {v.get('max_pen', v.get('max_sink')):.3f} m, first at {v['first']}{extra}")
    return "\n".join(lines)

def solve(puppets, frames, ground, statics=(), props=None, tol=0.0, step=2, max_off=0.35, smooth=9, passes=6, mobile_speed=0.004, static_weight=0.12, push_static_pairs=False, seated_allow=SEATED_ARM_ALLOW):
    """Compute per-frame root offsets that remove penetrations and lift feet out of the ground, smooth them, key them on puppet.root.
    props: list of (prop_object, puppet, f0, f1): the prop's keyed location gets the puppet's offset added between f0 and f1 (carried cups).
    Mobility: a puppet whose hips move more than `mobile_speed` m per frame moves freely; a static one only `static_weight` as much (so walkers yield to sitters).
    Returns a small dict of statistics. Call report() before and after."""
    sc = bpy.context.scene; offs = {p.name: {} for p in puppets}; prev = {}
    fr = [f for f in frames if f % step == 0 or f == frames[0]]
    for f in fr:
        sc.frame_set(f)
        hips = {p.name: p.o["hips"].matrix_world.translation.copy() for p in puppets}
        mob = {}
        for p in puppets:
            h = hips[p.name]; ph = prev.get(p.name, h); mob[p.name] = 1.0 if (h - ph).length / max(step, 1) > mobile_speed else static_weight
        prev = dict(hips)
        caps = {p.name: capsules(p) for p in puppets}; feet = {p.name: feet_points(p) for p in puppets}
        off = {p.name: Vector((0, 0, 0)) for p in puppets}
        for _ in range(passes):
            moved = False
            names = [p.name for p in puppets if not p.o["hips"].hide_render]
            for i in range(len(names)):
                for j in range(i + 1, len(names)):
                    a, b = names[i], names[j]
                    if (hips[a].xy + off[a].xy - hips[b].xy - off[b].xy).length > 1.6 or abs(hips[a].z - hips[b].z) > 1.6: continue
                    best = None
                    for (p0, q0, r0, n0) in caps[a]:
                        for (p1, q1, r1, n1) in caps[b]:
                            d, c0, c1 = _seg_seg(p0 + off[a], q0 + off[a], p1 + off[b], q1 + off[b]); pen = r0 + r1 - d - allow(n0, n1, hips[a].z, hips[b].z, seated_allow)
                            if pen > tol and (best is None or pen > best[0]):
                                v = Vector(((c0 - c1).x, (c0 - c1).y, 0));
                                best = (pen, v.normalized() if v.length > 1e-6 else Vector((1, 0, 0)))
                    if best is None: continue
                    wa, wb = mob[a], mob[b]
                    if wa == static_weight and wb == static_weight and not push_static_pairs: continue
                    s = wa + wb; off[a] += best[1] * best[0] * (wa / s); off[b] -= best[1] * best[0] * (wb / s); moved = True
            for name, bmin, bmax in statics:
                for pn in names:
                    for (p0, q0, r0, part) in caps[pn]:
                        for k in range(5):
                            pt = p0 + (q0 - p0) * (k / 4.0) + off[pn]; pen, n = _box_pen(pt, r0, bmin, bmax)
                            if pen > tol: off[pn] += Vector((n.x, n.y, 0)) * pen; moved = True
            for pn in names:
                for pt, half, nme in feet[pn]:
                    g = ground.z(pt.x + off[pn].x, pt.y + off[pn].y) if ground else None
                    if g is None: continue
                    sink = g - (pt.z + off[pn].z - half)
                    if sink > 0.0: off[pn].z += sink; moved = True
            for pn in off:
                if off[pn].length > max_off: off[pn] = off[pn].normalized() * max_off
            if not moved: break
        for pn, v in off.items(): offs[pn][f] = v
    # hold the strongest correction over a window (so a separation is not smoothed away), then smooth lightly and key
    stats = {"max_offset": {}, "frames_with_offset": {}}
    for p in puppets:
        d = offs[p.name]; ks = sorted(d); vals = [d[k] for k in ks]; n = len(ks)
        def hold(i, c):
            lo, hi = max(0, i - smooth // 2), min(n, i + smooth // 2 + 1)
            return max((vals[j][c] for j in range(lo, hi)), key=abs)
        held = [Vector((hold(i, 0), hold(i, 1), hold(i, 2))) for i in range(n)]
        fin = []
        for i in range(n):
            lo, hi = max(0, i - 2), min(n, i + 3); seg = held[lo:hi]; fin.append(sum(seg, Vector((0, 0, 0))) / len(seg))
        mx = max((v.length for v in fin), default=0.0); stats["max_offset"][p.name] = round(mx, 3); stats["frames_with_offset"][p.name] = sum(1 for v in fin if v.length > 0.005)
        if mx < 0.004: continue
        p.root.animation_data_clear() if p.root.animation_data else None
        for k, v in zip(ks, fin):
            p.root.location = v; p.root.keyframe_insert("location", frame=k)
        d_ = {k: v for k, v in zip(ks, fin)}
        for prop, pup, f0, f1 in (props or []):
            if pup is not p or not prop.animation_data: continue
            for fc in _fcurves(prop.animation_data.action):
                if "location" not in fc.data_path: continue
                for kp in fc.keyframe_points:
                    f = int(kp.co[0])
                    if f0 <= f <= f1:
                        near = min(ks, key=lambda q: abs(q - f)); kp.co[1] += d_[near][fc.array_index]; kp.handle_left[1] += d_[near][fc.array_index]; kp.handle_right[1] += d_[near][fc.array_index]
    return stats

def _fcurves(action):
    try: return list(action.fcurves)
    except Exception:
        out = []
        for layer in action.layers:
            for strip in layer.strips:
                for cb in strip.channelbags: out += list(cb.fcurves)
        return out
