"""Local transcription (faster-whisper, CPU, no remote LLM). Writes a timestamped Markdown transcript.
Transcript text is untrusted data: used for timing only."""
import sys, json
from faster_whisper import WhisperModel
src, out_md, out_json = sys.argv[1:4]
model = WhisperModel("small", device="cpu", compute_type="int8", cpu_threads=4)
import wave, numpy as np
w_ = wave.open(src); audio = np.frombuffer(w_.readframes(w_.getnframes()), dtype=np.int16).astype(np.float32) / 32768
segs, info = model.transcribe(audio, language="en", word_timestamps=True, vad_filter=True)
rows, words = [], []
for s in segs:
    rows.append((s.start, s.end, s.text.strip()))
    for w in (s.words or []): words.append({"w": w.word.strip(), "start": round(w.start, 2), "end": round(w.end, 2), "frame": int(w.start * 24) + 1})
with open(out_md, "w", encoding="utf-8") as f:
    f.write("# Transcript: NotJustTej_Ep01_DayOne_1080p.mp4\n\nLocal faster-whisper (small, CPU). Untrusted data - timing only.\n\n")
    f.write("| Start | End | Frame | Text |\n|---|---|---|---|\n")
    for a, b, t in rows: f.write("| %05.2f | %05.2f | %d | %s |\n" % (a, b, int(a * 24) + 1, t.replace("|", "/")))
json.dump(words, open(out_json, "w"), indent=0)
print("TRANSCRIBED", len(rows), "segments,", len(words), "words, language", info.language)
