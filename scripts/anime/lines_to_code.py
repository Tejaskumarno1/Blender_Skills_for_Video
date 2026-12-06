"""Turn line art into editable code: every pen line becomes a list of points with a width; solid black areas become filled polygons.
(Blender's trace gives the OUTLINE of each black shape; this gives the CENTRE LINE, which is what can be moved and in-betweened.)
Usage: python -I lines_to_code.py IMAGE OUT_PREFIX x0,y0,x1,y1:name [more boxes...]     (numpy and Pillow only)
Writes OUT_PREFIX.json  {name: {size, strokes:[{pts:[[x,y]..], w}], fills:[[[x,y]..]]}} in 3x crop pixels, OUT_PREFIX_<name>.svg, and OUT_PREFIX_check.png
(top row: your drawing, middle: redrawn from the code only, bottom: each line in its own colour)."""
import sys, json
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

K = 3
N8 = [(-1, 0), (-1, 1), (0, 1), (1, 1), (1, 0), (1, -1), (0, -1), (-1, -1)]


def thin(b):
    """Zhang-Suen thinning, vectorised: shrink every black shape to a one-pixel centre line."""
    b = np.pad(b.astype(np.uint8), 1)
    while True:
        changed = False
        for step in (0, 1):
            P = [np.roll(b, (-dy, -dx), (0, 1)) for dy, dx in N8]          # p2..p9 clockwise from north
            n = sum(P)
            a = sum(((P[i] == 0) & (P[(i + 1) % 8] == 1)).astype(np.uint8) for i in range(8))
            p2, p4, p6, p8 = P[0], P[2], P[4], P[6]
            c = (p2 * p4 * p6 == 0) & (p4 * p6 * p8 == 0) if step == 0 else (p2 * p4 * p8 == 0) & (p2 * p6 * p8 == 0)
            kill = (b == 1) & (n >= 2) & (n <= 6) & (a == 1) & c
            if kill.any():
                b[kill] = 0
                changed = True
        if not changed:
            return b[1:-1, 1:-1].astype(bool)


def paths(sk):
    """Walk the centre-line pixels into polylines, continuing as straight as possible through crossings."""
    todo = set(zip(*map(lambda a: a.tolist(), np.nonzero(sk))))
    deg = lambda p: sum((p[0] + dy, p[1] + dx) in todo for dy, dx in N8)
    order = sorted(todo, key=lambda p: (deg(p) != 1, p))
    out = []
    for s in order:
        if s not in todo:
            continue
        todo.discard(s)
        line = [s]
        for end in (0, 1):
            while True:
                y, x = line[-1]
                nb = [(y + dy, x + dx) for dy, dx in N8 if (y + dy, x + dx) in todo]
                if not nb:
                    break
                if len(line) > 4:
                    vy, vx = y - line[-5][0], x - line[-5][1]
                    nxt = max(nb, key=lambda q: ((q[0] - y) * vy + (q[1] - x) * vx) / ((q[0] - y) ** 2 + (q[1] - x) ** 2) ** 0.5)
                else:
                    nxt = min(nb, key=lambda q: abs(q[0] - y) + abs(q[1] - x))
                todo.discard(nxt)
                line.append(nxt)
            line.reverse()
        out.append(line)
    return out


def simplify(pts, eps):
    if len(pts) < 3:
        return pts
    a, b = np.array(pts[0], float), np.array(pts[-1], float)
    P = np.array(pts, float)
    ab = b - a
    L = np.hypot(*ab)
    d = np.hypot(*(P - a).T) if L < 1e-6 else np.abs(ab[0] * (P[:, 1] - a[1]) - ab[1] * (P[:, 0] - a[0])) / L
    i = int(d.argmax())
    if d[i] <= eps:
        return [pts[0], pts[-1]]
    return simplify(pts[:i + 1], eps)[:-1] + simplify(pts[i:], eps)


def thickness(ink):
    """Per pixel: how many erosions it survives (half the local line width)."""
    cur = ink.copy(); t = np.zeros(ink.shape, np.int16)
    for _ in range(14):
        t += cur
        cur = cur & np.roll(cur, 1, 0) & np.roll(cur, -1, 0) & np.roll(cur, 1, 1) & np.roll(cur, -1, 1)
        if not cur.any():
            break
    return t


def boundary(mask):
    """Outline polygons of solid areas (Moore neighbour tracing)."""
    m = np.pad(mask, 1); seen = np.zeros(m.shape, bool); out = []
    ys, xs = np.nonzero(m & ~np.roll(m, 1, 1))
    for sy, sx in zip(ys.tolist(), xs.tolist()):
        if seen[sy, sx]:
            continue
        cur, back, poly = (sy, sx), 6, []
        for _ in range(20000):
            poly.append((cur[0] - 1, cur[1] - 1)); seen[cur] = True
            for i in range(1, 9):
                d = (back + i) % 8
                q = (cur[0] + N8[d][0], cur[1] + N8[d][1])
                if m[q]:
                    back = (d + 4) % 8; cur = q
                    break
            else:
                break
            if cur == (sy, sx):
                break
        if len(poly) > 20:
            out.append(poly)
    return out


def convert(crop):
    big = crop.resize((crop.width * K, crop.height * K), Image.LANCZOS)
    ink = np.array(big) < 150
    t = thickness(ink)
    solid_core = t >= 7                                                   # wider than about 13 px at 3x: a filled shape, not a pen line
    solid = np.array(Image.fromarray(solid_core.astype(np.uint8) * 255).filter(ImageFilter.MaxFilter(13))) > 0
    solid &= ink
    sk = thin(ink)
    strokes = []
    for line in paths(sk):
        inside = np.mean([solid[p] for p in line])
        if len(line) < 5 or inside > 0.8:
            continue
        w = float(np.median([t[p] for p in line])) * 2 - 0.5
        pts = simplify([(p[1], p[0]) for p in line], 1.1)
        strokes.append({"pts": [[int(x), int(y)] for x, y in pts], "w": round(min(max(w, 1.6), 9.0), 1)})
    fills = [[[int(x), int(y)] for x, y in simplify([(p[1], p[0]) for p in poly] , 1.0)] for poly in boundary(solid)]
    keep = []
    for f in fills:
        if len(f) <= 2:
            continue
        m = Image.new("1", big.size, 0)
        ImageDraw.Draw(m).polygon([tuple(p) for p in f], fill=1)
        m = np.array(m)
        if m.sum() < 600 or (m & ink).sum() >= 0.78 * m.sum():      # a big outline around white paper is a ring, not a solid
            keep.append(f)
    return {"size": [big.width, big.height], "strokes": strokes, "fills": keep}, big


def draw(d, colour_each=False):
    S = 2
    im = Image.new("RGB", (d["size"][0] * S, d["size"][1] * S), "white")
    g = ImageDraw.Draw(im)
    for f in d["fills"]:
        g.polygon([(x * S, y * S) for x, y in f], fill=(0, 0, 0) if not colour_each else (150, 150, 150))
    for i, s in enumerate(d["strokes"]):
        col = (0, 0, 0)
        if colour_each:
            col = tuple(int(c) for c in np.random.default_rng(i * 7 + 3).integers(20, 215, 3))
        P = [(x * S, y * S) for x, y in s["pts"]]
        w = max(1, int(round(s["w"] * S)))
        g.line(P, fill=col, width=w, joint="curve")
        for x, y in (P[0], P[-1]):
            g.ellipse((x - w / 2, y - w / 2, x + w / 2, y + w / 2), fill=col)
    return im.resize((d["size"][0], d["size"][1]), Image.LANCZOS)


def svg(d, path):
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{d["size"][0]}" height="{d["size"][1]}">']
    for f in d["fills"]:
        out.append('<polygon fill="#000" points="' + " ".join(f"{x},{y}" for x, y in f) + '"/>')
    for i, s in enumerate(d["strokes"]):
        out.append(f'<polyline id="line{i}" fill="none" stroke="#000" stroke-linecap="round" stroke-width="{s["w"]}" points="' + " ".join(f"{x},{y}" for x, y in s["pts"]) + '"/>')
    open(path, "w").write("\n".join(out) + "\n</svg>\n")


def main():
    img = Image.open(sys.argv[1]).convert("L")
    prefix = sys.argv[2]
    data, rows = {}, []
    for spec in sys.argv[3:]:
        box, name = spec.split(":")
        d, big = convert(img.crop(tuple(int(v) for v in box.split(","))))
        data[name] = d
        svg(d, f"{prefix}_{name}.svg")
        rows.append((big.convert("RGB"), draw(d), draw(d, True)))
        print(name, "lines", len(d["strokes"]), "points", sum(len(s["pts"]) for s in d["strokes"]), "filled shapes", len(d["fills"]))
    json.dump(data, open(prefix + ".json", "w"), separators=(",", ":"))
    cw, ch = max(r[0].width for r in rows), max(r[0].height for r in rows)
    sheet = Image.new("RGB", (cw * len(rows), ch * 3), "white")
    for i, r in enumerate(rows):
        for j in range(3):
            sheet.paste(r[j], (i * cw, j * ch))
    sheet.thumbnail((2400, 2400))
    sheet.save(prefix + "_check.png")


main()
