# 04 · Cameras and lighting

## 1. Camera plan (P2)

Before animating, make a table: shot ID, frames, camera path (start → end positions), lens (mm),
aim target, move type, purpose, energy. Then render a still from each planned camera
(`References/camera_plan/`) and get approval.

Move vocabulary used in Ep01:

| Move | How in code | Ep01 shot |
|---|---|---|
| Establishing / drone fly-through | location keys far apart, BEZIER, high Z | S01 opening, S08b flight |
| Slow push-in | 2 keys close together, lens 30→34 | S05a laptop |
| Orbit / arc | `arc(center, p0, p1, n, z0, z1)` generates key points around a centre | S04a, S07b |
| Tracking | camera keys follow the hero path, aim = `HERO_AIM` (parented to Spine2) | S03, S06a |
| Dolly zoom (vertigo) | camera moves back while the lens goes 22→40 mm, aim fixed | S04c moon |
| Rack focus | `dof.focus_distance` keys, f/2.8 | S06b |
| Static locked-off | 1 key, CONSTANT | S07a chair spins |
| Handheld feel | NOISE modifier on location curves, restricted frame range, blend in/out | S06a (0.03), S09 (0.025) |
| Impact shake | short NOISE burst 0.1–0.3 for 6–8 f | landing, stomp, ramp |

## 1b. NOT JUST TEJ signature camera moves ("Tej Cam")

Most shots use the standard vocabulary above. **These five moves are the channel's own.** Use 2–3
of them in every video, always for the same purpose, so viewers recognise them.
Don't reuse them for other purposes, or they stop meaning anything.

| Signature | When (always the same job) | How it moves | Build in Blender |
|---|---|---|---|
| **1. Fail Freeze** | the moment Tej fails | everything freezes; the camera keeps drifting slowly (8–12 f) around the frozen pose with a slight Dutch tilt (5°); a red ✗ outline pops in | stop the hero bake (hold one frame), camera keeps a slow arc + roll key; red outline = a duplicate silhouette mesh with an emissive red material |
| **2. Flatten** | the moment of a **fix** / tip | the camera dolly-zooms out to near-**orthographic** (lens 24 → 120 mm while backing away), lining up a clean symmetrical "diagram" side view; the tip card pops in; then it eases back to perspective | dolly zoom (`04` §1) ending in an orthographic switch for the hold (`type = 'ORTHO'` keyed on a cut frame), or lens 150 mm from far away |
| **3. Smoke Portal** | entering or leaving a **story** (book, history, mythology, news flashback) | the camera pushes into the campfire smoke (or dust, clouds, water for mythology), the frame fills with smoke, and it comes out inside the story set | a camera path through a volumetric/particle smoke emitter, with a cut hidden at the densest smoke frame; reverse to come back |
| **4. Day Orbit** | the opening of every **daily log** | a low-angle 180° orbit around Tej, with the 3D "DAY N" text passing in the foreground, ending on a push-in to his face | orbit rig (empty at Tej + camera child), 3D text object between the camera and Tej, lens 24 → 30 |
| **5. Learning Lift** | the **ending** / CTA | from Tej's face the camera rises and tilts up to reveal the neon sign/billboard, with a slight handheld drift; Tej small in the frame, his sign big | crane rig (base → arm → camera), aim empty moves from the face to the sign, NOISE 0.02 |

Rules: at most one Fail Freeze per mistake, one Flatten per tip, one Smoke Portal in and out per story, a Day Orbit only
on daily logs, and every video ends with a Learning Lift. Record which signatures each video uses in its
director's breakdown.

## 2. Implementation (one camera per shot)

```python
SH = [(id, start_frame, [(f, (x,y,z), interp)], aim, [(f, lens_mm, interp)], [(a, b, amp, scale)], dof), ...]
```
- Each shot = its own camera `SHOT_<id>`, bound to a timeline marker (`marker.camera = cam`).
  Blender switches cameras at markers: these are the cuts.
- Aim with a `TRACK_TO` constraint (−Z, up Y) at `HERO_AIM`, `BIKE_AIM` or an `AIM_<id>` empty
  with its own keys.
- Lens keys: after inserting them, change interpolation **only** on curves where
  `data_path == "lens"` (`10` #1).
- A hold (CONSTANT) followed by movement makes a visible snap. Use LINEAR/BEZIER into the next move
  (`10` #2).

## 3. Single long take (owner default)

- One camera, one continuous path through all beats; the hero keeps walking between beats.
- Build it as a spline path (Follow Path constraint) or dense location keys; vary the speed with
  `smooth()` ramps instead of cutting.
- "Hidden cuts" (whip pan, passing behind a foreground object, a flash) only when the owner allows.
- If cuts **are** allowed: cut on action or on a music beat (every 12 f at 120 BPM), and keep
  screen direction.

## 4. Motion blur and cuts

- Shutter 0.2–0.3 on fast moments only. **Shutter 0 from 2 frames before a cut**, otherwise the
  blur smears into the next shot's teleport.
- Baked curves LINEAR, so nothing overshoots at a cut.

## 5. Lighting rules

| Light | Purpose | Ep01 |
|---|---|---|
| Key (fire, sun, moon) | motivated by the world | `Fire_Camp_Main` 2200 W orange, `Moon_Light` |
| **Character fill** | a point light placed every frame between the active camera and the face (distance `min(1.6*scale, dist/2)`, +0.4 up), no shadows, cutoff 4 m | `EP_FillLight`: keeps the face readable in every shot |
| Rim | separates the subject from a dark background | `EP_BikeRim` spot during the bike shots |
| Practicals | screen glow, lantern, headlight, neon | keyed energy and colour |
| Events | flashes on beats | red flash on "NO!" (262), party colours during the phonk drop (every 6 f), flicker for the laptop dying |

- Light events go in an `events` list → `light_keys(name, …)`, CONSTANT steps, LINEAR only for fades.
- The opening silhouette: the fill light is at 0 until the first close shot.
- Night scenes: keep the moon light low (5–9) and let practicals carry the mood.

## 6. Composition for 9:16

- Faces in the upper third, **but under the caption band** (13–30 % H) and above the platform UI
  at the bottom (~20 % of the height is covered by the like/comment buttons on Reels/Shorts).
- Lens 22–30 mm for action, 35–45 mm for portraits and the ending.
- 16:9 long-form: classic thirds, 35–50 mm for dialogue, wide 18–24 mm for establishing shots.

## Making it cinematic (Ep04 v4: what actually changed the look)

Owner feedback: "it doesn't look cinematic, there is no motion blur". The fixes, in order of impact (all in `scripts/ep04_pipeline/build_ep04_v4.py`, section CINEMATOGRAPHY):
1. **Motion blur ON** (`render.use_motion_blur`, shutter 0.4 on holds, 0.5 on action, up to 0.75 on whips; shutter is keyed per beat, CONSTANT). `render_preview.py` must not force it off (`PV_MB=1`).
2. **Longer lenses, camera pulled back**: standard lens x1.45 (28-75 mm), the camera moves back along the view line so the framing stays; clamp the camera inside the room (`BOUNDS`) and clear it of real obstacles with `scene.ray_cast`. **Lock the approved hook camera (beat 1).** Beats that look UP at something high keep their lens.
3. **Depth of field**: `dof.use_dof`, `focus_object = AIM`, f-stop keyed per beat from the lens (50 mm+: f/1.8, 40: 2.4, 30: 3.5, wide: 6.5).
4. **Arcing parallax moves** instead of straight push-ins: end waypoint = orbit +-9 deg around the aim + a small push; alternate the direction every beat.
5. **Handheld rig**: camera and aim hang under two shake empties with per-frame smooth noise (calm 0.006-0.02 units, action 0.05), plus an impact spike (BANG, fall, tape tear) with exponential decay.
6. **Key + rim lights that follow the camera** (warm area key from camera-left, cool rim behind the subject), energy and colour keyed per beat from the energy map: peaks warm and bright, the LOWEST point dim and cool, dusk beats orange.
7. **Post grade** (`post_cine_ep04_v4.py`, numpy + cv2, runs on the PNGs): gentle S-curve, cool shadows / warm highlights, per-beat saturation, bloom **only from true highlights** (threshold lum 0.86), vignette, fine grain. Too-low bloom threshold washed the whole office to white.
8. **On-screen cards** (banners, step cards) are drawn in the same post pass with an ease-out-back pop and fade, inside the safe area (top 14 %, bottom 20 % free).
9. **Sound design from local synthesis** (`make_sfx_ep04_v4.py`, no credits): room tone (ducked at the lowest point), whooshes on the whips, impacts, footsteps from the run phase, pings per loop word, lock click, neon buzz. Events come from `sfx_events.json` written by the builder. Music still needs the owner's go.
Cost: motion blur + DOF took the preview from 0.6 to about 0.8 s/frame at 540x960, 8 samples.

## Lighting and style rules learned in Ep04 v4b
- **Headlight:** an area light parented to the camera (pointing along its -Z) keeps faces readable. Scale its energy (and the key) with the camera-subject distance squared (`clamp((dist/9)^2, 0.1, 1)`), otherwise close-ups bleach to pale peach. Keep the exposure bump small (+0.2).
- **Match the world to the characters.** Characters are warm, saturated, matte "vinyl toys"; the office was a cool grey-blue with black gear, which read as two different films. Re-tint every environment material to a warm toy palette (walls warm peach, floor warm wood, carpet teal, lift the blacks to charcoal, roughness >= 0.55), leave textured character materials alone. Do it in the builder (`WARM` dict + a generic HSV rule) so it applies to the animation file, not the shared office.
- **Never let a hurried walk happen on screen.** If the time between two set-ups is shorter than ~85 % of the walk, snap during the whip instead of walking (a character walking out of a shot is a bug).
- **Teammates arriving:** enter from the frame edges (two from each side), arrive late in the beat so the walk is ON screen, and give that beat enough frames (84, not 54).
