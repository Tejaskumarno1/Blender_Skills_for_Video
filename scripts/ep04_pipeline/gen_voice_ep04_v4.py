"""Ep04 v4 VOICE ONLY (owner's OK 2026-11-22: "do the voice as well"). No SFX, no music.
Voices = Ep03 cast: Tej = Liam, Meera = Bella, Arjun = Chris, Sana = Jessica. Lines = v4 beat sheet + the loop/tease ending.
Output: Audio\\vo_v4\\*.mp3 + lines.json. Existing files are never re-generated.   python gen_voice_ep04_v4.py"""
import os, sys, json
sys.path.insert(0, r"D:\NotJustTej_Ep02\Scripts")
import el_api
A = r"D:\NotJustTej_Ep04_v2\Audio\vo_v4"; os.makedirs(A, exist_ok=True)
VOICES = {"Tej": "TX3LPaxmHKxFdv7VOQHJ", "Meera": "hpp4J3VqNfWAUOO0d1Us", "Arjun": "iP95p4xoKVk53GoZ742B", "Sana": "cgSgspJ2msm6clMCkdW9"}
# id, speaker, text, (stability, style, speed), beat number it belongs to
LINES = [
 ("L01", "Tej",   "Day four. Twelve tickets. Fourteen days.",          (0.35, 0.6, 1.0),  1),
 ("L02", "Tej",   "Three mistakes almost buried me.",                  (0.35, 0.6, 1.0),  2),
 ("M01", "Meera", "Twelve new tickets, Tej!",                          (0.35, 0.5, 1.05), 3),
 ("L03", "Tej",   "I'll do them all. Right now!",                      (0.30, 0.6, 1.12), 4),
 ("L04", "Tej",   "Mistake one. I sprinted.",                          (0.35, 0.55, 1.1), 5),
 ("L05", "Tej",   "Faster. Faster. Nothing.",                          (0.30, 0.6, 1.1),  6),
 ("L06", "Tej",   "A sprint isn't running forever.",                   (0.40, 0.45, 1.05), 7),
 ("L07", "Tej",   "It's a race with a finish line.",                   (0.40, 0.45, 1.05), 8),
 ("L08", "Tej",   "Like exam day. The date never moves.",              (0.40, 0.45, 1.05), 9),
 ("L09", "Tej",   "Ours is fourteen days.",                            (0.40, 0.45, 1.05), 10),
 ("L10", "Tej",   "Mistake two. I packed everything.",                 (0.35, 0.55, 1.1), 11),
 ("A01", "Arjun", "That's burnout.",                                   (0.45, 0.35, 1.0), 12),
 ("L11", "Tej",   "A bag has a size. So does a team.",                 (0.40, 0.45, 1.05), 13),
 ("S01", "Sana",  "Small, medium, big. Weigh first.",                  (0.35, 0.55, 1.1), 14),
 ("L12", "Tej",   "Like packing for two weeks, not forever.",          (0.40, 0.45, 1.05), 15),
 ("L13", "Tej",   "Mistake three. Day fourteen. One ticket left.",     (0.35, 0.55, 1.08), 17),
 ("L14", "Tej",   "So I kept running.",                                (0.30, 0.6, 1.1),  18),
 ("L15", "Tej",   "Past the line. Past midnight.",                     (0.45, 0.4, 1.0),  19),
 ("A02", "Arjun", "Day fourteen. We stop.",                            (0.50, 0.3, 0.95), 20),
 ("L16", "Tej",   "But it's not done.",                                (0.50, 0.35, 0.95), 21),
 ("M02", "Meera", "Then it moves to the next sprint.",                 (0.40, 0.45, 1.05), 22),
 ("L17", "Tej",   "Done work? We show it. That's the demo.",           (0.40, 0.45, 1.08), 23),
 ("L18", "Tej",   "One thing better? That's the retro.",               (0.40, 0.45, 1.08), 24),
 ("L19", "Tej",   "Steal this: a one-week mini-sprint.",               (0.40, 0.4, 1.08), 25),
 ("L20", "Tej",   "Pick a finish day. Pack only what fits. Show your work on the day.", (0.40, 0.45, 1.08), 26),
 ("L21", "Tej",   "Plan. Work. Show. Improve. Repeat.",                (0.35, 0.55, 1.05), 27),
 ("L22", "Tej",   "You know the whole loop. Now, the secret numbers inside it. Tomorrow: why do devs say, three points?", (0.40, 0.5, 1.05), 29),
 ("L23", "Tej",   "I'm learning in front of you. Follow NOT JUST TEJ!", (0.40, 0.45, 1.05), 30),
]
meta = []
for i, (lid, who, text, (stab, style, spd), beat) in enumerate(LINES):
    out = os.path.join(A, lid + ".mp3")
    meta.append({"id": lid, "speaker": who, "text": text, "beat": beat})
    if os.path.exists(out): continue
    prev = " ".join(l[2] for l in LINES[max(0, i - 3):i]); nxt = " ".join(l[2] for l in LINES[i + 1:i + 3])
    body = {"text": text, "model_id": "eleven_multilingual_v2", "previous_text": prev, "next_text": nxt,
            "voice_settings": {"stability": stab, "similarity_boost": 0.8, "style": style, "use_speaker_boost": True, "speed": spd}}
    el_api.save(el_api.call("POST", "/v1/text-to-speech/%s?output_format=mp3_44100_128" % VOICES[who], body, accept="audio/mpeg"), out)
    print("made", lid, flush=True)
json.dump(meta, open(os.path.join(A, "lines.json"), "w"), indent=1)
print("VOICE lines:", len(LINES), "total characters:", sum(len(l[2]) for l in LINES))
