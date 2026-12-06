"""Find (1) sudden frame-to-frame jumps that are not planned cuts, (2) subtitle words shown too briefly or missing."""
import json, os
import numpy as np
from PIL import Image
FR = r"D:\new_2_video\Renders\ep01_preview_v10"
PLANNED = {97, 217, 361, 409, 457, 529, 601, 721, 861, 913, 991, 1105, 1249}
prev, diffs = None, {}
for f in range(1, 1441):
    p = os.path.join(FR, "frame_%04d.png" % f)
    a = np.asarray(Image.open(p).convert("L").resize((135, 240))).astype(np.float32)
    if prev is not None: diffs[f] = float(np.abs(a - prev).mean())
    prev = a
vals = np.array(list(diffs.values())); med = float(np.median(vals))
print("JUMP median frame-diff %.2f" % med)
for f, d in diffs.items():
    neigh = [diffs.get(f + k, med) for k in (-3, -2, 2, 3)]
    if d > 4 * max(np.median(neigh), 1.0) and d > 12 and f not in PLANNED:
        print("JUMP f%4d (%5.2fs) diff %.1f vs neighbours %.1f" % (f, (f - 1) / 24, d, np.median(neigh)))
sched = json.load(open(r"D:\new_2_video\Captions\540x960\captions_schedule.json"))
caps = json.load(open(r"D:\new_2_video\Audio\vo\captions.json"))
print()
for c in caps:
    for w in c["words"]:
        if w["f1"] - w["f0"] <= 2: print("WORD-SHORT %-5s %-12s f%d-%d" % (c["id"], w["w"], w["f0"], w["f1"]))
for e in sched:
    if e["end"] - e["frame"] < 3: print("CAPTION-SHORT %s %s shown %d frame(s) at f%d" % (e["line"], e["file"], e["end"] - e["frame"] + 1, e["frame"]))
for c in caps:
    if c["id"] in ("L03", "L23a", "L23b", "L22", "L24"):
        print("WORDS", c["id"], [(w["w"], w["f0"], w["f1"]) for w in c["words"]])
