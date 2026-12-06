"""Ep04 v4 POST: colour grade + bloom + vignette + film grain + the on-screen banners / step cards (the animation had none).
  python post_cine_ep04_v4.py            Renders\\preview_v4  ->  Renders\\preview_v4_cine   (same frame names)
Grade is per beat: peaks warmer + more saturated, low points cooler + muted, the LOWEST point desaturated and darker.
Banners and tip cards pop in (ease-out with a little overshoot) after the line starts and fade at the end of the beat;
they sit inside the Reels/Shorts safe area (top 14 %, bottom 20 % stay free)."""
import os, re, json, math, sys
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
R = r"D:\NotJustTej_Ep04_v2"; SRC = R + r"\Renders\preview_v4"; DST = R + r"\Renders\preview_v4_cine"; os.makedirs(DST, exist_ok=True)
TL = json.load(open(R + r"\Audio\vo_v4\timeline.json")); F0 = [t["frame"] for t in TL] + [TL[-1]["frame"] + TL[-1]["len"]]
txt = open(R + r"\Scripts\storyboard_sheets_ep04_v4.py", encoding="utf-8").read()
ns = {}; exec(txt[txt.index("S = ["):txt.index("COL = ")], ns); S = ns["S"]        # (time, section, kind, energy, line, banner, card)
N = len([f for f in os.listdir(SRC) if f.startswith("f") and f.endswith(".png")]); LEAD = 4
def beat_of(f):
    for i in range(len(TL)):
        if F0[i] <= f < F0[i + 1]: return i
    return len(TL) - 1
def font(sz, bold=True):
    for n in (("arialbd.ttf" if bold else "arial.ttf"), "segoeuib.ttf"):
        try: return ImageFont.truetype(n, sz)
        except Exception: pass
    return ImageFont.load_default()
def ease_out_back(u):
    u = max(0.0, min(1.0, u)); c1 = 1.70158; c3 = c1 + 1
    return 1 + c3 * (u - 1) ** 3 + c1 * (u - 1) ** 2
def mood(i):
    e = S[i][3]; kind = S[i][2]
    if kind == "LOWEST": return dict(sat=0.72, warm=-0.012, dark=0.90, bloom=0.25)
    if kind == "low": return dict(sat=0.95, warm=-0.004, dark=0.97, bloom=0.32)
    return dict(sat=1.08, warm=0.008, dark=1.0, bloom=0.5)
def grade(img, i, f):
    m = mood(i); x = img.astype(np.float32) / 255.0
    x = x * 0.93; sm = x * x * (3 - 2 * x); x = x + 0.38 * (sm - x)             # gentle S-curve contrast, a touch of exposure down
    lum = (0.2126 * x[..., 0] + 0.7152 * x[..., 1] + 0.0722 * x[..., 2])[..., None]
    x = x + (1 - lum) ** 2 * np.array([-0.012, 0.010, 0.022], np.float32)    # cool, teal-ish shadows
    x = x + lum ** 2 * np.array([0.022 + m["warm"], 0.008 + m["warm"] * 0.3, -0.016 - m["warm"]], np.float32)   # warm highlights
    g = x.mean(axis=2, keepdims=True); x = g + (x - g) * m["sat"]
    x = x * m["dark"]
    br = np.clip(lum - 0.86, 0, None) * 4.0                                  # bloom ONLY from true highlights (lamps, emissive props)
    b = cv2.GaussianBlur(x * br, (0, 0), 0.018 * x.shape[1]) * 0.7 + cv2.GaussianBlur(x * br, (0, 0), 0.05 * x.shape[1]) * 0.5
    x = x + m["bloom"] * 0.6 * b
    h, w = x.shape[:2]; yy, xx = np.mgrid[0:h, 0:w]; r2 = ((xx - w / 2) / (w / 2)) ** 2 * 0.8 + ((yy - h / 2) / (h / 2)) ** 2 * 0.8
    x = x * (1 - 0.26 * np.clip(r2, 0, 1.4))[..., None]                       # vignette
    rng = np.random.default_rng(f); x = x + rng.normal(0, 0.011, (h, w, 1)).astype(np.float32)   # fine luminance grain
    return np.clip(x * 255.0, 0, 255).astype(np.uint8)
def overlay(im, i, f):
    t, sec, kind, e, line, banner, card = S[i]
    s0 = F0[i] + LEAD; s1 = F0[i + 1] - 4
    if not (banner or card) or f < s0 or f > s1: return im
    W, H = im.size; k = W / 540.0
    pop = ease_out_back((f - s0) / 9.0); fade = min(1.0, max(0.0, (s1 - f) / 6.0)); a = int(255 * fade)
    lay = Image.new("RGBA", im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    if banner and pop >= 0.55:
        ft = font(int(38 * k)); w_ = d.textlength(banner, font=ft); bw, bh = w_ + 40 * k, 62 * k
        cx, cy = W / 2, 0.155 * H; sc_ = max(0.01, pop)
        x0, x1, y0, y1 = cx - bw * sc_ / 2, cx + bw * sc_ / 2, cy - bh * sc_ / 2, cy + bh * sc_ / 2
        d.rounded_rectangle((x0 + 3 * k, y0 + 5 * k, x1 + 3 * k, y1 + 5 * k), 14 * k, fill=(0, 0, 0, int(110 * fade)))
        d.rounded_rectangle((x0, y0, x1, y1), 14 * k, fill=(8, 8, 12, a), outline=(255, 210, 40, a), width=max(2, int(3 * k)))
        if sc_ > 0.5: d.text((cx, cy), banner, font=font(int(38 * k * sc_)), fill=(255, 210, 40, a), anchor="mm")
    if card and pop >= 0.55:
        parts = card.split(" = ") if " = " in card else [card]
        bw, bh = W - 70 * k, 150 * k; cx, cy = W / 2, 0.52 * H; sc_ = max(0.01, pop)
        x0, x1, y0, y1 = cx - bw * sc_ / 2, cx + bw * sc_ / 2, cy - bh * sc_ / 2, cy + bh * sc_ / 2
        d.rounded_rectangle((x0 + 4 * k, y0 + 7 * k, x1 + 4 * k, y1 + 7 * k), 22 * k, fill=(0, 0, 0, int(120 * fade)))
        d.rounded_rectangle((x0, y0, x1, y1), 22 * k, fill=(22, 22, 30, int(235 * fade)), outline=(255, 150, 20, a), width=max(2, int(5 * k)))
        if sc_ > 0.55:
            if len(parts) == 2:
                d.text((cx, cy - 26 * k * sc_), parts[0], font=font(int(50 * k * sc_)), fill=(255, 210, 40, a), anchor="mm")
                d.text((cx, cy + 34 * k * sc_), parts[1], font=font(int(27 * k * sc_), False), fill=(245, 245, 245, a), anchor="mm")
            else: d.text((cx, cy), card, font=font(int((30 if len(card) < 22 else 25) * k * sc_)), fill=(255, 255, 255, a), anchor="mm")
    return Image.alpha_composite(im.convert("RGBA"), lay).convert("RGB")
if __name__ == "__main__":
    lo = int(os.environ.get("POST_START", 1)); hi = int(os.environ.get("POST_END", N)); done = 0
    for f in range(lo, hi + 1):
        out = os.path.join(DST, "f%04d.png" % f)
        if os.path.exists(out) and not os.environ.get("POST_FORCE"): continue
        i = beat_of(f); img = np.asarray(Image.open(os.path.join(SRC, "f%04d.png" % f)).convert("RGB"))
        im = Image.fromarray(grade(img, i, f)); im = overlay(im, i, f); im.save(out); done += 1
    print("POST done", done, "frames ->", DST)
