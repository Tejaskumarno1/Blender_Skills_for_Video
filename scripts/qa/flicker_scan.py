"""Find SHIMMER / FLICKER in a PNG frame sequence (depth-fighting, noisy glass, popping plates).
Idea: a pixel that jumps up and back between three neighbouring frames, and is NOT explained by real motion, is flicker.
Only frames where the picture is nearly still (camera hold) are judged, so whips and walks do not count.
  python flicker_scan.py <frames_dir> <last_frame>     e.g.  python flicker_scan.py D:\\...\\Renders\\preview_v4 2033
Output: number of static frames with > 0.1 % flickering pixels, the worst frames with their time, and <frames_dir>\\_flick_heat.png
(white = where the flicker is; look at that region in the worst frames to find the object).
Measured on Ep04: board header plates z-fighting with the board face: 278 flickering static frames -> 17 after the fix."""
import sys, os, numpy as np
from PIL import Image
D = sys.argv[1]; N = int(sys.argv[2]); FPS = 24
def load(f): return np.asarray(Image.open(os.path.join(D, "f%04d.png" % f)).convert("L").resize((135, 240)), dtype=np.float32)
prev, cur = load(1), load(2); rows = []; heat = np.zeros((240, 135), np.float32)
for f in range(2, N):
    nxt = load(f + 1); mv = np.abs(nxt - prev)
    fl = np.clip(np.abs(cur - (prev + nxt) / 2) - mv * 0.7, 0, None) > 14
    if float(mv.mean()) < 1.2: rows.append((f, float(fl.mean()))); heat += fl
    prev, cur = cur, nxt
r = np.array(rows); print("static frames:", len(r), "| with >0.1%% flicker: %d" % int((r[:, 1] > 0.001).sum()))
for f, v in sorted(rows, key=lambda x: -x[1])[:10]: print("frame %d  %.2f%%  t=%.1fs" % (f, v * 100, (f - 1) / FPS))
Image.fromarray((heat / max(1.0, heat.max()) * 255).astype(np.uint8)).resize((270, 480)).save(os.path.join(D, "_flick_heat.png"))
