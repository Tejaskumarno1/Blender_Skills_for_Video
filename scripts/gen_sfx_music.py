"""Generate Ep01 sound effects + music with ElevenLabs and write their frame schedules.
   python gen_sfx_music.py [sfx] [music]
"""
import subprocess, sys, os, json
API = r"D:\new_2_video\Scripts\el_api.py"
A = r"D:\new_2_video\Audio"
# id, file, seconds, prompt, [(frame, volume), ...]
SFX = [
 ("open_hit", 2.0, "Huge cinematic impact hit with deep sub boom and brass stab, epic trailer style", [(1, 0.7)]),
 ("bike_fly", 2.5, "Motorcycle engine revving high while flying through the air, strong wind rushing past", [(4, 0.45)]),
 ("shimmer", 1.0, "Bright magical shimmer sparkle chime", [(17, 0.4), (1212, 0.5)]),
 ("scratch", 1.0, "Vinyl record scratch stop, comedic freeze frame", [(56, 0.8)]),
 ("pop", 0.5, "Short cartoon surprise pop sound, exclamation", [(58, 0.6)]),
 ("glitch", 0.5, "Short digital glitch stutter, video game error sound", [(160, 0.6)]),
 ("sweat", 0.5, "Cartoon sweat drop plink sound", [(175, 0.5)]),
 ("fall_whistle", 0.8, "Cartoon falling whistle, heavy object dropping from the sky", [(244, 0.5)]),
 ("boom", 1.2, "Deep cinematic bass drop hit, single massive boom with dirt impact", [(262, 0.9)]),
 ("anger", 0.6, "Cartoon angry steam puff", [(266, 0.45)]),
 ("jump", 0.8, "Fast upward whoosh, cartoon jump spring", [(280, 0.6)]),
 ("slowmo", 0.8, "Slow motion time freeze, deep pitched down whoosh", [(296, 0.55)]),
 ("land", 0.8, "Hero landing impact on dirt, punchy thud with small debris", [(316, 0.75)]),
 ("sign_fall", 1.0, "Large wooden sign tipping over and crashing flat on the ground", [(330, 0.45)]),
 ("drone", 1.5, "Smooth cinematic camera whoosh, drone flyover", [(361, 0.4)]),
 ("fire_whoomp", 1.0, "Campfire flaring up, warm whoomp with crackling", [(413, 0.55)]),
 ("dun", 2.0, "Ominous orchestral swell with dramatic dun hit, vertigo zoom", [(482, 0.7)]),
 ("laptop_die", 1.5, "Laptop fan whirring loudly then sputtering, electrical crackle and glitchy power down", [(576, 0.6)]),
 ("sad_violin", 1.5, "Short comedic sad violin sting, meme style", [(577, 0.55)]),
 ("grow", 0.7, "Cartoon growing sound, rising pitch stretch, giant transformation", [(601, 0.65)]),
 ("stomp", 1.0, "Giant footstep stomp, ground shaking boom with rumble", [(625, 0.85)]),
 ("spin", 1.5, "Fast spinning top whir accelerating, whoosh", [(648, 0.55)]),
 ("pops5", 1.0, "Five quick cartoon pop boing sounds in a row", [(672, 0.5)]),
 ("tapestop", 1.0, "Tape stop slowdown into a soft cartoon snore", [(700, 0.5)]),
 ("footsteps", 5.5, "Calm footsteps walking on soft grass at night", [(724, 0.35)]),
 ("keyboard", 1.5, "Mechanical keyboard typing, a few soft clicks", [(880, 0.35)]),
 ("chair_spin", 1.0, "Office chair spinning squeak with a quick whoosh", [(913, 0.45), (931, 0.45), (956, 0.45)]),
 ("rec_stop", 0.5, "Short record stop scratch, comedic", [(925, 0.55), (950, 0.55), (975, 0.55)]),
 ("engine_rev", 1.2, "Motorcycle engine revving twice, aggressive", [(1062, 0.55)]),
 ("clunk", 0.6, "Heavy switch clunk and a motorcycle headlight humming on", [(1068, 0.6)]),
 ("boing", 0.5, "Cartoon spring boing", [(1070, 0.5), (1088, 0.55)]),
 ("takeoff", 1.5, "Motorcycle accelerating hard from standstill, engine roar", [(1105, 0.6)]),
 ("ramp", 1.0, "Motorcycle hitting a wooden ramp and launching into the air, whoosh", [(1131, 0.6)]),
 ("barrel", 1.0, "Spinning aerial whoosh, barrel roll", [(1160, 0.5)]),
 ("crash", 2.0, "Cartoon crash, metal clatter and parts bouncing, one bolt rolling away", [(1249, 0.75)]),
 ("birds", 2.0, "Cartoon tweeting birds circling, dizzy", [(1252, 0.4)]),
 ("sizzle", 2.0, "Soft sizzling smoke, small smoulder", [(1255, 0.3)]),
 ("neon", 1.5, "Neon sign flickering on with electric buzz clicks, then steady hum", [(1357, 0.55)]),
 ("ting", 0.5, "Short sparkle ting, cartoon wink", [(1430, 0.5)]),
 ("amb_camp", 20.0, "Calm night campsite ambience, crickets chirping and a crackling campfire, gentle wind", [(97, 0.22), (577, 0.22), (1249, 0.22)]),
 ("amb_field", 15.0, "Quiet night meadow ambience, crickets and a faint distant campfire", [(721, 0.2)]),
]
MUSIC = [
 ("M1", 22000, "Instrumental for a funny chaotic YouTube Short, 120 BPM, F minor. Starts with a huge cinematic trailer hit with brass and pounding drums for two seconds, then a hard stop and two seconds of silence, then a quirky playful plucky synth groove with a light beat, building into an ominous orchestral swell at the end.", 1),
 ("M2", 16000, "Instrumental, 120 BPM, F minor. First eight seconds: bass-boosted phonk drop with distorted 808s, maximum energy, ending with a tape-stop. Last eight seconds: soft emotional lo-fi piano with warm pads, calm, no drums.", 529),
 ("M3", 22000, "Instrumental, 120 BPM, F minor. Playful bass groove building with a riser for seven seconds, then a triumphant epic anthem chorus with full drums and synth lead for six seconds, then two seconds of silence, then a warm reprise of a playful theme ending on a bright final chord.", 913),
]
def run(args):
    r = subprocess.run([sys.executable, API] + args, capture_output=True, text=True, stdin=subprocess.DEVNULL)
    return (r.stdout + r.stderr).strip().splitlines()[-1] if (r.stdout + r.stderr).strip() else "no output"
want = set(sys.argv[1:]) or {"sfx", "music"}
if "sfx" in want:
    os.makedirs(os.path.join(A, "sfx"), exist_ok=True); sched = {}
    for sid, secs, prompt, places in SFX:
        out = os.path.join(A, "sfx", sid + ".mp3")
        if not os.path.exists(out): print(sid, run(["sfx", out, str(secs), prompt]))
        for i, (f, vol) in enumerate(places): sched["%s_%d" % (sid, i)] = {"file": sid + ".mp3", "frame": f, "volume": vol}
    json.dump(sched, open(os.path.join(A, "sfx", "sfx_schedule.json"), "w"), indent=1)
if "music" in want:
    os.makedirs(os.path.join(A, "music"), exist_ok=True); sched = {}
    for mid, ms, prompt, frame in MUSIC:
        out = os.path.join(A, "music", mid + ".mp3")
        if not os.path.exists(out): print(mid, run(["music", out, str(ms), prompt]))
        sched[mid] = {"file": mid + ".mp3", "frame": frame, "volume": 0.4}
    json.dump(sched, open(os.path.join(A, "music", "music_schedule.json"), "w"), indent=1)
print("DONE")
