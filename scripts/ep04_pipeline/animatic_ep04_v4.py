"""Ep04 v4 ANIMATIC: the 30 storyboard stills (with banner/tip-card overlay) timed to the voice + slow camera push-ins.
Each beat lasts as long as its line; voice-only (no SFX/music). Voice levelled to -12.5 dBFS RMS (channel target).
  blender -b --factory-startup -P animatic_ep04_v4.py   ->  Renders\\Ep04_animatic_v4.mp4 + Audio\\vo_v4\\timeline.json"""
import bpy, os, json
R_ = r"D:\NotJustTej_Ep04_v2"; OV = R_ + r"\Renders\storyboard_v4\over"; VO = R_ + r"\Audio\vo_v4"; OUT = R_ + r"\Renders\Ep04_animatic_v4.mp4"
lines = {L["beat"]: L for L in json.load(open(VO + r"\lines.json"))}; dur = json.load(open(VO + r"\durations.json"))
LEAD, GAP, MINB = 4, 9, 36
EXTRA_GAP = {20: 22, 21: 12, 19: 4, 27: 14}        # lowest-point beat breathes; loop reveal lingers
HOLD_NOLINE = {16: 36, 28: 84}                       # beats with no line (card only / team wave)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene; sc.render.fps = 24
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 540, 960, 100
se = sc.sequence_editor_create(); coll = se.strips
cur = 1; tl = []
for b in range(1, 31):
    L = lines.get(b)
    if L:
        d = dur[L["id"]]; n = max(MINB, LEAD + (d["speech_end"] - d["speech_start"]) + GAP + EXTRA_GAP.get(b, 0))
        fstart = cur + LEAD - d["speech_start"]
    else:
        n = HOLD_NOLINE[b]; fstart = None
    tl.append({"beat": b, "frame": cur, "len": n, "line": L["id"] if L else None, "voice_frame": fstart}); cur += n
total = cur
for t in tl:
    b = t["beat"]; st = coll.new_image("B%02d" % b, os.path.join(OV, "o_%02d.png" % b), 1, t["frame"]); st.frame_final_duration = t["len"]
    s0, s1 = (1.0, 1.09) if b % 2 else (1.06, 1.0)                  # slow push in / pull out (alternates)
    st.transform.scale_x = s0; st.transform.scale_y = s0
    st.transform.keyframe_insert("scale_x", frame=t["frame"]); st.transform.keyframe_insert("scale_y", frame=t["frame"])
    st.transform.scale_x = s1; st.transform.scale_y = s1
    st.transform.keyframe_insert("scale_x", frame=t["frame"] + t["len"]); st.transform.keyframe_insert("scale_y", frame=t["frame"] + t["len"])
    if t["line"]:
        sd = coll.new_sound("VO_" + t["line"], os.path.join(VO, t["line"] + ".mp3"), 2 + (b % 2), max(1, t["voice_frame"]))
        sd.volume = min(4.0, 10 ** ((-12.5 - dur[t["line"]]["db"]) / 20))
sc.frame_start, sc.frame_end = 1, total + 12; sc.audio_volume = 0.85
json.dump(tl, open(VO + r"\timeline.json", "w"), indent=1)
sc.view_settings.view_transform = 'Standard'; sc.view_settings.look = 'None'
r = sc.render
if hasattr(r.image_settings, "media_type"): r.image_settings.media_type = 'VIDEO'
r.image_settings.file_format = 'FFMPEG'; r.ffmpeg.format = 'MPEG4'; r.ffmpeg.codec = 'H264'
r.ffmpeg.constant_rate_factor = 'MEDIUM'; r.ffmpeg.audio_codec = 'AAC'; r.ffmpeg.audio_bitrate = 192
r.filepath = OUT; r.use_sequencer = True
bpy.ops.render.render(animation=True)
print("ANIMATIC", OUT, "%.1f s" % ((total + 12) / 24))
