"""Self-test of the /anime tools on a PLACEHOLDER character (not an AI sheet): prep -> trace -> rig -> time sheet (blink, talk, walk on twos) -> composite -> grain -> checks.
Run (plain Python, from anywhere):  python -I scripts/anime/test_anime.py [WORKDIR]      Blender path: env BLENDER (default D:/Programs/Blender/blender.exe)
Needs numpy and Pillow in the system Python. Renders 5 small frames only. Prints ANIME TEST PASSED or exits 1 with the reason."""
import os, sys, json, subprocess, shutil, glob
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import timesheet, model_check, anime_prep

W = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else os.path.join(HERE, "_test_work")
BL = os.environ.get("BLENDER", "D:/Programs/Blender/blender.exe")
shutil.rmtree(W, ignore_errors=True)
os.makedirs(W)


def run(cmd, env=None):
    r = subprocess.run(cmd, capture_output=True, text=True, env=dict(os.environ, **(env or {})))
    return r


def fail(msg):
    print("ANIME TEST FAILED:", msg)
    sys.exit(1)


r = run([sys.executable, "-I", os.path.join(HERE, "make_placeholder.py"), os.path.join(W, "char")])
spec_path = os.path.join(W, "char", "character_spec.json")
spec = json.load(open(spec_path))
spec["proportions"] = {"head_to_total": [0.15, 0.45]}
json.dump(spec, open(spec_path, "w"), indent=1)
style = {"shadow": {"light": [0.6, 0.8], "depth": 0.08, "min_frac": 0.15}}
prep = anime_prep.prep_spec(spec_path, os.path.join(W, "prep"), shadow=style["shadow"])
if not prep or any(v["speckle_px"] > 0.02 * max(1, v["fill_px"]) for v in prep.values()):
    fail("prep produced speckle on flat placeholder art")
n_shadow = sum(1 for v in prep.values() for g in v["regions"] if g.get("shadow"))
if n_shadow == 0:
    fail("no cel shadow masks were produced")
ts = timesheet.demo(3)
json.dump(ts, open(os.path.join(W, "timesheet.json"), "w"))
probs = timesheet.validate(ts, spec)
if probs:
    fail("demo time sheet invalid: " + str(probs))
ex = timesheet.expand(ts)
# on twos: pose values must be identical on frames 1 and 2, and change at least once later
if ex[1]["pose"] != ex[2]["pose"] or all(ex[f]["pose"] == ex[3]["pose"] for f in range(3, 70)):
    fail("on-twos holding or walk motion not working")
bad = timesheet.validate({"frames": 10, "on": 2, "mouth": [[1, "ooh"]]}, spec)
if not bad:
    fail("validate did not reject an unknown mouth drawing")
frames_dir = os.path.join(W, "frames")
r = run([BL, "-b", "--factory-startup", "--python", os.path.join(HERE, "anime_scene.py")],
        {"SPEC": spec_path, "PREP": os.path.join(W, "prep"), "TIMESHEET": os.path.join(W, "timesheet.json"), "OUT": frames_dir, "FRAMES": "1,10,24,40,64", "RES": "360", "BLOOM": "1"})
if "ANIME_SCENE_OK" not in r.stdout:
    fail("Blender scene failed:\n" + (r.stdout[-1500:] + r.stderr[-800:]))
info = json.loads(r.stdout.split("ANIME_SCENE_OK")[1].strip().splitlines()[0])
if len(glob.glob(os.path.join(frames_dir, "*.png"))) != 5:
    fail("expected 5 rendered frames")
if not any("glare" in a for a in info["composite"]):
    fail("compositor settings were not applied: " + str(info["composite"]))
cs_path = os.path.join(HERE, "..", "..", "templates", "anime", "colour_sets.json")
r2 = run([BL, "-b", "--factory-startup", "--python", os.path.join(HERE, "anime_scene.py")],
         {"SPEC": spec_path, "PREP": os.path.join(W, "prep"), "TIMESHEET": os.path.join(W, "timesheet.json"), "OUT": os.path.join(W, "frames_night"), "FRAMES": "10", "RES": "360",
          "BLOOM": "0", "COLOUR_SETS": cs_path, "COLOUR_SET": "night"})
if "ANIME_SCENE_OK" not in r2.stdout:
    fail("colour set scene failed: " + (r2.stdout[-1200:] + r2.stderr[-600:]))
dn = model_check.drift(os.path.join(frames_dir, "f0010.png"), os.path.join(W, "frames_night", "f0010.png"))
if dn["delta"] < 40:
    fail("night colour set did not change the look enough: " + str(dn))
pal = model_check.palette_check(os.path.join(frames_dir, "f0001.png"), spec, tol=60)
prp = model_check.proportions(spec, os.path.join(W, "prep"))
if prp["fails"]:
    fail("proportion check failed: " + str(prp))
import subprocess as sp
g = run([sys.executable, "-I", os.path.join(HERE, "post_grain.py"), frames_dir, os.path.join(W, "frames_post")])
if "processed 5" not in g.stdout:
    fail("post_grain failed: " + g.stdout + g.stderr)
a = glob.glob(os.path.join(W, "frames", "f0010.png"))[0]
d = model_check.drift(os.path.join(frames_dir, "f0001.png"), a)
print("palette", pal)
print("proportions", prp["ratios"])
print("drift f1 vs f10", d)
print("night vs day mean delta", round(dn["delta"], 1))
print("scene", info)
print("ANIME TEST PASSED (placeholder art only; says nothing about AI-generated sheets)")
