# 11 · Long-form storytelling (Ramayana, Mahabharata, Indian history, forgotten stories): ANIME STYLE

The owner wants this series to be **proper animation that looks like anime**, a different look
from the low-poly Tej videos. Scope: Ramayana, Mahabharata, Indian historical events and
**forgotten / lesser-known stories** (side characters, regional legends, unsung historical figures).

## A. The anime look in Blender (3D that reads as 2D)

| Element | How in Blender |
|---|---|
| **Cel / toon shading** | EEVEE: Principled or Diffuse → **Shader to RGB** → **Color Ramp (Constant)**, 2–3 bands (light, shadow, deep shadow); shadow colour tinted (purple/blue), not grey |
| **Outlines** | Inverted-hull outline (Solidify modifier, flip normals, black backface-culled material) on characters + **Grease Pencil Line Art** modifier for scene and crease lines; line weight thicker on the silhouette |
| **Anime faces** | Big expressive eyes as textures or stickers (the same sticker system as `05`: eyes, brows, mouths, blush, sweat drops, anger marks); nose as a small line; **face normals edited/transferred from a sphere** so shading on the face stays clean |
| **Hair** | Chunky sharp hair cards/shells with a specular "angel ring" highlight texture |
| **Animation timing** | Character animation **on twos** (holds of 2 frames = 12 fps feel) while the camera stays at 24 fps (Stepped Interpolation F-curve modifier); keep fast smooth moves for camera and effects |
| **Anime techniques** | smear frames, speed lines (background planes or Grease Pencil), **impact frames** (1–2 inverted/black-white frames on a hit), dramatic close-up eye shots, wind on hair and clothes, held "pose" frames for heroic moments |
| **Backgrounds** | painted-look matte backgrounds (textured planes / 2.5D layered cards with parallax) + simple 3D sets for camera moves; sky gradients, god rays, petals, embers |
| **Effects** | Grease Pencil or emissive mesh FX: divine weapons glowing, arrows with light trails, energy auras, fire; bloom-like glow (emission + Glare in the compositor) |
| **Compositing** | slight colour grade, glow, vignette, a subtle paper/grain texture, chromatic edge on action |
| **Characters (source)** | **VRoid Studio** (free anime character maker, exports VRM → Blender with the VRM add-on, already rigged with face blendshapes); commissioned or custom models; Mixamo/Rokoko for body motion retargeting |

Test the look on **one character + one set + one shot** first, show the owner, then lock it in a
"style sheet" (ramp colours, outline width, palette) that every episode reuses.

Render cost: toon shading is cheap; Line Art and outlines add time. Measure s/frame on the test shot (`08` §4).

## B. Story accuracy and respect
- Research every episode (texts, translations, historians); keep `sources.md`. Mark legend vs recorded history.
- Forgotten stories: say where the story comes from (which text, which region) and note any versions that differ.
- Revered figures: dignified portrayal, no slapstick; ask the owner about depictions.

The owner plans long-form 16:9 story videos as well as Shorts. Same pipeline, scaled up with
**chapters**, and treated with respect for the source material.

## 1. Format

| Item | Value |
|---|---|
| Aspect | 16:9, 1920×1080, 24 fps |
| Length | 5–20 min per episode |
| Unit of work | **Chapter** (1–3 min, 1,440–4,320 frames): own script section, own `.blend` scene or frame range, own render folder, own review |
| Voice | Narrator (calm, warm, storyteller) + character voices for dialogue |
| Captions | Lower third, 1–2 lines; optional bilingual (English + Hindi/Telugu) |
| Music | Indian classical/devotional palette: tanpura drone, bansuri, sitar, mridangam/tabla, temple bells, choir for epic moments |
| Shorts spin-off | Cut 9:16 clips from the strongest moments (re-render with portrait cameras; don't just crop) |

## 2. Story development

1. **Choose the episode scope**: one *kanda*/*parva* event (e.g. "Hanuman's leap to Lanka", "The
   game of dice"). One episode = one clear arc.
2. **Research from reliable sources** (Valmiki Ramayana, Vyasa's Mahabharata translations, e.g.
   standard published translations). Note the version followed; regional versions differ.
   Keep a `sources.md` per episode.
3. **Respectful portrayal:** deities and revered figures are not comedic props; no slapstick on
   divine characters; consult the owner for depictions (e.g. Hanuman's form, Krishna's colour).
4. Beat sheet per chapter: setup → rising tension → turn → resolution or cliffhanger.
5. Narration script with line IDs per chapter (`C01_L001`…), character dialogue lines, Sanskrit
   terms with pronunciation notes.

## 3. Characters (many)

- **Character sheet per character** (`templates/07-character-sheet.md`): model file, rig, height,
  hips height, bone names, face stickers, palette, signature props (bow, mace, crown, flute), voice
  ID and settings, signature poses (blessing hand/abhaya mudra, archery stance, folded hands/namaste).
- Each character gets its own `ROOT/FEET` hierarchy and `state_<name>(f)` function; the builder
  loops over characters.
- Reuse walk cycles via retargeting; build a shared pose library (`POSES`) per rig type.
- Crowds (armies, courts): instanced low-poly duplicates with offset walk frames; keep far ones as
  billboards or very low poly.

## 4. Worlds and props

- Environments: forest ashram, Ayodhya palace, Lanka, Kurukshetra battlefield, river ghats, ocean.
  Build modular kits (pillars, arches, steps, trees) and instance them.
- Props flow as in `02` §3: chariot (vehicle rules in `03` §8: find the front axis, seat ray-cast),
  bows/arrows (arrow = a fast prop on a Hermite path + light trail), divine weapons (emission +
  bloom), lamps (diya: point light + flame emission).
- Materials palette: saffron, gold, deep red, peacock blue, sandstone (`02` §4).
- Divine effects: halo (emissive ring parented to the head), glow pulses (keyed emission), particle
  petals or sparks, god rays (EEVEE volumetrics: use sparingly, they're expensive).

## 5. Voices for long-form

- Narrator: a calm deep storyteller voice (stability 0.5–0.65, style 0.2–0.35). Generate per paragraph
  with `previous_text`/`next_text`.
- Characters: distinct stock voices per character; keep a voice map in the character sheets.
- Languages: `eleven_multilingual_v2` for Hindi/Telugu; Sanskrit shlokas: test pronunciation,
  respell phonetically if needed, or have the owner record them.
- Whisper alignment per chapter (`language=` set to the right code; `medium` model for
  non-English if `small` is inaccurate, but heavier: run with Blender closed).

## 6. Pipeline per chapter

```
Script chapter ⛔ → camera plan chapter ⛔ → build chapter → voice → align → SFX/music
→ captions → preview chapter → QA → owner review ⛔ → (next chapter)
→ all chapters approved → final render per chapter ⛔ → join → master loudness → final QA
```

- Keep the pieces at a consistent quality: same lighting rig template, same caption style, same loudness targets.
- Title card + chapter cards (Pillow over a blurred frame, or 3D text in the scene).
- End screen: subscribe/follow call to action, next-episode teaser.

## 7. Render budget

10 min ≈ 14,400 frames. Final at ~0.6 s/frame ≈ 2.4 h + cool-downs ≈ 3–4 h. Always chapter by
chapter, on AC power, with Blender closed, one job at a time.
