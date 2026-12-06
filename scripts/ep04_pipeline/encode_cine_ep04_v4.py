"""Graded frames (Renders\\preview_v4_cine) + the voice (Audio\\vo_v4) + the sound-design bed (Audio\\sfx_v4\\sfx_mix.wav) -> MP4.
  blender -b --factory-startup -P encode_cine_ep04_v4.py            (voice + sound design)
  set ENC_SFX=0 for a voice-only version.  Output: Renders\\Ep04_preview_v4_cine.mp4 (or ..._cine_voiceonly.mp4)"""
import bpy, os, json
R = r"D:\NotJustTej_Ep04_v2"; SRC = R + r"\Renders\preview_v4_cine"; VO = R + r"\Audio\vo_v4"; SFX = R + r"\Audio\sfx_v4\sfx_mix.wav"
USE = os.environ.get("ENC_SFX", "1") == "1"; OUT = R + (r"\Renders\Ep04_preview_v4_cine.mp4" if USE else r"\Renders\Ep04_preview_v4_cine_voiceonly.mp4")
N = len([f for f in os.listdir(SRC) if f.startswith("f") and f.endswith(".png")])
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene; sc.render.fps = 24; sc.frame_start, sc.frame_end = 1, N
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 540, 960, 100
se = sc.sequence_editor_create(); coll = se.strips
im = coll.new_image("frames", os.path.join(SRC, "f0001.png"), 1, 1)
for f in range(2, N + 1): im.elements.append("f%04d.png" % f)
tl = json.load(open(os.path.join(VO, "timeline.json"))); dur = json.load(open(os.path.join(VO, "durations.json")))
for i, t in enumerate(x for x in tl if x["line"]):
    st = coll.new_sound("VO_" + t["line"], os.path.join(VO, t["line"] + ".mp3"), 2 + i % 2, max(1, t["voice_frame"]))
    st.volume = min(4.0, 10 ** ((-12.5 - dur[t["line"]]["db"]) / 20))
if USE and os.path.exists(SFX):
    sf = coll.new_sound("SFX_BED", SFX, 5, 1); sf.volume = 0.55
sc.audio_volume = 0.85
sc.view_settings.view_transform = 'Standard'; sc.view_settings.look = 'None'
r = sc.render
if hasattr(r.image_settings, "media_type"): r.image_settings.media_type = 'VIDEO'
r.image_settings.file_format = 'FFMPEG'; r.ffmpeg.format = 'MPEG4'; r.ffmpeg.codec = 'H264'
r.ffmpeg.constant_rate_factor = 'MEDIUM'; r.ffmpeg.audio_codec = 'AAC'; r.ffmpeg.audio_bitrate = 192
r.filepath = OUT; r.use_sequencer = True
bpy.ops.render.render(animation=True)
print("ENCODED", OUT, N, "frames", "(sfx)" if USE else "(voice only)")
