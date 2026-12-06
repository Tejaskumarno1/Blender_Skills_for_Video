"""Measure each voice clip: total frames, speech start/end (frames, from loudness), RMS dBFS. Writes Audio\\vo\\durations.json
  blender -b --factory-startup -P measure_vo.py"""
import aud, json, os, math
import numpy as np
VO = r"D:\NotJustTej_Ep04_v2\Audio\vo_v4"
lines = json.load(open(os.path.join(VO, "lines.json"))); out = {}
for L in lines:
    fp = os.path.join(VO, L["id"] + ".mp3"); snd = aud.Sound(fp); a = snd.data(); rate = snd.specs[0]
    mono = np.abs(a).mean(axis=1) if a.ndim > 1 else np.abs(a)
    win = rate / 24.0; n = int(len(mono) / win)
    e = np.array([mono[int(i * win):int((i + 1) * win)].mean() for i in range(n)])
    idx = np.where(e > e.max() * 0.08)[0]
    act = mono[mono > mono.max() * 0.05]
    out[L["id"]] = {"frames": n, "speech_start": int(idx[0]), "speech_end": int(idx[-1]),
                    "db": round(20 * math.log10(float(np.sqrt((act ** 2).mean())) + 1e-9), 1)}
json.dump(out, open(os.path.join(VO, "durations.json"), "w"), indent=1)
for k, v in out.items(): print("%-4s %3d frames  speech %3d-%3d  %.1f dB" % (k, v["frames"], v["speech_start"], v["speech_end"], v["db"]))
print("DONE")
