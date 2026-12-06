"""/anime Blender-side scene driver (also the template for a project): spec + prepared masks + time sheet -> animated cut-out character -> composited frames.
Run:  blender -b --factory-startup --python anime_scene.py        (settings come from environment variables so nothing is hard-coded)
  SPEC (character_spec.json), PREP (folder written by anime_prep.py), TIMESHEET (json), OUT (frames folder), FRAMES ("1,13,25" or "all"),
  RES (pixels of the short side, default 480), BG (hex background, default #f4f4f8), BLOOM (0 or 1), BLEND (optional: save the scene here), COLOUR_SETS (colour_sets.json) + COLOUR_SET (day|dusk|night|...)
Camera: orthographic, looking along +Y at the character, framed on the standing figure. One character here; a project script instantiates the rig again for more."""
import bpy, os, sys, json, math

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import gp_tools, timesheet, composite_anime


def env(k, d=None):
    return os.environ.get(k, d)


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    rig = gp_tools.build(env("SPEC"), env("PREP"))
    ts = json.load(open(env("TIMESHEET"), encoding="utf8"))
    probs = timesheet.validate(ts, rig["spec"])
    if probs:
        raise SystemExit("time sheet problems: " + "; ".join(probs))
    ex = timesheet.expand(ts)
    # start state: first drawing of each variant part visible, the others hidden
    first = ex[1]
    for k, objs in rig["objs"].items():
        if ":" in k:
            part, v = k.split(":")
            for o in objs:
                o.hide_render = o.hide_viewport = (first.get(part) != v)
    res = gp_tools.apply_timesheet(rig, ex)
    cs_name = env("COLOUR_SET")
    if cs_name:
        cs = json.load(open(env("COLOUR_SETS"), encoding="utf8"))["sets"][cs_name]
        res["colour_set"] = {cs_name: gp_tools.apply_colour_set(rig, cs)}
        os.environ["BG"] = cs.get("bg", env("BG", "#f4f4f8"))
    sc.frame_start, sc.frame_end = 1, ts["frames"]
    short = int(env("RES", "480"))
    sc.render.resolution_x, sc.render.resolution_y = int(short * 16 / 9), short
    sc.render.fps = ts.get("fps", 24)
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    sc.collection.objects.link(cam)
    sc.camera = cam
    cam.data.type = "ORTHO"
    bpy.context.view_layer.update()
    ppm = rig["spec"]["px_per_m"]
    zs = []
    for pn, j in rig["joints"].items():
        hh = rig["sizes"][pn][1] / ppm
        zs += [j.matrix_world.translation.z - hh, j.matrix_world.translation.z + hh]
    zmin, zmax = min(zs), max(zs)
    cam.data.ortho_scale = max(float(env("CAM_SCALE", "0")), (zmax - zmin) * 1.25)       # frame the whole standing figure (override with CAM_SCALE)
    cam.location = (rig["root"].location.x, -6.0, (zmin + zmax) / 2)
    cam.rotation_euler = (math.radians(90), 0, 0)
    w = bpy.data.worlds.new("anime_world")
    w.use_nodes = True
    bg = env("BG", "#f4f4f8").lstrip("#")
    w.node_tree.nodes["Background"].inputs[0].default_value = tuple((int(bg[i:i + 2], 16) / 255) ** 2.2 for i in (0, 2, 4)) + (1,)
    sc.world = w
    sc.render.engine = "BLENDER_EEVEE"
    applied = composite_anime.setup(sc, bloom=env("BLOOM", "1") == "1", bloom_strength=0.25, fringe=0.0)
    out = env("OUT")
    os.makedirs(out, exist_ok=True)
    fr = range(1, ts["frames"] + 1) if env("FRAMES", "all") == "all" else [int(x) for x in env("FRAMES").split(",")]
    for f in fr:
        sc.frame_set(f)
        sc.render.filepath = os.path.join(out, f"f{f:04d}.png")
        bpy.ops.render.render(write_still=True)
    if env("BLEND"):
        bpy.ops.wm.save_as_mainfile(filepath=env("BLEND"))
    print("ANIME_SCENE_OK", json.dumps({"frames_rendered": len(list(fr)), "composite": applied, "timesheet": res}))


main()
