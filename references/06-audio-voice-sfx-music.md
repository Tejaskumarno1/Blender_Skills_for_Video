# 06 · Audio: voice, SFX, music, alignment, mixing

Tools: **ElevenLabs** (REST API through `scripts/el_api.py`, or the ElevenLabs MCP server),
**faster-whisper** (local word timestamps), Blender **`aud`** (reading audio, loudness), Blender
**VSE** (final mix and encode).

## 1. Voice (P6)

- **Voice:** `Liam` (`TX3LPaxmHKxFdv7VOQHJ`): energetic social-media creator, the Ep01 approved voice.
  The cloned owner voice was **rejected** ("cringy, no emotion"). Don't use clones unless asked.
- **Model:** `eleven_multilingual_v2` (also Hindi/Telugu/Sanskrit-friendly for `11`).
- **One request per line** (`scripts/gen_vo2.py`), with **context**: `previous_text` = the up to 3
  lines before it, `next_text` = the up to 2 lines after it. The line is performed in context, not
  read in isolation.
- Settings per line: `stability` 0.25–0.55 (lower = more emotion; shouts 0.25, calm 0.55),
  `style` 0.2–0.6, `similarity_boost` 0.8, `use_speaker_boost` true. No [tags].
- Keep the old takes (`vo/clone_v1/`, `L03_v7.mp3`). Never overwrite without a backup.
- Name pronunciation: ElevenLabs said "Tej" as "Tedge". The owner accepted it. If it matters, try
  spelling it phonetically ("Tayj") or SSML-like respelling in a separate take.
- Let the owner hear a sample line **before** generating everything (credits).
- `durations.json`: per clip `speech_start` / `speech_end` in frames (measured from loudness).

## 2. Alignment (P7): `scripts/align_vo.py`

The voice is the master clock.
- `WANT = {line_id: start_frame}` or `"end:<frame>"` (the line must **end** on a beat, e.g. "a
  motorcycle" ends when the headlight turns on).
- Lines are placed in order, **never overlapping**: `start = max(want, prev_speech_end + GAP)`,
  GAP = 8 frames. (This fixed "cabin campfire" running together.)
- Whisper (`small`, int8, CPU, 4 threads) on each 16 kHz clip → word timestamps → absolute frames.
  If the word count differs from the script, spread the script's words over the speech span by
  letter count. **The script text is the caption text; Whisper only gives timing.**
- Outputs: `vo_schedule.json` (placements), `captions.json` (words with `f0`/`f1`), `events.json`
  (`"L23b:tej": 1369` …). Animation, the glitch effect and QA read `events.json`.
- Convert clips to 16 kHz WAV with Blender `aud` (PyAV in faster-whisper was broken here:
  `metadata_errors` error) and pass numpy arrays to Whisper.

## 3. SFX (P8): `scripts/gen_sfx_music.py`

- ElevenLabs `POST /v1/sound-generation` (`duration_seconds`, `prompt_influence 0.5`).
- Write prompts **cinematic and specific** ("Hero landing impact on dirt, punchy thud with small
  debris"). Avoid "cartoon boing / pop / sweat plink": the owner found the cartoon SFX cringy and
  they were removed in the clean mix.
- Each SFX: `(id, seconds, prompt, [(frame, volume), ...])` → `sfx_schedule.json`.
- **Ambience beds** (`amb_*`: campsite crickets + fire, meadow) run under whole sections, so there is
  never dead silence. Fade in 10 f, fade out 16 f.
- Place an SFX so it **doesn't mask a word** ("Crying" was masked → the SFX was moved later and made quieter).

## 4. Music (P8)

- ElevenLabs `POST /v1/music` (`music_length_ms`). Prompt structure: genre, **120 BPM**, key (F minor),
  and a section-by-section description that matches the energy map (e.g. "8 s phonk drop with
  tape-stop, then 8 s soft lo-fi piano").
- 120 BPM at 24 fps = **12 frames per beat**: put hits and cuts on multiples of 12 from the music start.
- Cut cues into sections with `offset` (seconds into the file) and `end` (frame) in
  `music_schedule.json`. **Crossfade** sections (fade in 6 f / out 12 f) and avoid gaps
  (the 28–30 s silence bug).
- `duck: true` on every music strip.

Ep01 cue map: M1_hook 1–56 · M3_intro 97–261 · M3_tour 317–484 · M2_phonk 601–726 ·
M2_lofi 706– (offset 8 s) · M3_climax 913–1248 · M3_reprise 1290–1440.

## 5. Mixing (in `scripts/encode_av.py`)

- **Loudness normalisation per layer:** measure the RMS of the *active* part of each clip
  (samples > 5 % of the max), gain = target − measured, capped at ×4.
  Targets (Shorts/Reels): voice **−12.5**, SFX **−22.5**, music **−21.5** dBFS. The schedule `volume`
  is a relative trim around the reference (vo 1.0, sfx 0.6, music 0.45).
- **Ducking:** music × 0.5 while the voice is speaking (from `durations.json` speech spans), ramps of
  6 f down and 8 f up.
- **Fades:** music 6/12 f, ambience 10/16 f. Nothing starts or stops abruptly.
- Channels: voice 2–3, SFX 4–7, music 9–10, captions 20–21.
- Check: listen at phone volume; nothing "too loud or too calm" (owner feedback).

## 6. Audio cue sheet (template `templates/04-audio-cue-sheet.md`)

One row per cue: time, frame, layer (VO/SFX/MUS/AMB), ID, description/prompt, volume, energy
(high/low), what it syncs to.

## 7. MCP vs script

The ElevenLabs MCP server is configured (`d:\Peblo\.mcp.json`, `uvx elevenlabs-mcp`, key from env,
base path `D:\new_2_video\Audio`). For batch work the scripts are better: repeatable, with context
fields, logged. Use MCP for one-off experiments (voice search, `text_to_voice` design).
