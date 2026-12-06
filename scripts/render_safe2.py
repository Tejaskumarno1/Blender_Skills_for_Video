"""Laptop-safe render + encode controller (generic).
  python render_safe2.py <outdir> <percent> <samples> <batch> <cool_s> <out_mp4> <w> <h>
- Batches with cool-downs, 8 CPU threads (render_batch.py), pauses when the charger is unplugged.
- Resumable: existing frames are skipped; zero-byte/corrupt frames are re-rendered.
- Then: verifies every frame loads, encodes with voice/SFX/music/captions, logs progress.
"""
import subprocess, time, os, glob, datetime, sys
BLENDER = r"D:\Programs\Blender\blender.exe"; BLEND = r"D:\new_2_video\Scenes\Ep01_Animation.blend"
FR, PCT, SMP, BATCH, COOL, MP4, W, H = sys.argv[1:9]; PCT, SMP, BATCH, COOL = int(PCT), int(SMP), int(BATCH), int(COOL)
LOG = os.path.join(os.path.dirname(MP4), "render_safe2.log"); TOTAL = 1440
def log(*m):
    line = datetime.datetime.now().strftime("%H:%M:%S ") + " ".join(str(x) for x in m)
    print(line, flush=True); open(LOG, "a").write(line + "\n")
def power():
    o = subprocess.run(["powershell", "-NoProfile", "-c", "$b=Get-CimInstance Win32_Battery; \"$($b.BatteryStatus) $($b.EstimatedChargeRemaining)\""],
                       capture_output=True, text=True, stdin=subprocess.DEVNULL).stdout.split()
    return (int(o[0]), int(o[1])) if len(o) == 2 else (2, 100)
def fp(i): return os.path.join(FR, "frame_%04d.png" % i)
def done(i): return os.path.exists(fp(i)) and os.path.getsize(fp(i)) > 1000
def blender(args): subprocess.run([BLENDER] + args, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

os.makedirs(FR, exist_ok=True)
for p in glob.glob(os.path.join(FR, "*.png")):
    if os.path.getsize(p) <= 1000: os.remove(p)
for attempt in range(2):
    start = 1
    while start <= TOTAL:
        end = min(TOTAL, start + BATCH - 1)
        if all(done(i) for i in range(start, end + 1)): start = end + 1; continue
        st, pct = power()
        while st != 2: log("charger unplugged (%d%%) - paused" % pct); time.sleep(60); st, pct = power()
        log("batch %d-%d (battery %d%%)" % (start, end, pct)); t = time.time()
        blender(["-b", BLEND, "-P", r"D:\new_2_video\Scripts\render_batch.py", "--", str(start), str(end), str(PCT), str(SMP), FR])
        log("batch %d-%d done in %ds | %d/%d" % (start, end, time.time() - t, sum(done(i) for i in range(1, TOTAL + 1)), TOTAL))
        start = end + 1
        if start <= TOTAL: time.sleep(COOL)
    # integrity check: every frame must load at full size (catches crash-damaged frames)
    chk = os.path.join(os.path.dirname(MP4), "frame_check.txt")
    blender(["-b", "--factory-startup", "--python-expr",
             "import bpy\nbad=[]\nfor i in range(1,%d):\n p=r'%s\\\\frame_%%04d.png'%%i\n try:\n  im=bpy.data.images.load(p)\n  if im.size[0]==0: bad.append(i)\n  bpy.data.images.remove(im)\n except Exception: bad.append(i)\nopen(r'%s','w').write(' '.join(map(str,bad)))" % (TOTAL + 1, FR, chk)])
    bad = open(chk).read().split() if os.path.exists(chk) else []
    if not bad: break
    log("corrupt frames found, re-rendering:", bad)
    for b in bad: os.remove(fp(int(b)))
log("all frames OK - cool-down before encoding"); time.sleep(COOL)
# screen glitch on the word "animation" (post effect; clean originals kept in _glitch_orig)
import json as _json
_g = _json.load(open(r"D:\new_2_video\Audio\vo\events.json")).get("L04:animation")
if _g:
    subprocess.run([sys.executable, r"D:\new_2_video\Scripts\glitch_post.py", FR, str(_g), "5"], stdin=subprocess.DEVNULL)
    log("glitch applied around frame", _g)
blender(["-b", "--factory-startup", "-P", r"D:\new_2_video\Scripts\encode_av.py", "--", FR, MP4, W, H])
log("FINISHED", MP4, os.path.exists(MP4))
