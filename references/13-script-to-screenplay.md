# 13 · From script to screenplay: the director's breakdown

When the owner hands over a script (or only an idea of how the story should go), **I am the
director**. I analyse it and plan everything: screenplay, cast, character placement, camera
moves, camera rigs, character animation, facial performance, lighting, sound cues. Then I present
it as one **Director's Breakdown** (`templates/08-directors-breakdown.md`) for approval, before
anything is built.

## 0. Three input modes

| Mode | Owner gives | I produce |
|---|---|---|
| **A. Full script** | dialogue/narration and scenes | breakdown: cast, blocking, cameras, animation, faces, light, sound |
| **B. Story direction** | "how it should go": outline, beats, feeling, a mythology episode name | first the **screenplay** (scenes, action, dialogue, line IDs) ⛔ approval → then the breakdown |
| **C. Reference video** | a video to recreate in our style | analysis (`09` §4) → screenplay → breakdown |

Always end with: *"Here is what I understood + the plan"*, then wait ⛔ (SKILL rule 1).

## 1. Analysis procedure (do these in order)

### Step 1: Read and tag the script
Go line by line and tag each one:
- **Beat type:** hook · setup · reveal · conflict · action · comedy · emotional · calm/transition · climax · resolution · call to action.
- **Emotion** of each speaker (and of the listener: reactions matter).
- **Implied actions** (things the script implies without saying: "he finally reaches the river" = walk + arrival + look).
- **Anchor words** that must hit a visual beat (become `events.json` anchors).
- **Energy** 1–5 → the energy map (`01` §4).

### Step 2: Story analysis
- Theme in one sentence; the protagonist's want and obstacle; the turn.
- Emotional curve (graph), plus where the **peaks and breaths** are.
- What the viewer must understand at each moment (clarity check). Every beat needs one clear image.

### Step 3: Cast breakdown (which characters do we need?)
Find **named, implied and background** characters:

| Tier | Meaning | Needs |
|---|---|---|
| Hero | drives the story, most screen time | full rig, face stickers, lip-sync, pose library, voice |
| Supporting | speaks or acts in key beats | rig, face (at least emotions), voice if speaking |
| Featured extra | visible, reacts, no lines | simple rig or posed, 2–3 expressions |
| Crowd / background | army, court, villagers, animals | instanced low-poly, offset walk cycles, no face animation |
| Off-screen / voice only | narrator, a voice from the sky | voice only |

For each character, list: name · tier · scenes · screen time (s) · speaks? · model (exists / import /
build) · rig needed · face needed · voice (name/ID) · signature props · palette.
**Tell the owner which characters are missing** and propose how to get each one: reuse and
recolour, import (Tripo, Mixamo, CC-0), or build.

Ask *"who must be present?"* for each scene. E.g. "Rama addresses the court" implies: Rama,
Dasharatha on the throne, ministers, guards at the doors, courtiers as a crowd.

### Step 4: Locations and props
- Each location: exists / modify / build; time of day; mood; polygon budget.
- Props per scene, using the props flow in `02` §3. Materials: `02` §4.

### Step 5: Screenplay
Write it in standard form, with frames:
```
SC 03 — EXT. ASHOK VATIKA — NIGHT                        f 1441–2880 (60 s)
Moonlight through the ashoka tree. SITA sits beneath it, head lowered.
HANUMAN (small, hidden in the branches) watches.
                         HANUMAN (V.O., whisper)          [C03_L004, on=false]
            She is here...
```
Every dialogue line gets an ID, a speaker, whether they're on camera, a delivery note, and its anchor word.

## 2. Blocking: character placement

Plan positions **before** cameras. Cameras follow blocking, never the other way round.

1. **Floor plan per scene** (top-down): a grid in metres, the set's main objects, and marks
   `A1, A2…` for each character position, with arrows for movement paths. Produce it as an ASCII
   diagram in the breakdown and, once the set exists, as a top-down render
   (orthographic camera at the scene centre, marks as coloured empties).
   ```
        N ↑          [throne]
                       D (Dasharatha)  A1
        G1 ▪                                   ▪ G2   (guards)
                  R (Rama) A2 → A3
        c c c c   (courtiers crowd, arc)   c c c c
                          CAM ◎ (S01 start)
   ```
2. **Line of action (180° rule):** draw the axis between the two characters who talk; keep every
   camera on one side unless a move visibly crosses it.
3. **Depth staging:** foreground (framing elements, blurred), mid-ground (the speaker),
   background (context, crowd). Low-poly worlds look richer with layers.
4. **Hierarchy and meaning:** the important or powerful character is higher, central or
   backlit. Divine characters are elevated or glowing, and never placed lower than mortals in a
   reverent scene. Opponents are on opposite sides of the frame.
5. **Eyelines:** characters look at each other's head/aim empty (`Track To` on the head bone,
   or a head `rot` pose).
6. **Spacing:** intimate < 1.5 m · personal 1.5–3 m · formal/confrontation 3–6 m · epic > 10 m.
7. **Collisions:** every mark gets `ground_z`, and every seat/vehicle gets a `ray_top` (`03` §7).
8. **9:16 vs 16:9:** vertical frames stack characters in depth or height (one in front of the
   other); horizontal frames place them side by side.

## 3. Camera decisions: rules I apply

### Shot choice by beat
| Beat | Shot size | Angle | Move | Lens |
|---|---|---|---|---|
| Hook / establishing | extreme wide → wide | high / drone | fly-through, crane down | 18–24 mm |
| Introduction | medium → medium close-up | eye level | slow push-in | 30–35 mm |
| Dialogue | over-the-shoulder / singles | eye level | static or very slow drift | 35–50 mm |
| Reveal | from close on the reaction → wide on the reveal | — | pull-back or orbit | 24 → 18 mm |
| Power / villain / divine | medium-wide | **low angle** | slow push-in or rise | 24–28 mm |
| Vulnerable / sad | close-up / wide-alone | **high angle** | slow pull-out or static | 50 mm+ |
| Comedy | static, wider, reaction close-up | eye level | locked-off; quick push on the punchline | 28–35 mm |
| Action | medium, close-ups of impacts | dynamic | tracking, orbit, shake on impact | 22–28 mm |
| Shock / realisation | — | — | **dolly zoom** | 22 → 40 mm |
| Calm / transition | wide | eye/high | slow lateral dolly | 30–45 mm |
| Climax | wide + hero close-up | low | big arc / crane, motion blur | 18–28 mm |
| Call to action / ending | medium → wide | eye level → rising | pull-back + rise | 45 → 26 mm |

### Rules
- **Every move is motivated:** follow a character, reveal information, or show emotion. No move without a reason.
- **Default: a single long take** (owner's rule): plan one camera route through the blocking
  marks; change shot size by moving the camera, not by cutting.
- If cuts are allowed: cut on action, on a music beat (12 f at 120 BPM) or on a look; keep the 180° axis.
- Faces stay outside the caption band and the platform UI (`04` §6).
- Give important lines a close-up or push-in; reactions get their own moment.

## 4. Camera rigs in Blender (choose per shot)

| Rig | Build | Use for |
|---|---|---|
| **Aim rig** (Ep01 default) | Camera + `TRACK_TO` (−Z, up Y) → aim empty (keyed, or parented to a bone like `Spine2`/`Head`) | almost everything |
| **Path rig** | Bézier curve + `FOLLOW_PATH` (use the curve's `eval_time` or `offset_factor` keys) + aim empty | single long takes, smooth fly-throughs |
| **Dolly/crane rig** | empties `CAM_BASE` (track position) → `CAM_ARM` (height, rotation) → camera; key each level separately | crane up/down, boom moves, clean dolly |
| **Orbit rig** | empty at the subject → camera child at radius r; key the empty's Z rotation (or use `arc()` keys) | orbits, reveals, the 360° chair shot |
| **Follow rig** | `COPY_LOCATION` from the character's root with offset + `influence` keys, damped by baking with smoothing | tracking a walking character |
| **Handheld** | NOISE modifier on location (strength 0.02–0.05, scale 20–25) on a frame range | documentary feel, endings |
| **Impact shake** | short NOISE burst 0.1–0.3, 6–8 f, blend in/out | landings, stomps, hits |
| **Focus rig** | `dof.focus_object` = aim empty, or keyed `focus_distance`, f/2.8 | rack focus, isolating a subject |
| **Dolly zoom** | camera moves back along the view line while the lens increases, so the subject stays the same size | shock / vertigo |

Implementation: `SH` list in the builder (`04` §2). Path, crane and orbit rigs are added as extra
helper functions with the same pattern. Lens interpolation is always filtered to `"lens"` (`10` #1).

## 5. Character animation plan

For each beat, write down what each character does and which system makes it:

| Need | System (see `03`) |
|---|---|
| walk / run between marks | sample the walk cycle, `mode="natural"` or a resampled `wf`, path from mark to mark |
| stand, turn, look | `place` + yaw lerp + head pose |
| gesture | `POSES` + `POSE_TL` (new pose specs written as `dir`/`palm`/`rot`) |
| sit, ride, stand on something | collision ray-casts, `HERO_FEET` offsets |
| jump, flip, fall | one continuous arc, squash and stretch |
| object interaction (bow, mace, chariot reins) | parent the prop to a hand bone at a rest frame; `hands_fwd`-style poses |
| crowds | instanced characters, offset walk frames, simple idle sway |

List the **new poses** needed (e.g. archery draw, namaste, blessing hand, kneel, bow down) and
check them in still frames before animating.

## 6. Facial performance plan

- Per line, the speaker's emotion **and** the listener's reaction (`EMO` names from `05`).
- An emotion arc per character across the episode (graph).
- Lip-sync on for on-camera speakers; off for voice-over and narration.
- Blinks every 2–4 s in calm parts; no blinks in shock beats; a wink or sparkle on the payoff.
- Eyelines: who looks at whom, per beat.
- Missing expressions → new stickers to build (`05` §4).

## 7. Lighting, sound and on-screen text per scene

- Lighting: key/fill/rim plan per scene, practicals, and light events on beats (`04` §5).
- Sound: link each beat to music sections and SFX in the cue sheet (`06`).
- On-screen text: signs, titles, captions position.

## 8. Feasibility and cost (always include)

- Frames, estimated render time (`08` §4), new assets to build, new poses, risky shots.
- Simplifications offered (e.g. "the army as 40 instanced low-poly soldiers instead of 400").
- Open questions for the owner (portrayal, language, missing characters).

## 9. Deliverable and approval

`References/<Ep>_DIRECTORS_BREAKDOWN.md` (from `templates/08-directors-breakdown.md`) +
floor-plan images + previs stills from planned cameras (`References/camera_plan/`).
⛔ Owner approves → then P3 build. Changes later go into the feedback log.

## 10. Worked mini-example (mode B, mythology)

Owner: *"Hanuman finds Sita in Ashok Vatika, emotional, 60 s Short."*

- **Cast found:** Hanuman (hero, small form, hidden in a tree), Sita (supporting, seated,
  sorrowful), rakshasi guards (featured extras, 3–4, asleep or patrolling), Ravana (optional,
  off-screen voice or omitted for 60 s), narrator (voice only). Missing models: all four,
  so propose builds (low-poly) and ask about portrayal.
- **Location:** a garden at night, a large ashoka tree, moonlight, lamps. Props: Rama's ring
  (signet ring, emissive glint), leaves.
- **Blocking:** Sita at A1 under the tree; Hanuman at A2 in the branches 3 m above, behind her;
  guards at G1–G3 in an arc 6–8 m away; the line of action runs between Hanuman and Sita (vertical stacking suits 9:16).
- **Camera (single take):** a wide crane down through the leaves (path rig) → high angle on
  Sita (vulnerable) → rise to Hanuman (low angle from Sita's eyeline) → slow orbit as he drops the
  ring → close push-in on the ring and her reaction (rack focus) → pull-back wide to a
  warm moonlit ending.
- **Faces:** Sita sorrow → disbelief → tearful hope; Hanuman reverent and gentle (serene smile, folded hands).
- **New poses:** sitting with head bowed, folded hands (namaste), offering the ring, crouching on a branch.
