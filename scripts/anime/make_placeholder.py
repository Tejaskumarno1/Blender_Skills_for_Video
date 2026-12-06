"""Draws a PLACEHOLDER character as separate part images (flat colours, black outlines, white background) for testing the pipeline plumbing.
It is NOT an AI-generated sheet and says nothing about how real generated art will trace. Usage: python -I make_placeholder.py OUTDIR"""
import sys, os, json
from PIL import Image, ImageDraw

OUT = sys.argv[1]
os.makedirs(OUT, exist_ok=True)
W = 5
SK, HR, SH, PN, EY = (255, 214, 178), (60, 40, 90), (70, 110, 200), (50, 60, 90), (255, 255, 255)


def canvas(w, h):
    im = Image.new("RGB", (w, h), "white")
    return im, ImageDraw.Draw(im)


def save(im, n):
    im.save(os.path.join(OUT, n + ".png"))


im, d = canvas(220, 260)
d.polygon([(110, 10), (200, 60), (205, 150), (150, 250), (70, 250), (15, 150), (20, 60)], fill=HR, outline="black", width=W)
d.ellipse((35, 50, 185, 235), fill=SK, outline="black", width=W)
d.polygon([(25, 90), (110, 25), (195, 90), (170, 85), (110, 60), (50, 85)], fill=HR, outline="black", width=W)
save(im, "head")
for nm, lid in (("eyes_open", False), ("eyes_closed", True)):
    im, d = canvas(140, 60)
    for cx in (35, 105):
        if lid:
            d.arc((cx - 22, 15, cx + 22, 45), 200, 340, fill="black", width=W)
        else:
            d.ellipse((cx - 18, 8, cx + 18, 52), fill=EY, outline="black", width=W)
            d.ellipse((cx - 8, 16, cx + 8, 44), fill=(60, 140, 90), outline="black", width=3)
    save(im, nm)
for nm, kind in (("mouth_closed", 0), ("mouth_half", 1), ("mouth_open", 2)):
    im, d = canvas(80, 50)
    if kind == 0:
        d.line((15, 25, 65, 25), fill="black", width=W)
    elif kind == 1:
        d.ellipse((22, 12, 58, 38), fill=(170, 60, 60), outline="black", width=W)
    else:
        d.ellipse((18, 6, 62, 46), fill=(170, 60, 60), outline="black", width=W)
    save(im, nm)
im, d = canvas(150, 250)
d.rounded_rectangle((15, 10, 135, 240), 30, fill=SH, outline="black", width=W)
save(im, "torso")
for nm in ("arm_u", "arm_l"):
    im, d = canvas(50, 130)
    d.rounded_rectangle((8, 5, 42, 125), 16, fill=(SH if nm == "arm_u" else SK), outline="black", width=W)
    save(im, nm)
for nm in ("leg_u", "leg_l"):
    im, d = canvas(60, 150)
    d.rounded_rectangle((8, 5, 52, 145), 18, fill=PN, outline="black", width=W)
    save(im, nm)
im, d = canvas(110, 50)
d.rounded_rectangle((8, 8, 102, 42), 14, fill=(120, 70, 40), outline="black", width=W)
save(im, "foot")


def part(file, pivot, parent, attach, z):
    return {"file": file, "pivot": pivot, "parent": parent, "attach": attach, "z": z}


spec = {"name": "placeholder", "note": "PLACEHOLDER drawn with PIL; not an AI sheet", "px_per_m": 500, "parts": {
    "torso": {"file": "torso.png", "pivot": [75, 125], "parent": None, "z": 0},
    "head": part("head.png", [110, 235], "torso", [75, 8], 2),
    "eyes": {"variants": {"open": "eyes_open.png", "closed": "eyes_closed.png"}, "pivot": [70, 30], "parent": "head", "attach": [110, 140], "z": 3},
    "mouth": {"variants": {"closed": "mouth_closed.png", "half": "mouth_half.png", "open": "mouth_open.png"}, "pivot": [40, 25], "parent": "head", "attach": [110, 195], "z": 3},
    "arm_u_L": part("arm_u.png", [25, 14], "torso", [20, 30], 1), "arm_l_L": part("arm_l.png", [25, 12], "arm_u_L", [25, 116], 1),
    "arm_u_R": part("arm_u.png", [25, 14], "torso", [130, 30], -1), "arm_l_R": part("arm_l.png", [25, 12], "arm_u_R", [25, 116], -1),
    "leg_u_L": part("leg_u.png", [30, 14], "torso", [50, 236], 0), "leg_l_L": part("leg_l.png", [30, 14], "leg_u_L", [30, 136], 0),
    "leg_u_R": part("leg_u.png", [30, 14], "torso", [100, 236], -1), "leg_l_R": part("leg_l.png", [30, 14], "leg_u_R", [30, 136], -1),
    "foot_L": part("foot.png", [30, 20], "leg_l_L", [30, 140], 0), "foot_R": part("foot.png", [30, 20], "leg_l_R", [30, 140], -1)},
    "palette": {"skin": "#ffd6b2", "hair": "#3c285a", "shirt": "#466ec8", "trousers": "#323c5a", "mouth": "#aa3c3c", "shoe": "#784628"}}
json.dump(spec, open(os.path.join(OUT, "character_spec.json"), "w"), indent=1)
print("placeholder written to", OUT)
