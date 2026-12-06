"""/anime Blender side: character_spec.json + prepared masks -> a cut-out Grease Pencil puppet (joints are empties, parts are Grease Pencil objects).
Run inside Blender (blender -b --python your_script.py, where your script does: import sys; sys.path.insert(0, "<skill>/scripts/anime"); import gp_tools).
Uses only Blender's built-in trace operator (bpy.ops.grease_pencil.trace_image, tested in Blender 5.3 headless). Nothing is installed.
Geometry facts measured in Blender 5.3: the trace puts strokes in the XY plane with 1.0 = image height; x=(px-w/2)/h, y=(py_from_bottom-h/2)/h.
The puppet stands in the character's local XY plane; the root empty is rotated 90 degrees about X so that local y becomes world up and a higher
part 'z' is nearer a camera on the -Y side. Each drawing = a group empty holding one object per flat colour (<name>_cN) and the ink object (<name>_line) on top.
Limits: the ink and fills are shapes traced from the mask (holes in rings work, tested); the built-in trace is coarse, so modifiers smooth it (sharp hair tips soften slightly);
hidden overlaps (what is under an arm) must be drawn in the parts, nothing here invents them."""
import bpy, os, json, math
import numpy as np
from mathutils import Vector

PREP = None   # set by build(): the anime_prep module


def _gp_material(name, rgba, fill, stroke):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    if not m.is_grease_pencil:
        bpy.data.materials.create_gpencil_data(m)
    g = m.grease_pencil
    g.show_fill, g.show_stroke = fill, stroke
    g.fill_color = rgba
    g.color = rgba
    return m


def trace_png(path):
    """Trace one black-on-white mask into a new Grease Pencil object (tests: threshold 0.5, single frame). Returns the object."""
    img = bpy.data.images.load(path)
    bpy.ops.object.empty_add(type="IMAGE")
    e = bpy.context.object
    e.data = img
    before = set(bpy.data.objects.keys())
    bpy.context.view_layer.objects.active = e
    e.select_set(True)
    bpy.ops.grease_pencil.trace_image()
    new = [o for o in bpy.data.objects if o.name not in before and o.type == "GREASEPENCIL"][0]
    bpy.data.objects.remove(e)
    w, h = img.size[0], img.size[1]
    bpy.data.images.remove(img)       # free it at once: dozens of 3x masks (about 14 megapixels each) left loaded cost gigabytes and tripped the resource guard
    return new, w, h


def _shade(h, k):
    """Darker, slightly cooler version of a hex colour: the cel shadow tone."""
    h = h.lstrip("#")
    r, g_, b = (int(h[i:i + 2], 16) for i in (0, 2, 4))
    return "#%02x%02x%02x" % (int(r * k * 0.95), int(g_ * k * 0.97), min(255, int(b * k * 1.05)))


def _hex(h, a=1.0):
    h = h.lstrip("#")
    return tuple((int(h[i:i + 2], 16) / 255.0) ** 2.2 for i in (0, 2, 4)) + (a,)


def build_part(name, pivot, ppm, scratch, regions_cache, ink="#101018", shade=0.72):
    """One prepared drawing -> a group empty with one Grease Pencil object per colour region plus the ink object on top.
    Each trace object keeps its native fill (holes are handled by the trace); the material colour is set per region.
    Smooth + Subdivide modifiers round the coarse trace polygons (the built-in trace returns few points). Returns (group_empty, [objects], size)."""
    info = json.load(open(os.path.join(scratch, f"{name}_regions.json")))      # written by anime_prep.prep_spec (system Python: Blender has no Pillow)
    regions_cache[name] = info
    w, h = info["size"]
    grp = bpy.data.objects.new(name, None)
    grp.empty_display_size = 0.01
    bpy.context.scene.collection.objects.link(grp)
    sc = h / ppm                       # trace units (1 = image height) -> metres
    grp.scale = (sc, sc, sc)
    grp.location = (-(pivot[0] - w / 2) / ppm, (pivot[1] - h / 2) / ppm, 0)       # the pivot pixel sits on the joint
    jobs = [(f"{name}_c{r['index']}.png", f"c{r['index']}", r["hex"], 0.0) for r in info["regions"]] + [(f"{name}_s{r['index']}.png", f"s{r['index']}", _shade(r["hex"], shade), 0.01) for r in info["regions"] if r.get("shadow")] + [(f"{name}_line.png", "line", ink, 0.02)]
    objs = []
    for fn, lname, hexv, dz in jobs:
        t, tw, th = trace_png(os.path.join(scratch, fn))
        if len(t.data.layers) == 0 or not any(len(f.drawing.strokes) for l in t.data.layers for f in l.frames):
            bpy.data.objects.remove(t)
            continue
        t.name = f"{name}_{lname}"
        m = t.data.materials[0].copy() if len(t.data.materials) else bpy.data.materials.new("m")
        if not m.is_grease_pencil:
            bpy.data.materials.create_gpencil_data(m)
        m.name = f"mat_{name}_{lname}"
        m.grease_pencil.fill_color = _hex(hexv)
        m.grease_pencil.color = _hex(hexv)
        t.data.materials.clear()
        t.data.materials.append(m)
        for l in t.data.layers:
            l.use_lights = False
        sd = t.modifiers.new("sd", "GREASE_PENCIL_SUBDIV")
        sd.level = 3
        sm = t.modifiers.new("sm", "GREASE_PENCIL_SMOOTH")
        sm.factor = 0.6
        sm.step = 3
        t.parent = grp
        t.location = (0, 0, dz)
        objs.append(t)
    return grp, objs, (w, h)


def build(spec_path, outdir, scene_scale=1.0):
    """Builds the whole puppet. Returns {'root': empty, 'joints': {part: empty}, 'groups': {part or part:variant: empty}, 'objs': {part or part:variant: [objects]}, 'spec': spec, 'info': {...}}."""
    spec = json.load(open(spec_path, encoding="utf8"))
    base = os.path.dirname(spec_path)
    ppm = spec["px_per_m"]
    root = bpy.data.objects.new(spec["name"] + "_root", None)
    bpy.context.scene.collection.objects.link(root)
    root.rotation_euler = (math.radians(90), 0, 0)
    joints, objs, cache, sizes, groups = {}, {}, {}, {}, {}
    order = list(spec["parts"].keys())

    def make(pn):
        if pn in joints:
            return
        p = spec["parts"][pn]
        par = p.get("parent")
        if par:
            make(par)
        j = bpy.data.objects.new(f"{spec['name']}_{pn}_J", None)
        j.empty_display_size = 0.02
        bpy.context.scene.collection.objects.link(j)
        j.parent = joints[par] if par else root
        if par:
            pp = spec["parts"][par]["pivot"]
            a = p["attach"]
            j.location = ((a[0] - pp[0]) / ppm, -(a[1] - pp[1]) / ppm, 0)
        joints[pn] = j
        files = p["variants"] if "variants" in p else {"main": p["file"]}
        for vn, fn in files.items():
            nm = f"{spec['name']}_{pn}" + (f"_{vn}" if "variants" in p else "")
            grp, parts, size = build_part(nm, p["pivot"], ppm, os.path.join(outdir, nm), cache, ink=spec.get("ink", "#101018"), shade=spec.get("shade", 0.72))
            grp.parent = j
            grp.location.z += p.get("z", 0) * 0.002
            objs[pn + (":" + vn if "variants" in p else "")] = parts
            groups[pn + (":" + vn if "variants" in p else "")] = grp
            sizes[pn] = size

    for pn in order:
        make(pn)
    bpy.context.view_layer.update()
    return {"root": root, "joints": joints, "objs": objs, "groups": groups, "spec": spec, "info": cache, "sizes": sizes}


def _fcurves(idb):
    ad = idb.animation_data
    if not ad or not ad.action:
        return []
    a = ad.action
    try:
        return list(a.fcurves)
    except Exception:
        out = []
        for layer in a.layers:
            for strip in layer.strips:
                for cb in strip.channelbags:
                    out += list(cb.fcurves)
        return out


def apply_timesheet(rig, ex, on_only=True):
    """Key the expanded time sheet (timesheet.expand) onto the rig: joint rotations (z, degrees), root position (x, y -> world x, z), and the drawing
    swaps of the 'eyes' and 'mouth' parts (visibility of the variant groups). Only changes are keyed and every curve is CONSTANT, i.e. held:
    that is what 'on twos' means. Joints missing from the rig are skipped (reported in the return value)."""
    joints, root = rig["joints"], rig["root"]
    base = root.location.copy()
    prev_ang, prev_root, prev_vis, missing = {}, None, {}, set()
    vis_parts = {}
    for k in rig["objs"]:
        if ":" in k:
            vis_parts.setdefault(k.split(":")[0], []).append(k.split(":")[1])
    for f in sorted(ex):
        d = ex[f]
        for jn, ang in d["pose"].items():
            if jn not in joints:
                missing.add(jn)
        for jn, J in joints.items():
            a = round(d["pose"].get(jn, 0.0), 3)
            if prev_ang.get(jn) != a:
                J.rotation_euler = (0.0, 0.0, math.radians(a))
                J.keyframe_insert("rotation_euler", frame=f)
                prev_ang[jn] = a
        r = (round(d["root"][0], 4), round(d["root"][1], 4))
        if prev_root != r:
            root.location = (base.x + r[0], base.y, base.z + r[1])
            root.keyframe_insert("location", frame=f)
            prev_root = r
        for part, vs in vis_parts.items():
            want = d.get(part)
            if want is None or prev_vis.get(part) == want:
                continue
            for v in vs:
                for o in rig["objs"][f"{part}:{v}"]:
                    o.hide_render = (v != want)
                    o.hide_viewport = (v != want)
                    o.keyframe_insert("hide_render", frame=f)
                    o.keyframe_insert("hide_viewport", frame=f)
            prev_vis[part] = want
    idbs = list(joints.values()) + [root] + [o for lst in rig["objs"].values() for o in lst]
    for idb in idbs:
        for fc in _fcurves(idb):
            for kp in fc.keyframe_points:
                kp.interpolation = "CONSTANT"
    return {"missing_joints": sorted(missing), "frames": len(ex)}


def apply_colour_set(rig, cset):
    """Recolour every fill and shadow material of the rig for a time of day: new = old * mult * tint (per channel, in linear light), ink untouched.
    cset = {'mult': 0.55, 'tint': [0.6, 0.7, 1.0]} from templates/anime/colour_sets.json. Call once per scene state; keyframing a change over a shot is not done here."""
    mult, tint = cset.get("mult", 1.0), cset.get("tint", [1, 1, 1])
    n = 0
    for lst in rig["objs"].values():
        for o in lst:
            if o.name.endswith("_line"):
                continue
            for m in o.data.materials:
                c = list(m.grease_pencil.fill_color)
                new = tuple(min(1.0, c[i] * mult * tint[i]) for i in range(3)) + (c[3],)
                m.grease_pencil.fill_color = new
                m.grease_pencil.color = new
                n += 1
    return n
