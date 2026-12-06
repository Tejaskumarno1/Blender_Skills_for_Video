"""Ep04 v4 storyboard pages (5 x 6 beats) + energy wave chart. python storyboard_sheets_ep04_v4.py"""
import json, os, time
from PIL import Image, ImageDraw, ImageFont
D = r"D:\NotJustTej_Ep04_v2\Renders\storyboard_v4"; proj = json.load(open(os.path.join(D, "sb_proj.json")))
def F(sz, b=True):
    for n in ("arialbd.ttf" if b else "arial.ttf", "segoeuib.ttf"):
        try: return ImageFont.truetype(n, sz)
        except: pass
    return ImageFont.load_default()
# (time, section, HIGH/low, energy, line, banner, card)
S = [
("0:00","H1 HOOK","HIGH",10,"Tej: Day four. Twelve tickets. Fourteen days.","",""),
("0:03","H1 HOOK","HIGH",10,"Tej: Three mistakes almost buried me.","3 MISTAKES",""),
("0:05","SETUP","low",4,"Meera: Twelve new tickets, Tej!","",""),
("0:07","SETUP","low",4,"Tej: I'll do them all. Right now!","",""),
("0:08","H2 MISTAKE 1","HIGH",8,"Tej: Mistake one. I sprinted.","MISTAKE 1",""),
("0:11","H2 MISTAKE 1","HIGH",8,"Tej: Faster. Faster. Nothing.","",""),
("0:13","H2 MISTAKE 1","HIGH",7,"Tej: A sprint isn't running forever.","",""),
("0:16","FIX 1","low",3,"Tej: It's a race with a finish line.","14 DAYS",""),
("0:19","FIX 1","low",3,"Tej: Like exam day. The date never moves.","",""),
("0:22","FIX 1","low",3,"Tej: Ours is fourteen days.","","SPRINT = a short race, fixed finish line"),
("0:24","H3 MISTAKE 2","HIGH",9,"Tej: Mistake two. I packed everything.","MISTAKE 2",""),
("0:27","H3 MISTAKE 2","HIGH",9,"Arjun: That's burnout.  (BANG!)","",""),
("0:31","FIX 2","low",4,"Tej: A bag has a size. So does a team.","",""),
("0:34","FIX 2","low",4,"Sana: Small, medium, big. Weigh first.","S · M · L",""),
("0:37","FIX 2","low",4,"Tej: Like packing for two weeks, not forever.","",""),
("0:39","FIX 2","low",4,"(no line)","","SPRINT PLANNING = pack only what fits"),
("0:40","H4 MISTAKE 3","HIGH",8,"Tej: Mistake three. Day fourteen. One ticket left.","MISTAKE 3",""),
("0:43","H4 MISTAKE 3","HIGH",8,"Tej: So I kept running.","",""),
("0:45","H4 MISTAKE 3","HIGH",7,"Tej: Past the line. Past midnight.","",""),
("0:47","LOWEST POINT","LOWEST",1,"Arjun: Day fourteen. We stop.","",""),
("0:50","LOWEST POINT","LOWEST",1,"Tej: But it's not done.","",""),
("0:52","H5 PAYOFF","HIGH",9,"Meera: Then it moves to the next sprint.","NEXT SPRINT",""),
("0:55","H5 PAYOFF","HIGH",8,"Tej: Done work? We show it. That's the demo.","DEMO",""),
("0:57","H5 PAYOFF","HIGH",8,"Tej: One thing better? That's the retro.","RETRO",""),
("0:59","STEAL THIS","low",5,"Tej: Steal this: a one-week mini-sprint.","STEAL THIS",""),
("1:02","STEAL THIS","low",5,"Tej: Pick a finish day. Pack only what fits. Show your work.","","1 FINISH DAY · 2 PACK · 3 SHOW"),
("1:05","H6 THE LOOP","HIGH",9,"Tej: Plan. Work. Show. Improve. Repeat.","THE SPRINT LOOP",""),
("1:08","H6 THE LOOP","HIGH",9,"All four wave.","",""),
("1:10","H6 TEASE","HIGH",10,"Tej: You know the loop. Now the secret numbers inside it. NEXT: WHY DO DEVS SAY '3 POINTS'?","NEXT: WHY '3 POINTS'?",""),
("1:12","H6 SEND-OFF","HIGH",10,"Tej: I'm learning in front of you. Follow NOT JUST TEJ!","",""),
]
COL = {"HIGH": (230, 60, 50), "low": (60, 110, 200), "LOWEST": (30, 30, 90)}
CW, CH = 540, 960; PW, PH = CW * 3 + 80, 1300
for pg in range(5):
    P = Image.new("RGB", (PW, PH * 2 // 1 // 1 if False else PH * 1), (18, 18, 24)); d = ImageDraw.Draw(P)
    P = Image.new("RGB", (PW, 2 * (CH // 1 + 330) + 120), (18, 18, 24)); d = ImageDraw.Draw(P)
    d.text((30, 25), "NOT JUST TEJ · Ep04 · Day Four — storyboard v4 · page %d/5" % (pg + 1), font=F(44), fill=(255, 255, 255))
    for k in range(6):
        i = pg * 6 + k; t, sec, kind, en, line, ban, card = S[i]
        x = 20 + (k % 3) * (CW + 20); y = 100 + (k // 3) * (CH + 340)
        im = Image.open(os.path.join(D, "sb_%02d.png" % (i + 1))).convert("RGB"); dd = ImageDraw.Draw(im)
        if ban: 
            w = dd.textlength(ban, font=F(38)); dd.rectangle((CW / 2 - w / 2 - 16, 24, CW / 2 + w / 2 + 16, 82), fill=(0, 0, 0)); dd.text((CW / 2 - w / 2, 30), ban, font=F(38), fill=(255, 210, 40))
        if card:
            dd.rounded_rectangle((30, CH / 2 - 70, CW - 30, CH / 2 + 70), 18, fill=(255, 255, 255), outline=(255, 120, 0), width=6)
            parts = card.split(" = ") if " = " in card else [card]
            if len(parts) == 2:
                dd.text((CW / 2, CH / 2 - 22), parts[0], font=F(44), fill=(20, 20, 20), anchor="mm"); dd.text((CW / 2, CH / 2 + 30), parts[1], font=F(26, False), fill=(60, 60, 60), anchor="mm")
            else: dd.text((CW / 2, CH / 2), card, font=F(30 if len(card) < 22 else 24), fill=(20, 20, 20), anchor="mm")
        for who, (u, v, z) in proj.get("%02d" % (i + 1), {}).items():
            dd.rounded_rectangle((u - 60, v - 36, u + 60, v - 4), 8, fill=(0, 0, 0)); dd.text((u, v - 20), who.upper(), font=F(22), fill=(255, 255, 255), anchor="mm")
        os.makedirs(os.path.join(D, 'over'), exist_ok=True)
        for _t in range(6):
            try: im.save(os.path.join(D, 'over', 'o_%02d.png' % (i + 1))); break  # OVERLAY frame for the animatic
            except OSError: time.sleep(3)
        P.paste(im, (x, y)); b = COL[kind]
        d.rectangle((x, y, x + CW, y + CH), outline=b, width=6)
        d.rounded_rectangle((x + 10, y + CH - 70, x + 330, y + CH - 10), 12, fill=b); d.text((x + 24, y + CH - 62), "%s  %s %d/10" % (kind, "▲" if kind == "HIGH" else "▼", en), font=F(32), fill=(255, 255, 255))
        d.text((x, y + CH + 12), "%d · %s · %s" % (i + 1, t, sec), font=F(34), fill=b if kind != "LOWEST" else (150, 150, 255))
        words = line.split(); ln = ""; yy = y + CH + 60
        for w in words:
            if d.textlength(ln + w, font=F(30, False)) > CW: d.text((x, yy), ln, font=F(30, False), fill=(235, 235, 235)); yy += 38; ln = ""
            ln += w + " "
        d.text((x, yy), ln, font=F(30, False), fill=(235, 235, 235))
    for _t in range(6):
        try: P.save(os.path.join(D, "Ep04_v4_page%d.png" % (pg + 1))); break
        except OSError: time.sleep(3)
# wave chart
W, H = 2400, 900; C = Image.new("RGB", (W, H), (18, 18, 24)); d = ImageDraw.Draw(C)
d.text((40, 20), "Ep04 energy wave — hook (peak) / low points", font=F(48), fill=(255, 255, 255))
def sec(t): m, s = t.split(":"); return int(m) * 60 + int(s)
X = lambda t: 100 + sec(t) / 74 * (W - 200); Y = lambda e: H - 120 - e / 10 * (H - 300)
pts = [(X(r[0]), Y(r[3])) for r in S]; d.line(pts, fill=(255, 210, 40), width=6)
for r, p in zip(S, pts): d.ellipse((p[0] - 9, p[1] - 9, p[0] + 9, p[1] + 9), fill=COL[r[2]])
for t, lab, e in (("0:00", "H1", 10), ("0:08", "H2", 8), ("0:24", "H3", 9), ("0:40", "H4", 8), ("0:52", "H5", 9), ("1:05", "H6", 9), ("0:47", "LOWEST", 1)):
    d.text((X(t), Y(e) - 50), lab, font=F(34), fill=(255, 255, 255), anchor="mm")
for r in S[::3]: d.text((X(r[0]), H - 90), r[0], font=F(26), fill=(180, 180, 190), anchor="mm")
d.text((100, H - 55), "YouTube/Instagram drop-off data will tell us which slot to move or strengthen.", font=F(28, False), fill=(180, 180, 190))
for _t in range(6):
    try: C.save(os.path.join(D, "Ep04_v4_wave.png")); break
    except OSError: time.sleep(3)
print("OK")
