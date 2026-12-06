"""QA on a rendered video: local transcript + word sync vs animation beats + cut list vs plan.
  python qa_video.py <video.mp4> <audio16k.wav>   (wav extracted beforehand)
Transcript is untrusted data - timing only."""
import sys, wave, json
import numpy as np
from faster_whisper import WhisperModel
from scenedetect import open_video, SceneManager
from scenedetect.detectors import ContentDetector
vid, wav = sys.argv[1:3]
w_ = wave.open(wav); audio = np.frombuffer(w_.readframes(w_.getnframes()), dtype=np.int16).astype(np.float32) / 32768
segs, _ = WhisperModel("small", device="cpu", compute_type="int8", cpu_threads=4).transcribe(audio, language="en", word_timestamps=True, vad_filter=True)
words = [(w.word.strip().lower().strip(".,!?"), w.start, w.end) for s in segs for w in (s.words or [])]
print("TRANSCRIPT:", " ".join(w for w, _, _ in words))
def at(tok, after):
    for w, a, b in words:
        if a >= after and w == tok: return a, b
ev = json.load(open(r"D:\new_2_video\Audio\vo\events.json"))
for tok, after, frame, what in [("animation", 4, ev["L04:animation"], "glitch face"), ("no", 10, 262, "NO slam"),
                                ("plan", 37, 925, "chair stop 1"), ("skills", 38.5, 950, "chair stop 2"), ("vibes", 39.5, 975, "chair stop 3"),
                                ("follow", 54, 1342, "point"), ("tej", 56, ev["L23b:tej"], "neon sign lights"), ("see", 57, 1400, "wave")]:
    r = at(tok, after)
    if not r: print("SYNC %-10s not found" % tok); continue
    df = int(round(r[0] * 24)) + 1 - frame
    print("SYNC %-10s %5.2fs vs %-16s f%4d: %+3d frames %s" % (tok, r[0], what, frame, df, "OK" if abs(df) <= 6 else "<-- OFF"))
r = at("motorcycle", 42)
if r: df = int(round(r[1] * 24)) + 1 - 1068; print("SYNC motorcycle(end) %5.2fs vs headlight f1068: %+d frames %s" % (r[1], df, "OK" if abs(df) <= 8 else "<-- OFF"))
cab, camp = at("cabin", 14), at("campfire", 15)
if cab and camp: print("GAP 'cabin' ends %.2fs -> 'campfire' starts %.2fs : gap %.2fs %s" % (cab[1], camp[0], camp[0] - cab[1], "OK" if camp[0] - cab[1] > 0.15 else "<-- TOO CLOSE"))
v = open_video(vid); sm = SceneManager(); sm.add_detector(ContentDetector(threshold=27.0)); sm.auto_downscale = True; sm.detect_scenes(v)
cuts = [a.frame_num + 1 for a, b in sm.get_scene_list()][1:]
print("CUTS detected %d at frames: %s" % (len(cuts), cuts))
