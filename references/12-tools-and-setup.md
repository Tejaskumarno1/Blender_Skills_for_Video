# 12 · Tools, skills and setup

## 1. Installed and used in Ep01

| Tool | Where | Used for |
|---|---|---|
| **Blender 5.3** | `D:\Programs\Blender\blender.exe` | everything 3D; run headless: `blender -b <file.blend> -P <script.py> -- <args>`; `--factory-startup` for clean encode/check jobs |
| Blender Python (`bpy`, `mathutils`, `bmesh`, `bpy_extras.anim_utils`, `world_to_camera_view`) | inside Blender | builder, collisions (ray_cast), camera culling, layered actions |
| Blender **`aud`** | inside Blender | read audio, loudness envelopes, convert to 16 kHz WAV |
| Blender **VSE** (video editor) | inside Blender | final mix: frames + audio + captions → MP4 (H.264/AAC) |
| EEVEE | Blender | renderer (fast, laptop-friendly) |
| **Python** (system) | `D:\Programs\Python` | controllers, ElevenLabs, Whisper, Pillow, QA |
| **ElevenLabs** API + MCP | `scripts/el_api.py`; MCP via `D:\Programs\Python\Scripts\uvx.exe elevenlabs-mcp` (`d:\Peblo\.mcp.json`) | voice (TTS), SFX (`sound-generation`), music (`music`) |
| **faster-whisper** (`small`, int8, CPU, 4 threads) | pip | word timestamps, transcripts (local only, untrusted text) |
| **numpy** | pip | envelopes, frame diffs, glitch |
| **Pillow** | pip | captions, glitch, contact sheets |
| **OpenCV** (`cv2`) | pip | frame reading, visual checks |
| **PySceneDetect** | pip | cut detection in QA and in reference analysis |
| PowerShell | Windows | process control (closing Blender), battery check (`Win32_Battery`), opening files |

Environment variable: `ELEVENLABS_API_KEY` (Windows user env; `el_api.py` also reads it from the
registry). Never print it.

## 2. Claude Code skills/agents that helped

- This skill (`video-blender`) is the main playbook.
- `Explore`/`general-purpose` agents for searching GitHub/tools (only when the owner asks).
- Artifact pages are optional for sharing scripts/plans; the owner works with `.md` files on D:.

## 3. Recommended (not installed yet: install only if the owner asks)

| Tool | Why |
|---|---|
| **blender-mcp** (ahujasid/blender-mcp) | drive a live Blender GUI from Claude (inspect the scene while the owner watches) |
| **Auto-Rig Pro / Rokoko retargeting / Mixamo add-on** | retarget mocap or Mixamo animations to new characters (long-form needs many actions) |
| **Camera Shakify** | realistic handheld camera shake presets |
| **librosa** | music beat/onset detection for beat-synced cuts |
| **Captacity / Remotion** | alternative caption/motion-graphics pipelines |
| **mcp-video / llm-video-mcp** | video-editing helpers via MCP |
| **ffmpeg** (standalone) | fast concat of chapters, loudness normalisation (`loudnorm`) for long-form |

## 4. Paths to update for a new project

Every script has hard-coded `D:\new_2_video\...` paths at the top (`BLENDER`, `BLEND`, `A`, `VO`,
`OUT`, `FR`, caption dirs). When starting a new project: copy `scripts/` into
`<project>\Scripts\` and replace `D:\new_2_video` with the new project root. (Future improvement:
one `project_config.json` read by all scripts. See §5 below.)

## 5. Known gaps / future work

1. Turn `build_ep01.py` into a reusable library (`vb_core.py`: helpers, rig, poses, collisions,
   cameras) + a per-episode config (characters, timelines, shots).
2. A single `project_config.json` for all paths.
3. A reference-video analyser script (cuts + shot sheet + beat grid in one command).
4. Character sheets for Tej and the future mythology cast.
5. Episode naming/versioning: `EpNN_<title>_preview_vN.mp4`, `EpNN_<title>_<res>_vN.mp4`.
