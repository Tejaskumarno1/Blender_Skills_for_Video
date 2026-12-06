"""Assemble a folder of numbered PNG frames into an H.264 MP4 with Blender's built-in video writer (no ffmpeg install). Silent unless AUDIO (a wav the owner approved) and AUDIO_START (frame) are set.
Run: blender -b --factory-startup --python assemble_frames.py      Environment: FRAMES_DIR (folder of f0001.png ...), OUT (mp4 path), FPS (default 24), EXPECT (optional frame count; fails if different)
Blender must not be rendering at the same time. Verify the result by opening it (the project README shows how)."""
import bpy, os, glob

E = os.environ.get
files = sorted(glob.glob(os.path.join(E("FRAMES_DIR"), "f*.png")))
assert files, "no frames found"
if E("EXPECT"):
    assert len(files) == int(E("EXPECT")), f"expected {E('EXPECT')} frames, found {len(files)}"
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
first = bpy.data.images.load(files[0])
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = first.size[0], first.size[1], 100
sc.render.fps = int(E("FPS", "24"))
sc.frame_start, sc.frame_end = 1, len(files)
ed = sc.sequence_editor_create()
coll = ed.strips if hasattr(ed, "strips") else ed.sequences
st = coll.new_image("film", files[0], 1, 1)
for f in files[1:]:
    st.elements.append(os.path.basename(f))
st.frame_final_duration = len(files)
ims = sc.render.image_settings
if hasattr(ims, "media_type"):
    ims.media_type = "VIDEO"
ims.file_format = "FFMPEG"
sc.render.ffmpeg.format = "MPEG4"
sc.render.ffmpeg.codec = "H264"
sc.render.ffmpeg.constant_rate_factor = "HIGH"
sc.render.ffmpeg.audio_codec = "NONE"
if E("AUDIO"):
    snd = coll.new_sound("voice", E("AUDIO"), 2, int(E("AUDIO_START", "1")))
    sc.render.ffmpeg.audio_codec = "AAC"
    sc.render.ffmpeg.audio_bitrate = 192
sc.render.filepath = E("OUT")
bpy.ops.render.render(animation=True)
print("ASSEMBLED", E("OUT"), len(files), "frames")
