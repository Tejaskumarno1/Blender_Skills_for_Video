"""
Voice v2: natural, emotional delivery.
- Stock voice 'Liam' (energetic social-media creator), model eleven_multilingual_v2.
- Every line is generated WITH the lines before and after it (previous_text / next_text),
  so it is performed in context instead of read in isolation. No [tags].
- Expressive settings: lower stability, some style.
Outputs D:\\new_2_video\\Audio\\vo\\<id>.mp3 (old clone takes are kept in vo\\clone_v1\\).
"""
import os, sys, shutil
sys.path.insert(0, r"D:\new_2_video\Scripts")
import el_api

VOICE = "TX3LPaxmHKxFdv7VOQHJ"     # Liam - Energetic, Social Media Creator
MODEL = "eleven_multilingual_v2"
OUT = r"D:\new_2_video\Audio\vo"
# per-line delivery: (stability, style) - lower stability = more emotion
LINES = [
 ("L01",  "Yep. That's me.",                                        (0.35, 0.45)),
 ("L02",  "You're probably wondering how I got here.",              (0.40, 0.35)),
 ("L03",  "Hi! I'm Tej.",                                           (0.35, 0.50)),
 ("L04",  "And I don't know animation.",                           (0.40, 0.35)),
 ("L04b", "Like... at all.",                                       (0.35, 0.40)),
 ("L06a", "But when someone tells me...",                          (0.40, 0.35)),
 ("L06b", "No!",                                                    (0.25, 0.60)),
 ("L07",  "my brain hears... try it.",                             (0.35, 0.45)),
 ("L08",  "So I tried it. I built a cabin.",                       (0.40, 0.40)),
 ("L09",  "A campfire.",                                            (0.40, 0.40)),
 ("L10",  "And a moon that's way too big.",                        (0.35, 0.45)),
 ("L11",  "My laptop?",                                             (0.35, 0.40)),
 ("L12",  "Crying.",                                                (0.30, 0.50)),
 ("L13",  "I deleted two entire campsites,",                       (0.30, 0.55)),
 ("L14",  "just so it could breathe.",                             (0.40, 0.35)),
 ("L15",  "And this...",                                            (0.55, 0.20)),
 ("L16",  "is where it starts.",                                    (0.55, 0.20)),
 ("L17",  "My desk. My chair. My little corner of the internet.",  (0.50, 0.25)),
 ("L18a", "No plan.",                                               (0.35, 0.40)),
 ("L18b", "No skills.",                                             (0.35, 0.40)),
 ("L18c", "Just vibes.",                                            (0.30, 0.50)),
 ("L19a", "And apparently...",                                     (0.35, 0.40)),
 ("L19b", "a motorcycle.",                                          (0.35, 0.45)),
 ("L20",  "This is day one.",                                       (0.35, 0.50)),
 ("L21",  "Everything after this... I'm learning in front of you.", (0.45, 0.35)),
 ("L22",  "So if you want to watch someone figure it out by refusing to quit,", (0.45, 0.30)),
 ("L23a", "follow.",                                                (0.40, 0.40)),
 ("L23b", "Not Just Tej.",                                          (0.35, 0.50)),
 ("L24",  "See you in episode two.",                                (0.40, 0.40)),
]
os.makedirs(os.path.join(OUT, "clone_v1"), exist_ok=True)
only = set(sys.argv[1:])
for i, (lid, text, (stab, style)) in enumerate(LINES):
    if only and lid not in only: continue
    out = os.path.join(OUT, lid + ".mp3")
    if os.path.exists(out) and not os.path.exists(os.path.join(OUT, "clone_v1", lid + ".mp3")):
        shutil.copy(out, os.path.join(OUT, "clone_v1", lid + ".mp3"))
    prev = " ".join(t for _, t, _ in LINES[max(0, i - 3):i])
    nxt = " ".join(t for _, t, _ in LINES[i + 1:i + 3])
    body = {"text": text, "model_id": MODEL, "previous_text": prev, "next_text": nxt,
            "voice_settings": {"stability": stab, "similarity_boost": 0.8, "style": style, "use_speaker_boost": True}}
    el_api.save(el_api.call("POST", "/v1/text-to-speech/%s?output_format=mp3_44100_128" % VOICE, body, accept="audio/mpeg"), out)
print("DONE")
