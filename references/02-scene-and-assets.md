# 02 · Scene, assets, new props and new materials

## 1. Project folder layout (copy for every new video)

```
D:\<project>\
├── Assets\        Characters\ Environments\ Props\ Materials\ Textures\ Imported\
├── Scenes\        <source>.blend (untouched) · <Ep>_Animation.blend (builder output) · *_backup.blend
├── Scripts\       build_<ep>.py + pipeline scripts (copied from skill/scripts) + *_vN_backup.py
├── Audio\         vo\ (mp3 + wav16k\ + durations.json + vo_schedule.json + captions.json + events.json)
│                  sfx\ (sfx_schedule.json) · music\ (music_schedule.json)
├── Captions\      540x960\ · 1080x1920\  (or 960x540 / 1920x1080 for long-form)
├── References\    script .md, audio cue sheet .md, camera_plan\, concept images
├── Renders\       <ep>_preview_vN\ frames · <ep>_final_vN\ frames · *.mp4 · logs
└── Backups\
```

Ep01 lives in `D:\new_2_video`. The original models are in `D:\new` (never edited).

## 2. Scene preparation (P3)

1. **Copy, don't edit.** `D:\new` → `D:\new_2_video`. Work only in the copy.
2. **Inspect.** List every object: type, polygon count, materials, modifiers, collections.
   - Script pattern: loop over `bpy.data.objects`, `len(o.data.polygons)` for meshes, after
     modifiers via `o.evaluated_get(depsgraph)`.
3. **Polygon budget** (laptop, EEVEE):
   - Hero character: keep the original quality. The owner wants the real models, not proxies.
   - Background props: ≤ 1,000–5,000 faces each.
   - Terrain: decimate, but **protect the walking/acting area** (vertex group or distance mask)
     so feet still meet the ground correctly.
   - Duplicate sets that are never seen: delete (Ep01 removed `Campsite_02` and `_03`, about 31k faces each).
4. **Lights.** Delete lights that light nothing on camera (Ep01 deleted 6). Each light costs EEVEE time.
5. **Camera culling** (big win): after the cameras exist, keep grass/scatter only where some
   shot camera looks. Sample every 3rd frame, `world_to_camera_view`, keep vertices inside
   −0.2…1.2 of the frame within 70 m, and set the rest of the `grass` vertex-group weight to 0.
   (`build_ep01.py` §8.)
6. Show the owner (rule 6) before animating.

## 3. NEW PROPS: the flow

Use this whenever a video needs objects that don't exist yet: a signboard, a chariot, a bow,
a palace, a laptop with a face…

| Step | How | Ep01 example |
|---|---|---|
| 1. Decide the source | (a) build from primitives in the builder script, (b) import a model (glTF/FBX/OBJ from Tripo, Sketchfab CC-0, Poly Haven), (c) split an existing mesh | (a) signboard and ramp, (c) chair split from the studio mesh |
| 2. Build in code | Helpers `box(name, size, loc, mat)`, `text_obj(name, body, size, loc, rot, mat)`, `bmesh` for custom shapes | `EP_SignBoard`, `EP_SignFrame*`, posts, `EP_NO` letters, `EP_Ramp` |
| 3. Put it in the builder's collection | `link(o)` → `COL_Ep01`. The builder deletes and recreates this collection on every run, so props never duplicate | |
| 4. Place it on surfaces | `ground_z(x, y)` / `ray_top(obj, x, y)` ray casts; never guess heights | sign posts start at the roof height; the NO letters land on the ground |
| 5. Pivot for animation | Parent to an Empty at the hinge point (fall, open, spin) | `EP_ChairPivot` at the chair base; the NO letters' origin at the bottom edge (`align_y='BOTTOM'`) so they tip over the right way |
| 6. Show / hide | `hide_keys(o, [(start, end)])`: CONSTANT `hide_render` keys | the sign is visible 1249→end |
| 7. Animate | Keys or per-frame curves; physical motion = accelerate (t²), impact, small bounce | the NO fall: `90 + 88*(i/14)^2`, then 170→176→172→178 |
| 8. Attach to moving things | Parent to the vehicle/bone **at a frame when it is in its rest place**, keeping the world matrix | bike lights and exhaust created at frame 500 (parked), not frame 1 (flying) |
| 9. Check scale and front axis | Measure `dimensions`; find the model's real front (headlight, toes, face) | the bike's front is local **−X** → `BIKE_A0` |
| 10. Polygons | Keep new props low-poly; the builder logs the counts | |

**Splitting a prop from a merged mesh** (e.g. a chair inside the studio model): bmesh islands →
choose islands whose centre is within a radius of the prop → copy the mesh → delete the
non-matching faces in each copy. See `build_ep01.py` §5b.

**Text and signs:** a font curve with `extrude`, emissive material, a **backing board + frame**
so the letters don't float (owner request), and posts down to the supporting surface.

## 4. NEW MATERIALS: the flow

1. **Style first.** Low-poly world = flat, faceted, saturated colours, few or no textures.
   Keep every new material in the same palette. Sample existing materials' base colours first.
2. **Create in code** (re-runnable):
   ```python
   def emit_mat(name, rgb, strength):
       m = bpy.data.materials.get(name) or bpy.data.materials.new(name); m.use_nodes = True
       b = m.node_tree.nodes["Principled BSDF"]
       b.inputs["Base Color"].default_value = (*rgb, 1)
       b.inputs["Emission Color"].default_value = (*rgb, 1)
       b.inputs["Emission Strength"].default_value = strength
       return m
   ```
   Strength 0 = plain coloured material (wood board: `(0.09, 0.055, 0.035)`); > 0 = neon/glow.
3. **Animated materials:** key `inputs["Emission Strength"].default_value` (neon flicker on a
   word). Set the keys to CONSTANT for flicker, LINEAR for fades. Share one keyed material between
   parts that must blink together (text + frame).
4. **Textures (if needed):** load with `bpy.data.images.load`, use an Image Texture node →
   Base Color. Pack them, or keep them in `Assets/Textures`. Owner note: textures on the bike
   and trees "got messier"; prefer flat colours in low-poly scenes.
5. **Indian/mythological palettes** (for `11`): saffron `(1.0, 0.6, 0.2)`, deep red
   `(0.6, 0.05, 0.05)`, gold `(1.0, 0.77, 0.2)` with metallic 0.8 / roughness 0.35, peacock blue
   `(0.0, 0.35, 0.5)`, sandstone `(0.85, 0.7, 0.5)`.
6. EEVEE cost: emission is cheap; transparency, SSS, volumetrics and high-poly glass are expensive.
   Test one frame.

## 5. New environment checklist

- [ ] Source copied; originals untouched.
- [ ] Polygon audit done; budget met; walk area protected.
- [ ] Ground objects listed in `ground_z()`, so collisions work.
- [ ] Lights audited; one key, one fill (follows the camera), rims only where needed.
- [ ] World/sky and fog set; the moon/sun is an object you can animate if it is part of the story.
- [ ] Scale checked against the character (Tej ≈ 2.6 units tall; hips ≈ 1.12 above the feet).
- [ ] Particles (fire, smoke, embers) last the whole video (extend `frame_end`, scale `count`).
- [ ] Shown to the owner in Rendered view.
