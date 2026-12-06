"""Self-test of collision.py. Run: "D:/Programs/Blender/blender.exe" -b --factory-startup --python scripts/qa/test_collision.py
Plants (1) two standing figures 0.2 m apart, (2) a foot 0.15 m under a ground plane. report() must catch both; solve() must clear both.
Prints COLLISION TEST PASSED or raises."""
import bpy, os, sys
from mathutils import Vector
HERE = os.path.dirname(os.path.abspath(__file__)); ns = {"bpy": bpy, "Vector": Vector, "__name__": "collision"}
exec(open(HERE + "/collision.py", encoding="utf8").read(), ns)
sc = bpy.context.scene; col = sc.collection
def empty(name, loc, scale):
    o = bpy.data.objects.new(name, None); col.objects.link(o); o.location = loc; o.scale = scale; return o
class Fig:
    def __init__(self, name, x, foot_z=0.0):
        self.name = name; self.root = empty(name + "_root", (0, 0, 0), (1, 1, 1)); self.o = {}; self.r = {}
        self.o["hips"] = empty(name + "_hips", (x, 0, 0.9), (0.1, 0.1, 0.1))
        self.o["torso"] = empty(name + "_torso", (x, 0, 1.2), (0.2, 0.2, 0.3)); self.r["torso"] = 0.2
        self.o["footL"] = empty(name + "_footL", (x, 0, foot_z + 0.015), (0.05, 0.11, 0.03))
        for o in self.o.values(): o.parent = self.root
        self.o["footL"].hide_render = False
ground = bpy.data.objects.new("G", bpy.data.meshes.new("G")); col.objects.link(ground)
bm_verts = [(-5, -5, 0), (5, -5, 0), (5, 5, 0), (-5, 5, 0)]; ground.data.from_pydata(bm_verts, [], [(0, 1, 2, 3)]); ground.data.update()
bpy.context.view_layer.update()
gm = ns["GroundMap"]([ground]); a, b, c = Fig("A", 0.0), Fig("B", 0.2), Fig("C", 3.0, foot_z=-0.15)
figs = [a, b, c]; frames = list(range(1, 11))
before = ns["report"](figs, frames, gm); print(ns["summarize"](before))
assert ("A", "B") in before["pairs"] and before["pairs"][("A", "B")]["max_pen"] > 0.15, "planted overlap not caught"
assert "C" in before["sink"] and before["sink"]["C"]["max_sink"] > 0.1, "planted sunken foot not caught"
ns["solve"](figs, frames, gm, step=1, smooth=1, push_static_pairs=True)
after = ns["report"](figs, frames, gm); print(ns["summarize"](after))
assert not after["pairs"] and not after["sink"], "solve left penetration"
print("COLLISION TEST PASSED")
