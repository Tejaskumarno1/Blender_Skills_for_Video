# Ep04 v4 pipeline (a working example of storyboard -> animatic -> animation)
Order: `storyboard_ep04_v4.py` (30 stills with props/poses/camera per beat; `SB_ONLY=3,7` renders just those; `SB_SAVE=1` saves a .blend per beat)
-> `storyboard_sheets_ep04_v4.py` (pages with HIGH/low badges + the energy-wave chart + overlay frames)
-> `gen_voice_ep04_v4.py` + `measure_vo_v4.py` (voice, only after the owner says so) -> `animatic_ep04_v4.py` (stills timed to the voice + slow push-ins)
-> `build_ep04_v4.py` (the animation: run cycle, fall, treadmill synced to the run, walking in, props per beat, rotating loop, one continuous camera)
-> `render_preview.py` (resumable; `PV_SAMPLES=8`) -> `encode_av_ep04_v4.py` -> `../qa/flicker_scan.py`.
`ep04_lib.py` = pose solver, gesture library, foot-locked walk, paths. Copy the folder into a new episode and edit the beats and props.
Cinematic pass (v4b): `build_ep04_v4.py` now includes the cinematography layer (lenses, DOF, arcs, shake, key/rim lights, motion blur, impact flash, idle life)
-> `render_preview.py` (motion blur on) -> `post_cine_ep04_v4.py` (grade + bloom + vignette + grain + cards) -> `make_sfx_ep04_v4.py` (local synthesised sound bed)
-> `encode_cine_ep04_v4.py` (`ENC_SFX=0` for voice only).
