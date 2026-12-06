"""/anime model-sheet (off-model) checks. Plain Python (numpy + Pillow). The anime 'animation director' step in code: does the character still look like the character?
  python -I model_check.py palette FRAME.png character_spec.json [--tol 38] [--colour-set day|dusk|night]  -> share of pixels that are on-palette
  python -I model_check.py proportions character_spec.json PREPDIR                                        -> part sizes in metres and ratios vs the spec ranges
  python -I model_check.py drift REF.png FRAME.png                                                        -> colour drift between two renders (same set, different shots)
Exit code 1 when a check fails. Limits: it compares colours and part boxes, not drawing quality, line gaps or expression; flat colours only (soft light
or compositing bloom shifts colours, so run palette checks on frames before the post pass, or widen --tol)."""
import sys, os, json, argparse
import numpy as np
from PIL import Image


def hexrgb(h):
    h = h.lstrip("#")
    return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], dtype=np.float32)


def palette_check(png, spec, tol=38.0, extra=("#101018", "#ffffff"), tint=None):
    base = [hexrgb(c) for c in list(spec.get("palette", {}).values()) + list(extra)]
    k = spec.get("shade", 0.72)
    pal = base + [np.array([p[0] * k * 0.95, p[1] * k * 0.97, min(255, p[2] * k * 1.05)]) for p in base]      # the cel shadow tones (gp_tools._shade)
    if tint is not None:
        pal = [np.clip(p * np.array(tint), 0, 255) for p in pal]
    a = np.asarray(Image.open(png).convert("RGB")).astype(np.float32)
    # background = the most common colour at the image border
    border = np.concatenate([a[0], a[-1], a[:, 0], a[:, -1]])
    bgc = np.median(border, axis=0)
    notbg = np.abs(a - bgc).sum(2) > 24
    px = a[notbg]
    if len(px) == 0:
        return {"checked": 0, "on_palette": 1.0, "off": []}
    d = np.stack([np.sqrt(((px - p) ** 2).sum(1)) for p in pal], 1)
    ok = d.min(1) <= tol
    off = px[~ok]
    top = []
    if len(off):
        q = (off // 24 * 24).astype(int)
        keys, cnt = np.unique(q, axis=0, return_counts=True)
        for i in np.argsort(-cnt)[:4]:
            top.append(("#%02x%02x%02x" % tuple(int(v) + 12 for v in keys[i]), round(float(cnt[i] / len(px)), 3)))
    return {"checked": int(len(px)), "on_palette": round(float(ok.mean()), 4), "off": top}


def proportions(spec, prep_dir):
    """Heights in metres from the prepared drawings (artwork bbox / px_per_m) and the ratios named in spec['proportions'] = {name: [min, max]}."""
    ppm = spec["px_per_m"]
    hts = {}
    for pn, p in spec["parts"].items():
        nm = f"{spec['name']}_{pn}" + ("_" + next(iter(p["variants"])) if "variants" in p else "")
        f = os.path.join(prep_dir, nm, f"{nm}_regions.json")
        if not os.path.exists(f):
            continue
        b = json.load(open(f))["bbox"]
        if b:
            hts[pn] = {"h": (b[3] - b[1]) / ppm, "w": (b[2] - b[0]) / ppm}
    head, torso = hts.get("head", {}).get("h"), hts.get("torso", {}).get("h")
    leg = sum(hts.get(k, {}).get("h", 0) for k in ("leg_u_L", "leg_l_L"))
    total = (head or 0) + (torso or 0) + leg
    ratios = {"head_to_total": (head / total) if head and total else None, "leg_to_total": (leg / total) if total else None,
              "arm_to_torso": (sum(hts.get(k, {}).get("h", 0) for k in ("arm_u_L", "arm_l_L")) / torso) if torso else None}
    fails = []
    for name, (lo, hi) in spec.get("proportions", {}).items():
        v = ratios.get(name)
        if v is None or not (lo <= v <= hi):
            fails.append((name, None if v is None else round(v, 3), [lo, hi]))
    return {"parts_m": {k: {a: round(b, 3) for a, b in v.items()} for k, v in hts.items()}, "ratios": {k: (round(v, 3) if v else v) for k, v in ratios.items()}, "fails": fails}


def drift(ref, frame):
    a = np.asarray(Image.open(ref).convert("RGB")).astype(np.float32)
    b = np.asarray(Image.open(frame).convert("RGB")).astype(np.float32)
    ma, mb = a.reshape(-1, 3).mean(0), b.reshape(-1, 3).mean(0)
    return {"mean_a": ma.round(1).tolist(), "mean_b": mb.round(1).tolist(), "delta": float(np.abs(ma - mb).max())}


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd"); ap.add_argument("a"); ap.add_argument("b", nargs="?"); ap.add_argument("--tol", type=float, default=38.0); ap.add_argument("--min", type=float, default=0.90)
    x = ap.parse_args()
    if x.cmd == "palette":
        r = palette_check(x.a, json.load(open(x.b, encoding="utf8")), x.tol)
        print(json.dumps(r))
        sys.exit(0 if r["on_palette"] >= x.min else 1)
    if x.cmd == "proportions":
        spec = json.load(open(x.a, encoding="utf8"))
        r = proportions(spec, x.b)
        print(json.dumps(r))
        sys.exit(1 if r["fails"] else 0)
    if x.cmd == "drift":
        r = drift(x.a, x.b)
        print(json.dumps(r))
        sys.exit(1 if r["delta"] > 12 else 0)
