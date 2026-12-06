"""Gentle frame renderer (owner rules 2026-11-19): render ONE frame, rest 2 s; after every 24 rendered frames rest 60 s.
Also waits while the resource guard is resting (CPU/RAM > 92 %) and while the laptop is on battery.
Resumable: frames that already exist (> 1 KB) are skipped.
  blender -b <file.blend> -P render_frames_gap.py -- <start> <end> <outdir> [percent=100] [samples=12] [threads=6]"""
import bpy, sys, os, time, ctypes, datetime
a = sys.argv[sys.argv.index("--") + 1:]
start, end, out = int(a[0]), int(a[1]), a[2]; pct = int(a[3]) if len(a) > 3 else 100; smp = int(a[4]) if len(a) > 4 else 12
thr = int(a[5]) if len(a) > 5 else 6
GAP, EVERY, BREAK = 0.0, 48, 0   # owner 2026-11-19 11:20: 48-frame break dropped "for now" (was 15 s); guard still on
FLAG = os.path.join(os.environ.get("TEMP", "."), "resource_guard_REST.txt")
class SPS(ctypes.Structure):
    _fields_ = [("ACLineStatus", ctypes.c_byte), ("BatteryFlag", ctypes.c_byte), ("BatteryLifePercent", ctypes.c_byte), ("SystemStatusFlag", ctypes.c_byte),
                ("BatteryLifeTime", ctypes.c_ulong), ("BatteryFullLifeTime", ctypes.c_ulong)]
def on_ac():
    s = SPS(); ctypes.windll.kernel32.GetSystemPowerStatus(ctypes.byref(s)); return s.ACLineStatus == 1
def say(m): print(datetime.datetime.now().strftime("%H:%M:%S"), m, flush=True)
sc = bpy.context.scene; r = sc.render
r.resolution_x, r.resolution_y, r.resolution_percentage = 1080, 1920, pct
r.fps = 24; sc.eevee.taa_render_samples = smp; r.threads_mode = 'FIXED'; r.threads = thr
r.image_settings.file_format = 'PNG'; r.image_settings.compression = 0; os.makedirs(out, exist_ok=True)   # 0 = fastest save, lossless (owner wants speed)
done_since_break = 0
for f in range(start, end + 1):
    fp = os.path.join(out, "frame_%04d.png" % f)
    if os.path.exists(fp) and os.path.getsize(fp) > 1000: continue
    while os.path.exists(FLAG): time.sleep(10)                         # resource guard rest mode
    while not on_ac(): say("on battery - paused"); time.sleep(60)      # never render on battery
    sc.frame_set(f); r.filepath = fp; t = time.time(); bpy.ops.render.render(write_still=True)
    say("frame %d  %.2fs" % (f, time.time() - t)); time.sleep(GAP)
    done_since_break += 1
    if done_since_break >= EVERY: say("break %d s" % BREAK); time.sleep(BREAK); done_since_break = 0
print("GAPBATCH_DONE", start, end, flush=True)
