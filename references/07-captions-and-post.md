# 07 · Captions (karaoke subtitles) and post effects

## 1. Karaoke subtitles: `scripts/make_captions.py <W> <H>`

- One **transparent full-frame PNG per state** (sentence + highlighted word/group), made with Pillow.
- Font: Arial Black (`C:\Windows\Fonts\ariblk.ttf`; fallback Arial Bold), size `0.062*W`,
  white `(255,255,255)` text, **yellow highlight** `(255,214,10)`, dark outline `(15,15,20)` with stroke `0.12*size`.
- Max line width 84 % of W; centred; line height 1.25×.
- Position (Shorts): top of the text at **13 % of H**, below the platform's top UI and above faces.
  From the ending (frame ≥ 1249) at **36 % of H**, below the neon sign. Move captions away from any
  on-screen sign or face.
- Long-form 16:9: lower third (≈ 80 % of H), smaller font (`0.04*W`), max 2 lines.
- Timing from `captions.json`. Each word ends no later than its clip's speech end. **Group quick
  words** so that every highlight lasts **≥ 5 frames** (fixes "words flashing for 2–3 frames").
  The last word is held 8 frames after the speech. Captions never overlap in time.
- Output `Captions/<W>x<H>/cap_####.png` + `captions_schedule.json` [{file, frame, end, line}].
- **Make captions at the render resolution.** Regenerate them for the final (1080×1920) after any
  timing change. Stale captions = wrong words.
- `encode_av.py` adds them as image strips on channels 20/21 with `ALPHA_OVER`.
- Non-Latin scripts (Hindi/Telugu/Sanskrit for `11`): use a font that supports them (`Nirmala UI`
  `C:\Windows\Fonts\Nirmala.ttc`, or Noto Sans Devanagari/Telugu) and render with Pillow + raqm
  layout so ligatures are correct.

## 2. Screen glitch: `scripts/glitch_post.py <frames_dir> <center_frame> [half=5]`

Applied to the **rendered PNGs** (post), around the frame of the word "animation" (`events.json`):
1. RGB channel split (3 % of W × intensity),
2. sliced horizontal bands shifted sideways,
3. green/pink/yellow colour bars,
4. blocky digital noise,
5. scanlines.

The intensity curve stutters (`-5: .25 … 0: 1.0 … 5: .2`) like a real glitch. Originals are
backed up in `<frames>\_glitch_orig\`, and a re-run always starts from the clean originals.
`render_safe2.py` applies it automatically before encoding.

The owner asked for "a proper glitch, like a screen glitch". A face-sticker glitch alone was not
enough; the post effect sells it. Don't move the character during the glitch (a position jump was rejected).

## 3. Other post ideas (same pattern: numpy/Pillow on the frames, back up the originals first)

- Flash frame (white/red) on an impact: 1–2 frames.
- Vignette, film grain, letterbox for long-form cinematic chapters.
- Chapter title cards (Pillow text over a blurred frame) for `11`.
