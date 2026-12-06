"""
Voice re-placement + word timing for captions and animation events.
- No two lines overlap: each line starts >= 8 frames after the previous line's speech ends.
- Key anchors kept: "No!" on the slam (262), chair stops (925/950/975), "motorcycle" ends on the headlight (1068).
- Per-clip word timestamps from local faster-whisper (CPU, 4 threads). Transcribed text is untrusted - timing only.
Writes: vo_schedule.json (placements), captions.json (sentences + absolute word frames), events.json (frames for glitch/point/sign/wave/wink).
"""
import json, os, sys, wave
import numpy as np
from faster_whisper import WhisperModel
sys.path.insert(0, r"D:\new_2_video\Scripts")
from gen_vo2 import LINES

VO = r"D:\new_2_video\Audio\vo"
dur = json.load(open(os.path.join(VO, "durations.json")))
sched = json.load(open(os.path.join(VO, "vo_schedule.json")))
GAP = 8
# desired speech-start frame per line ("end:" = speech must END on that frame)
WANT = {"L01": 6, "L02": 42, "L03": 100, "L04": 132, "L04b": 164, "L06a": "end:254", "L06b": 262, "L07": 281,
        "L08": 364, "L09": 425, "L10": 466, "L11": 538, "L12": 577, "L13": 605, "L14": 666, "L15": 736, "L16": 768,
        "L17": 793, "L18a": 925, "L18b": 950, "L18c": 975, "L19a": 1012, "L19b": "end:1068", "L20": 1108,
        "L21": 1148, "L22": 1262, "L23a": 1342, "L23b": 1359, "L24": 1404}
prev_end = -99; place = {}
for lid, text, _ in LINES:
    d = dur[lid]; ln = d["speech_end"] - d["speech_start"]
    w = WANT[lid]
    start = (int(w[4:]) - ln) if isinstance(w, str) else w
    start = max(start, prev_end + GAP)
    place[lid] = start - d["speech_start"]; prev_end = start + ln
    sched[lid]["frame"] = place[lid]
json.dump(sched, open(os.path.join(VO, "vo_schedule.json"), "w"), indent=1)

model = WhisperModel("small", device="cpu", compute_type="int8", cpu_threads=4)
caps, events = [], {}
for lid, text, _ in LINES:
    wf = wave.open(os.path.join(VO, "wav16k", lid + ".wav"))
    audio = np.frombuffer(wf.readframes(wf.getnframes()), dtype=np.int16).astype(np.float32) / 32768
    segs, _ = model.transcribe(audio, language="en", word_timestamps=True, vad_filter=False)
    ww = [(w.start, w.end) for s in segs for w in (s.words or [])]
    disp = text.split()
    if len(ww) != len(disp):            # fall back: spread script words over the measured speech span
        a = dur[lid]["speech_start"] / 24.0; b = dur[lid]["speech_end"] / 24.0
        tot = sum(len(x) for x in disp); t = a; ww = []
        for x in disp:
            dt = (b - a) * len(x) / tot; ww.append((t, t + dt)); t += dt
    words = [{"w": x, "f0": place[lid] + int(round(s * 24)) + 1, "f1": place[lid] + int(round(e * 24)) + 1} for x, (s, e) in zip(disp, ww)]
    caps.append({"id": lid, "text": text, "on": sched[lid]["on"], "words": words})
    for x in words:
        k = x["w"].lower().strip(".,!?")
        if k in ("animation", "follow", "tej", "see", "two", "motorcycle", "day", "no"): events.setdefault(lid + ":" + k, x["f0"])
    print("ALIGN %-5s placed f%4d  speech f%4d-%4d | %s" % (lid, place[lid], words[0]["f0"], words[-1]["f1"], text))
json.dump(caps, open(os.path.join(VO, "captions.json"), "w"), indent=1)
json.dump(events, open(os.path.join(VO, "events.json"), "w"), indent=1)
print("EVENTS", events)
