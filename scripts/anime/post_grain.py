"""/anime post pass on rendered PNG frames: film grain + vignette (numpy and Pillow only). Does not touch the originals: writes to OUTDIR.
Usage: python -I post_grain.py INDIR OUTDIR [--grain 0.025] [--vignette 0.18] [--seed 7]
Grain is re-seeded per frame, on twos (the same noise for two frames) so it does not look like video noise on top of hand-drawn holds."""
import sys, os, glob, argparse
import numpy as np
from PIL import Image


def process(src, dst, grain, vignette, seed):
    a = np.asarray(Image.open(src).convert("RGB")).astype(np.float32) / 255.0
    h, w, _ = a.shape
    rng = np.random.default_rng(seed)
    if grain:
        n = rng.normal(0.0, grain, (h, w, 1)).astype(np.float32)
        a = a + n
    if vignette:
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
        r = np.sqrt(((xx - w / 2) / (w / 2)) ** 2 + ((yy - h / 2) / (h / 2)) ** 2) / 1.4142
        a = a * (1.0 - vignette * np.clip(r, 0, 1) ** 2.2)[..., None]
    Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).save(dst)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("indir"); ap.add_argument("outdir"); ap.add_argument("--grain", type=float, default=0.025)
    ap.add_argument("--vignette", type=float, default=0.18); ap.add_argument("--seed", type=int, default=7); ap.add_argument("--on", type=int, default=2)
    a = ap.parse_args()
    os.makedirs(a.outdir, exist_ok=True)
    files = sorted(glob.glob(os.path.join(a.indir, "*.png")))
    for i, f in enumerate(files):
        process(f, os.path.join(a.outdir, os.path.basename(f)), a.grain, a.vignette, a.seed + i // a.on)
    print("processed", len(files), "frames ->", a.outdir)
