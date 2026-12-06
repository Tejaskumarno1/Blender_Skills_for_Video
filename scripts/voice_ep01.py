"""
Put the voiceover into Ep01_Animation.blend and lip-sync Tej's mouth stickers to it.

  blender -b Ep01_Animation.blend -P voice_ep01.py

- Reads D:\\new_2_video\\Audio\\vo\\vo_schedule.json (clip -> start frame, on-camera or not).
- Adds every clip to the Video Sequencer at its frame (so renders have sound).
- For on-camera clips, replaces the mouth keys (Mouth_Anchor["viseme"]) during the clip's speech with
  speech stickers driven by that clip's own loudness: silence 0 | quiet 2 | normal 3/4/5 | loud 13.
  Each sticker is held >= 2 frames. After the line, the emotion mouth comes back.
- Saves the .blend in place.
"""
import bpy, aud, json, os
import numpy as np

VO = r"D:\new_2_video\Audio\vo"
sched = json.load(open(os.path.join(VO, "vo_schedule.json")))
sched = {k: v for k, v in sched.items() if not k.startswith("_")}
sc = bpy.data.scenes["SCN_Town_Animation"]
SPEECH = [3, 4, 3, 5, 3, 2, 4]

def env_of(path):
    snd = aud.Sound(path); a = snd.data(); rate = snd.specs[0]
    mono = np.abs(a).mean(axis=1) if a.ndim > 1 else np.abs(a)
    win = rate / 24.0; n = int(len(mono) / win)
    e = np.array([mono[int(i * win):int((i + 1) * win)].mean() for i in range(n)])
    return e / max(np.percentile(e[e > e.max() * 0.05], 90), 1e-6)

# ---- audio strips ----
se = sc.sequence_editor_create(); coll = se.strips if hasattr(se, "strips") else se.sequences
for st in [s for s in coll if s.name.startswith("VO_")]: coll.remove(st)
for lid, info in sorted(sched.items(), key=lambda kv: kv[1]["frame"]):
    st = coll.new_sound("VO_" + lid, os.path.join(VO, lid + ".mp3"), 2 + (len(coll) % 2), info["frame"])
    st.volume = 1.0

# ---- lip-sync ----
mo = bpy.data.objects["Mouth_Anchor"]
fc = [f for l in mo.animation_data.action.layers for stp in l.strips for cb in stp.channelbags for f in cb.fcurves if f.data_path == '["viseme"]'][0]
total = 0
for lid, info in sorted(sched.items(), key=lambda kv: kv[1]["frame"]):
    if not info["on"]: continue
    e = env_of(os.path.join(VO, lid + ".mp3"))
    idx = np.where(e > 0.12)[0]
    if not len(idx): continue
    a = info["frame"] + int(idx[0]); b = info["frame"] + int(idx[-1]) + 1
    after = fc.evaluate(b + 1)
    for kp in [k for k in fc.keyframe_points if a <= k.co[0] <= b][::-1]: fc.keyframe_points.remove(kp)
    last, hold, syl = None, 0, 0
    for f in range(a, b + 1):
        v = e[f - info["frame"]] if 0 <= f - info["frame"] < len(e) else 0
        s = 0 if v < 0.12 else 2 if v < 0.35 else 13 if v > 1.05 else SPEECH[syl % len(SPEECH)]
        if last is not None and hold < 2 and s != last: s = last
        if s != last:
            if last not in (None, 0): syl += 1
            fc.keyframe_points.insert(f, s).interpolation = 'CONSTANT'; last, hold = s, 0; total += 1
        hold += 1
    fc.keyframe_points.insert(b + 1, after).interpolation = 'CONSTANT'
    print("LIPSYNC", lid, "frames", a, "-", b)
for kp in fc.keyframe_points: kp.interpolation = 'CONSTANT'
fc.update()
sc.render.ffmpeg.audio_codec = 'AAC'
bpy.ops.wm.save_mainfile()
print("VOICE done: strips", len([s for s in coll if s.name.startswith("VO_")]), "mouth keys", total)
