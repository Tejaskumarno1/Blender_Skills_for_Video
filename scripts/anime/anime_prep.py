"""Step 1 of the /anime image pipeline (plain Python; needs numpy and Pillow only, no install).
Takes a part image (or a crop of a model sheet) and writes the masks that Blender's built-in Grease Pencil trace turns into strokes:
  <out>/<name>_line.png     black line art on white (dark pixels of the drawing)
  <out>/<name>_c<N>.png     one black-on-white mask per flat colour region (N = palette index)
  <out>/<name>_regions.json palette, bbox of the artwork in pixels, line coverage
Usage: python -I anime_prep.py IMAGE OUTDIR [--name part] [--box x0,y0,x1,y1] [--palette "#aabbcc,#..."] [--k 6] [--line 80]
Limits: expects flat colours on a near-white background and dark outlines (the master prompt asks for exactly that). Gradients, soft shadows,
anti-aliased halos and textured fills produce speckle: the report shows 'speckle_px' so a bad image is detected, not traced blindly."""
import sys, os, json, argparse
import numpy as np
from PIL import Image, ImageDraw


def hexrgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def _outer(near_white):
    """Pixels of near_white that are connected (4-neighbour) to the image border. Plain BFS (Pillow's floodfill did not fill in Pillow 13)."""
    from collections import deque
    h, w = near_white.shape
    out = np.zeros((h, w), dtype=bool)
    q = deque()
    for x in range(w):
        for y in (0, h - 1):
            if near_white[y, x] and not out[y, x]:
                out[y, x] = True; q.append((y, x))
    for y in range(h):
        for x in (0, w - 1):
            if near_white[y, x] and not out[y, x]:
                out[y, x] = True; q.append((y, x))
    while q:
        y, x = q.popleft()
        for ny, nx in ((y + 1, x), (y - 1, x), (y, x + 1), (y, x - 1)):
            if 0 <= ny < h and 0 <= nx < w and near_white[ny, nx] and not out[ny, nx]:
                out[ny, nx] = True; q.append((ny, nx))
    return out


def prep(path, outdir, name="part", box=None, palette=None, k=6, line=80, bg=235, min_px=12, shadow=None):
    os.makedirs(outdir, exist_ok=True)
    im = Image.open(path).convert("RGB")
    if box:
        im = im.crop(tuple(box))
    a = np.asarray(im).astype(np.int32)
    h, w, _ = a.shape
    luma = (a * np.array([0.299, 0.587, 0.114])).sum(2)
    near_white = (a.min(2) >= bg)
    is_bg = _outer(near_white)        # only white connected to the border is background; white inside an outline (eye whites) is a fill
    is_line = (luma < line) & ((a.max(2) - a.min(2)) < 28)      # near-neutral dark = ink; a dark but coloured fill (navy hair) stays a fill
    fill = ~is_bg & ~is_line
    if palette:
        pal = np.array([hexrgb(c) for c in palette])
    else:
        px = a[fill].astype(np.uint8)
        if len(px) == 0:
            pal = np.zeros((0, 3), dtype=int)
        else:
            q = Image.fromarray(px.reshape(1, -1, 3)).quantize(colors=k, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
            used = sorted(set(np.asarray(q).ravel().tolist()))
            pal = np.array(q.getpalette()[:3 * k]).reshape(-1, 3)[used]
    if len(pal) == 0 or not fill.any():          # line-only drawing (closed eyes, a mouth line)
        pal = np.zeros((0, 3), dtype=int)
        idx = np.zeros((h, w), dtype=int)
        err = np.zeros((h, w))
    else:
        d = ((a[:, :, None, :] - pal[None, None, :, :]) ** 2).sum(3)
        idx = d.argmin(2)
        err = np.sqrt(d.min(2))

    def save(mask, fn):
        Image.fromarray(np.where(mask, 0, 255).astype(np.uint8)).save(os.path.join(outdir, fn))

    save(is_line, f"{name}_line.png")
    regions = []
    for i, c in enumerate(pal):
        m = fill & (idx == i)
        if m.sum() < min_px:
            continue
        grown = m.copy()      # grow under the lines so no white gap shows between fill and outline
        for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            grown |= np.roll(m, (dy, dx), (0, 1)) & is_line
        save(grown, f"{name}_c{i}.png")
        reg = {"index": i, "hex": "#%02x%02x%02x" % tuple(int(x) for x in c), "pixels": int(m.sum()), "shadow": False}
        if shadow and m.sum() >= shadow.get("min_frac", 0.12) * max(1, fill.sum()):
            # cel shadow, the same direction on every part: the region minus a copy of itself moved toward the light leaves a crescent on the far side
            lx, ly = shadow.get("light", (0.6, 0.8))
            dpx = max(2, int(shadow.get("depth", 0.07) * max(w, h)))
            moved = np.roll(m, (-int(round(ly * dpx)), int(round(lx * dpx))), (0, 1))      # image y points down, light y points up
            sh = m & ~moved
            if sh.sum() >= min_px:
                save(sh, f"{name}_s{i}.png")
                reg["shadow"] = True
        regions.append(reg)
    ys, xs = np.where(~is_bg)
    if len(xs) == 0:
        xs = ys = np.array([0])
    info = {"name": name, "size": [w, h], "bbox": [int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())] if len(xs) else None,
            "regions": regions, "line_px": int(is_line.sum()), "speckle_px": int(((err > 60) & fill).sum()), "fill_px": int(fill.sum())}
    json.dump(info, open(os.path.join(outdir, f"{name}_regions.json"), "w"), indent=1)
    return info


def prep_spec(spec_path, outdir, k=6, shadow=None):
    """Prepare every part drawing named in a character_spec.json. Writes <outdir>/<char>_<part>[_<variant>]/ and returns the names."""
    spec = json.load(open(spec_path, encoding="utf8")); base = os.path.dirname(os.path.abspath(spec_path)); done = {}
    for pn, p in spec["parts"].items():
        files = p["variants"] if "variants" in p else {"main": p["file"]}
        for vn, fn in files.items():
            nm = f"{spec['name']}_{pn}" + (f"_{vn}" if "variants" in p else "")
            pal = [hexrgb(c) and c for c in spec.get("palette", {}).values()] if spec.get("use_spec_palette") else None
            done[nm] = prep(os.path.join(base, fn), os.path.join(outdir, nm), name=nm, box=p.get("box"), palette=pal, k=k, shadow=shadow if p.get("shadow", True) else None)
    return done


if __name__ == "__main__":
    if len(sys.argv) >= 3 and sys.argv[1].endswith(".json"):          # python -I anime_prep.py character_spec.json OUTDIR
        st = json.load(open(sys.argv[3], encoding="utf8")) if len(sys.argv) > 3 else {}      # optional style.json
        r = prep_spec(sys.argv[1], sys.argv[2], shadow=st.get("shadow"))
        for n, i in r.items():
            print(n, "regions", len(i["regions"]), "speckle", i["speckle_px"], "of", i["fill_px"])
        sys.exit(0)
    ap = argparse.ArgumentParser()
    ap.add_argument("image"); ap.add_argument("outdir"); ap.add_argument("--name", default="part"); ap.add_argument("--box")
    ap.add_argument("--palette"); ap.add_argument("--k", type=int, default=6); ap.add_argument("--line", type=int, default=80)
    a = ap.parse_args()
    r = prep(a.image, a.outdir, a.name, [int(x) for x in a.box.split(",")] if a.box else None, a.palette.split(",") if a.palette else None, a.k, a.line)
    print(json.dumps({k: v for k, v in r.items() if k != "regions"}), "regions:", [(g["hex"], g["pixels"]) for g in r["regions"]])
    if r["fill_px"] and r["speckle_px"] > 0.02 * r["fill_px"]:
        print("WARNING: more than 2 percent of fill pixels are far from the palette (gradients or shading?). Ask for flat colours.")
