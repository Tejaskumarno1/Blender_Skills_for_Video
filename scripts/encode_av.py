"""Join rendered PNG frames + all scheduled audio (voice, SFX, music) into an MP4.
  blender -b --factory-startup -P encode_av.py -- <frames_dir> <out.mp4> <w> <h>

Schedules (Audio\\<sub>\\<sub>_schedule.json): {id: {file, frame, volume, offset(sec), end(frame), duck}}
Music marked duck=true is lowered to 35% of its level while a voice line is speaking (4-frame ramps).
"""
import bpy, os, sys, glob, json
_args = sys.argv[sys.argv.index("--") + 1:]
src, out, w, h = _args[:4]
MODE = _args[4] if len(_args) > 4 else "clean"     # "v5" = v5's original sound mix (all SFX, raw levels, deep ducking)
files = sorted(glob.glob(os.path.join(src, "frame_*.png")))
s = bpy.context.scene
s.render.resolution_x, s.render.resolution_y, s.render.resolution_percentage = int(w), int(h), 100
s.render.fps = 24; s.frame_start = 1; s.frame_end = len(files)
se = s.sequence_editor_create(); coll = se.strips if hasattr(se, "strips") else se.sequences
st = coll.new_image("frames", files[0], 1, 1)
for f in files[1:]: st.elements.append(os.path.basename(f))
A = r"D:\new_2_video\Audio"

def load(sub):
    p = os.path.join(A, sub, sub + "_schedule.json")
    if MODE == "v5" and os.path.exists(p.replace(".json", "_v5.json")): p = p.replace(".json", "_v5.json")
    return sorted(((k, v) for k, v in json.load(open(p)).items() if not k.startswith("_")), key=lambda kv: kv[1]["frame"]) if os.path.exists(p) else []

# voice speech intervals (for ducking)
dur = json.load(open(os.path.join(A, "vo", "durations.json")))
speech = [(v["frame"] + dur[k]["speech_start"], v["frame"] + dur[k]["speech_end"]) for k, v in load("vo") if k in dur]

import aud, math
import numpy as np
_cache = {}
def rms_db(fp):
    """loudness of the active (non-silent) part of a clip, in dBFS RMS"""
    if fp not in _cache:
        a = aud.Sound(fp).data(); m = np.abs(a).mean(axis=1) if a.ndim > 1 else np.abs(a)
        act = m[m > m.max() * 0.05] if m.max() > 0 else m
        _cache[fp] = 20 * math.log10(float(np.sqrt((act ** 2).mean())) + 1e-9)
    return _cache[fp]
# target loudness per layer (dBFS RMS of the active part); schedule 'volume' = relative trim around REF
TARGET = {"vo": -12.5, "sfx": -22.5, "music": -21.5}   # +4.5 dB vs v6: phone/Reels loudness
REF = {"vo": 1.0, "sfx": 0.6, "music": 0.45}
def gain_for(sub, fp, vol):
    db = TARGET[sub] + 20 * math.log10(max(vol, 1e-3) / REF[sub]) - rms_db(fp)
    return min(4.0, 10 ** (db / 20))
DUCK = 0.5   # music under voice: -6 dB

n = 0
for sub, chan0, nch in (("vo", 2, 2), ("sfx", 4, 4), ("music", 9, 2)):
    for i, (cid, info) in enumerate(load(sub)):
        fp = os.path.join(A, sub, info.get("file", cid + ".mp3"))
        if not os.path.exists(fp): continue
        off = int(round(info.get("offset", 0.0) * 24))
        snd = coll.new_sound(cid, fp, chan0 + i % nch, info["frame"] - off)
        if off: snd.frame_offset_start = off
        if info.get("end"): snd.frame_final_end = min(snd.frame_final_end, info["end"] + 1)
        base = info.get("volume", 1.0) if MODE == "v5" else gain_for(sub, fp, info.get("volume", REF[sub]))
        if MODE == "v5": DUCK = 0.35
        snd.volume = base
        if info.get("duck"):
            a0, a1 = snd.frame_final_start, snd.frame_final_end
            snd.volume = base; snd.keyframe_insert("volume", frame=a0)
            for sa, sb in speech:
                if sb < a0 or sa > a1: continue
                for f, v in ((sa - 6, base), (sa, base * DUCK), (sb, base * DUCK), (sb + 8, base)):
                    if a0 <= f <= a1: snd.volume = v; snd.keyframe_insert("volume", frame=f)
        # smooth fades on music + ambience beds (no abrupt starts/stops)
        if sub == "music" or cid.startswith("amb_"):
            a0, a1 = snd.frame_final_start, snd.frame_final_end
            fi, fo = (6, 12) if sub == "music" else (10, 16)
            for f, v in ((a0, 0.0), (a0 + fi, base), (a1 - fo, base), (a1, 0.0)):
                snd.volume = v; snd.keyframe_insert("volume", frame=f)
        n += 1
# karaoke subtitles (transparent PNGs, one per highlighted word) over the picture
capdir = os.path.join(r"D:\new_2_video\Captions", "%sx%s" % (w, h))
capsched = os.path.join(capdir, "captions_schedule.json")
ncap = 0
if os.path.exists(capsched) and MODE != "nocaptions":
    for i, c in enumerate(json.load(open(capsched))):
        cs = coll.new_image("cap%04d" % i, os.path.join(capdir, c["file"]), 20 + i % 2, c["frame"])
        cs.frame_final_end = c["end"] + 1; cs.blend_type = 'ALPHA_OVER'; ncap += 1
print("CAPTION strips:", ncap)
ims = s.render.image_settings
if hasattr(ims, "media_type"): ims.media_type = 'VIDEO'
ims.file_format = 'FFMPEG'; s.render.ffmpeg.format = 'MPEG4'; s.render.ffmpeg.codec = 'H264'
s.render.ffmpeg.constant_rate_factor = 'HIGH'; s.render.ffmpeg.audio_codec = 'AAC'; s.render.ffmpeg.audio_bitrate = 192
s.render.filepath = out
bpy.ops.render.render(animation=True)
print("ENCODED", out, len(files), "frames,", n, "audio clips")
