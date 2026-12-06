"""
Digital screen glitch on rendered frames (RGB split, sliced bands, green/pink/yellow bars, scanlines, block noise).
  python glitch_post.py <frames_dir> <center_frame> [half_length=5]
Originals are copied to <frames_dir>\\_glitch_orig\\ first; re-running always starts from the clean originals.
"""
import os, sys, shutil, random
import numpy as np
from PIL import Image
FR, C = sys.argv[1], int(sys.argv[2]); HALF = int(sys.argv[3]) if len(sys.argv) > 3 else 5
BK = os.path.join(FR, "_glitch_orig"); os.makedirs(BK, exist_ok=True)
GREEN, PINK, YELLOW = np.array([0, 255, 140]), np.array([255, 40, 214]), np.array([255, 230, 0])
# intensity per frame offset: stutters on and off like a real glitch
CURVE = {-5: .25, -4: .5, -3: .2, -2: .8, -1: 1.0, 0: 1.0, 1: .7, 2: 1.0, 3: .45, 4: .6, 5: .2}
for off in range(-HALF, HALF + 1):
    f = C + off; name = "frame_%04d.png" % f; src = os.path.join(FR, name); orig = os.path.join(BK, name)
    if not os.path.exists(src): continue
    if not os.path.exists(orig): shutil.copy(src, orig)
    k = CURVE.get(off, 0.3); rnd = random.Random(f * 7919)
    img = np.asarray(Image.open(orig).convert("RGB")).astype(np.int16); H, W, _ = img.shape
    out = img.copy()
    # 1) RGB channel split
    dx = int(W * 0.03 * k) + 1
    out[:, :, 0] = np.roll(img[:, :, 0], dx, axis=1); out[:, :, 2] = np.roll(img[:, :, 2], -dx, axis=1)
    # 2) sliced horizontal bands shifted sideways
    for _ in range(int(4 + 10 * k)):
        y0 = rnd.randrange(0, H - 10); h = rnd.randrange(int(H * 0.008), int(H * 0.06))
        out[y0:y0 + h] = np.roll(out[y0:y0 + h], rnd.randrange(-int(W * 0.12 * k) - 1, int(W * 0.12 * k) + 2), axis=1)
    # 3) green / pink / yellow colour bars
    for _ in range(int(2 + 5 * k)):
        y0 = rnd.randrange(0, H - 6); h = rnd.randrange(int(H * 0.004), int(H * 0.03)); col = rnd.choice([GREEN, PINK, YELLOW])
        x0 = rnd.randrange(0, W // 2); x1 = rnd.randrange(W // 2, W); a = 0.35 + 0.4 * k
        out[y0:y0 + h, x0:x1] = (out[y0:y0 + h, x0:x1] * (1 - a) + col * a).astype(np.int16)
    # 4) blocky digital noise
    bs = max(8, W // 40)
    for _ in range(int(6 * k)):
        x0 = rnd.randrange(0, W - bs * 4); y0 = rnd.randrange(0, H - bs * 2)
        out[y0:y0 + bs * 2, x0:x0 + bs * 4] = rnd.choice([GREEN, PINK, YELLOW]) * rnd.uniform(0.4, 1.0)
    # 5) scanlines
    out[::3] = (out[::3] * (1 - 0.25 * k)).astype(np.int16)
    Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).save(src)
print("GLITCH applied to frames %d-%d in %s" % (C - HALF, C + HALF, FR))
