"""
Karaoke subtitles: one PNG per (sentence, highlighted word), transparent, full frame.
  python make_captions.py <width> <height>
- Sentence shown in the upper band (top of text ~13% of the height, below the Reels/Shorts UI strip).
- Current word in yellow, the rest white; thick dark outline for readability on any background.
- Word timing from Audio/vo/captions.json (clamped so a word never runs past its clip's speech).
Writes D:\\new_2_video\\Captions\\<w>x<h>\\cap_####.png and captions_schedule.json [{file, frame, end}]
"""
import json, os, sys
from PIL import Image, ImageDraw, ImageFont
W, H = int(sys.argv[1]), int(sys.argv[2])
VO = r"D:\new_2_video\Audio\vo"
OUT = os.path.join(r"D:\new_2_video\Captions", "%dx%d" % (W, H)); os.makedirs(OUT, exist_ok=True)
caps = json.load(open(os.path.join(VO, "captions.json")))
dur = json.load(open(os.path.join(VO, "durations.json")))
sched = json.load(open(os.path.join(VO, "vo_schedule.json")))
FONT = next(p for p in (r"C:\Windows\Fonts\ariblk.ttf", r"C:\Windows\Fonts\arialbd.ttf") if os.path.exists(p))
size = int(W * 0.062); font = ImageFont.truetype(FONT, size)
stroke = max(3, int(size * 0.12)); WHITE, YELLOW, OUTLINE = (255, 255, 255, 255), (255, 214, 10, 255), (15, 15, 20, 255)
MAXW = int(W * 0.84); TOP = int(H * 0.13); LINE_H = int(size * 1.25)
TOP_END = int(H * 0.36)   # ending: below the neon sign

def layout(words):
    sp = font.getlength(" "); lines, cur, curw = [], [], 0
    for i, w in enumerate(words):
        lw = font.getlength(w)
        if cur and curw + sp + lw > MAXW: lines.append(cur); cur, curw = [], 0
        cur.append(i); curw += (sp if len(cur) > 1 else 0) + lw
    if cur: lines.append(cur)
    return lines

entries, n = [], 0
for c in caps:
    words = [w["w"] for w in c["words"]]
    lid = c["id"]; speech_end = sched[lid]["frame"] + dur[lid]["speech_end"]
    times = [[w["f0"], min(w["f1"], speech_end + 1)] for w in c["words"]]
    for i in range(len(times) - 1): times[i][1] = max(times[i][0] + 1, min(times[i][1], times[i + 1][0]))
    lines = layout(words); sp = font.getlength(" ")
    # group very quick words with the next one so every highlight stays up >= 5 frames
    groups, i = [], 0
    while i < len(words):
        g = [i]
        while times[g[-1]][1] - times[g[0]][0] < 5 and g[-1] + 1 < len(words): g.append(g[-1] + 1)
        groups.append(g); i = g[-1] + 1
    for gi, grp in enumerate(groups):
        hi = grp
        img = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
        for li, idxs in enumerate(lines):
            lw = sum(font.getlength(words[i]) for i in idxs) + sp * (len(idxs) - 1)
            x = (W - lw) / 2; y = (TOP_END if c["words"][0]["f0"] >= 1249 else TOP) + li * LINE_H
            for i in idxs:
                d.text((x, y), words[i], font=font, fill=YELLOW if i in hi else WHITE, stroke_width=stroke, stroke_fill=OUTLINE)
                x += font.getlength(words[i]) + sp
        fn = "cap_%04d.png" % n; img.save(os.path.join(OUT, fn), optimize=True); n += 1
        start = times[grp[0]][0]
        end = times[groups[gi + 1][0]][0] - 1 if gi + 1 < len(groups) else speech_end + 8   # hold the last word briefly
        entries.append({"file": fn, "frame": start, "end": max(start, end), "line": lid})
# never let two captions overlap in time
entries.sort(key=lambda e: e["frame"])
for a, b in zip(entries, entries[1:]): a["end"] = min(a["end"], b["frame"] - 1)
json.dump(entries, open(os.path.join(OUT, "captions_schedule.json"), "w"), indent=0)
print("CAPTIONS", n, "images ->", OUT)
