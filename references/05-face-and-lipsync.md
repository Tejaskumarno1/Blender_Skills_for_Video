# 05 · Face, emotions and lip-sync ("stickers")

## 1. The face system (Ep01 character)

The character's face is made of **stickers** (flat image/mesh elements) switched by integer
custom properties. No blend shapes and no face bones. This suits low-poly and is very cheap to animate.

| Control object | Property | Range | Meaning |
|---|---|---|---|
| `Face_Control` | `eye_l`, `eye_r` | 0–12 | eye sticker index (open, closed, happy arcs, X, spiral, glitch…) |
| `Face_Control` | `brow_l`, `brow_r` | 0–5 | brow sticker |
| `Face_Control` | `fx_tears`, `fx_blush`, `fx_sweat`, `fx_anger`, `fx_exclaim`, `fx_question`, `fx_hearts`, `fx_sparkle`, `fx_zzz`, `fx_note` | 0/1 | extra effect stickers |
| `Mouth_Anchor` | `viseme` | 0–19 | mouth sticker (0 closed, 2 small, 3/4/5 talking, 13 wide open, 9 cry, 10–12 smiles, 14 angry, 16 wobbly, 18 sleepy) |

All keys are **CONSTANT** (stickers snap; they never blend).

## 2. Emotion library (`EMO`)

`name: (mouth, eye_l, eye_r, brow_l, brow_r, [fx])`, e.g.
`happy (1,1,1,2,2)`, `crying (9,6,6,5,5,[tears])`, `angry (14,5,5,4,4,[anger])`,
`surprised (13,4,4,2,2,[exclaim])`, `wink (12,2,10,2,2,[sparkle])`, `glitch (0,12,12,0,0)`,
`dizzy (16,9,9,5,5,[question])`, `vibes (5,2,2,2,2,[note,sparkle])`.

The emotion timeline is `FACE_TL = [(frame, emotion), ...]`. Add blinks (3-frame `blink`) every
2–4 s in calm parts. Change emotion **on the beat** that causes it (on the "NO" slam → angry).

A contact sheet of all emotions is at `D:\new_2_video\Scenes\Emotions_Contact_Sheet.png`.

## 3. Lip-sync from the voice (`scripts/voice_ep01.py`)

1. Read `vo_schedule.json` (clip → start frame, `on` camera or not).
2. Add each clip as a sound strip in the scene's video editor (so the `.blend` plays with sound).
3. For **on-camera** clips only: compute a loudness envelope per frame (window = sample rate / 24),
   normalised to the 90th percentile.
4. Map loudness → sticker: `< 0.12` → 0 (closed) · `< 0.35` → 2 (small) · `> 1.05` → 13 (wide) ·
   otherwise cycle `[3, 4, 3, 5, 3, 2, 4]` per syllable.
5. Hold every sticker **≥ 2 frames** (less looks like flicker).
6. Remove the old mouth keys inside the clip, insert the new ones, and restore the emotion mouth after the line.
7. Save the `.blend`.

Run after every builder rebuild (the builder resets faces):
```
blender -b Scenes\Ep01_Animation.blend -P Scripts\voice_ep01.py
```

## 4. Building stickers for a NEW character

- Planes with image textures (alpha) in front of the face, parented to the head bone; one plane
  per slot (eyes, brows, mouth, fx).
- Swap the image by a driver from the integer property (image sequence offset, or a Mix node
  chain), or by toggling the visibility of one plane per sticker.
- Minimum mouth set for lip-sync: closed, small, mid-A, mid-O, mid-E, wide. Minimum eyes: open,
  closed, happy arc, angry, surprised.
- Render an emotion contact sheet and get approval before animating.
- For mythological characters (`11`), add: serene/divine (soft closed-eye smile), fierce
  (battle), sorrow, prayer (closed eyes).

## 5. Re-using the Tej sticker face in a NEW scene, and giving teammates mouths (Ep04 v4)

Owner rule: **use the lip stickers we already made.** The Ep05 Tej source (`Ep05_TejSource.blend`) holds the whole system (mouth visemes 0-19, eyes 1-12, brows 1-6, fx),
driven by custom properties on `Face_Control` and `Mouth_Anchor`. To put it on the same Tej in another file (`scripts/ep04_pipeline/faces_ep04.py`):
1. In the SOURCE file save each top-level face object's matrix **relative to the head bone** (`P.inverted() @ obj.matrix_world`, `P = arm.matrix_world @ pose_bone.matrix`) into `face_rel.json`.
2. In the target: `bpy.data.libraries.load(src, link=False)` the objects named `A_*, Brow_*, Eye_*, Mouth_*, FX_*, Face_Control` (the drivers come along and stay linked to the appended anchors);
   re-parent the top-level ones to the target armature's head bone: set parent/parent_type='BONE'/parent_bone, `matrix_basis = identity`, read the parent matrix `P`, then `matrix_parent_inverse = P.inverted() @ desired_world`.
3. Check first that the two rigs match (same bone `head_local`, same vertex count): Ep04 and Ep05 Tej were identical.
4. **Teammates** (no stickers of their own): clone the Tej `Mouth_*` meshes under a new anchor on each head; place the anchor by ray-casting from the front to the face at the same height fraction
   and width fraction as Tej's mouth, scale by head-width ratio (armature-local widths), add drivers that read the anchor's own `viseme`. **Closed mouth = viseme -1 (no sticker)** so the painted mouth shows.
5. Lip-sync: loudness per frame (aud, window = rate/24, normalised to the 90th percentile) -> `<0.12` closed, `<0.35` small (2), otherwise cycle `[3,4,3,5,3,2,4]` per syllable, hold >= 2 frames, CONSTANT keys.
6. Blinks (3 frames, eye value 2) every 2-4 s on open-eye beats; per-beat emotion table (eye, brow, fx, silent mouth): determined = eyes 5 + brows 4, shock = eyes 4 + brows 2 + exclaim, sad = eyes 3 + brows 3 (+ sweat), happy = eyes 1 + brows 2.
