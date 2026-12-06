# 03 · Character animation: walk, poses, jumps, collisions

All code patterns are taken from `scripts/build_ep01_reference.py` (the full Ep01 builder).

## 1. Rig assumptions

- Mixamo-style armature (`mixamorig:Hips`, `Spine2`, `RightArm`, `RightForeArm`, `RightHand`,
  `RightHandThumb1`, `Head`, `HeadTop_End`, `LeftFoot`, `LeftToeBase`…), quaternion rotations.
- Legs use IK targets (`IK_L`, `IK_R` objects) with their own walk actions.
- A walk-cycle action exists. The builder **samples** it instead of hand-keying steps.
- A new character? First run an inspection script: bone names, rotation modes, actions,
  constraints, height, hips height, toe direction. Write them into the character sheet
  (`templates/07-character-sheet.md`).

## 2. Blender 5 layered actions (must know)

Blender 5 actions have layers → strips → channelbags → fcurves, plus **slots**.

```python
def fcurves_of(action):
    return [fc for L in action.layers for st in L.strips for cb in st.channelbags for fc in cb.fcurves]

def new_action_for(obj, name):
    act = bpy.data.actions.new(name)
    slot = act.slots.new(id_type='OBJECT', name=obj.name)
    obj.animation_data_create(); obj.animation_data.action = act; obj.animation_data.action_slot = slot
    return act, anim_utils.action_ensure_channelbag_for_slot(act, slot)
```

⚠ **Object data (camera lens, light energy) can share the object's action.** When you change
interpolation "for the lens", filter by `fc.data_path == "lens"`. Otherwise you also change the
camera *location* curves. This caused the camera-jump bug (`10` #1).

Fast curve writing: `fc.keyframe_points.add(n)` + `foreach_set("co", flat)`. One key per frame for 1,440 frames is instant.

## 3. Hierarchy for full control

```
HERO_ROOT (Empty, baked matrix per frame)
├── Hero_Armature        (walk + poses baked per frame)
└── HERO_FEET (Empty)    (offset for sitting / riding)
    ├── IK_L
    └── IK_R
```

Moving `HERO_ROOT` moves the whole character, feet included. `HERO_FEET` lets the legs reach
forward (sit, ride) without breaking the walk data.

## 4. Per-frame state → root matrix

```python
S = dict(wf=1, mode="place", pos=(x, y), yaw=None, lift=0.0, scale=(1,1,1), flip=0.0, feet=(0,0))
```
- `wf`: the walk-cycle frame to show (held pose = 1; walking = it advances).
- `mode`: `natural` (walk as authored), `place` (put the walk pose at a place), `bike` (attached to the vehicle).
- Root matrix = `T(target) @ Rz(yaw - base_yaw) @ Scale @ T(-P_wf)`, where `P_wf` is the walk's own
  location at that walk frame and `target.z = ground_z(x, y) + foot_offset + lift`.
- **Flip:** rotate the whole matrix about the character's *right* axis through a centre ~1.6 m
  above the feet.
- **Squash and stretch:** a scale tuple, e.g. (1.15, 1.15, 0.82) crouch → (0.9, 0.9, 1.15) take-off → land (1.2, 1.2, 0.78) → 1.
- Bake every frame, set **LINEAR**, keep the quaternion sign continuous (`if prev.dot(q) < 0: q = -q`).

## 5. Poses (arms, hands, head)

Poses are computed **in the character's own frame** (fwd/right/up from the toes), so they work
whichever way the character faces:

| Spec | Meaning | Example |
|---|---|---|
| `("dir", (f, r, u))` | point the bone's Y axis along fwd·f + right·r + up·u | `RightArm: ("dir", (0.25, 0.95, 0))`: arm out to the side |
| `("palm", (f, r, u))` | like `dir`, then **twist around the finger axis** (search 0–360° in 10° steps) until the thumb points to the body centre → palm faces forward | wave hand: `("palm", (0.15, 0.35, 1.0))` |
| `("rot", axis, deg)` | rotate about fwd/right/up | `Head: ("rot", "right", 25)` = look up |

The pose timeline is `POSE_TL = [(pose, start, end, ramp), ...]`, blended with `smooth()` ramps and
slerped into the walk quaternions. **Wave** = slerp between `wave_a` and `wave_b` with a sine
(period 8 frames).

Ep01 pose library: `wave_a/b`, `point`, `arms_out`, `hands_fwd` (handlebars / typing), `gesture`,
`hand_seat`, `head_up`, `head_tilt`, `head_right`. Add new poses to `POSES` and check them in a
still frame.

## 6. Smooth motion rules (owner feedback)

- **One continuous arc for jumps and flips.** Position = `smooth(u)`, height = `H*4u(1-u)`,
  rotation = `360°*smooth(u)` over one range (Ep01: frames 280–316, H = 4.2). **No hold in the
  air.** The owner rejected the "paused upside down" version.
- Anticipation (crouch, 3–4 f) → action → follow-through (land squash, 6 f).
- Physical falls: `angle = start + range*(i/n)^2` (gravity), then 2 small bounces
  (170→176→172→178°). "Direct motion like the jump", not a slow rotation.
- Turns: `lerp(yaw_a, yaw_b, smooth(seg(f, a, b)))` over 10–15 frames.
- Breathing: scale-z `1 + 0.015*sin`. Idle sway: yaw ± 8°.
- Never move the character's position in a single frame (a "teleport") unless it's hidden by a cut.

## 7. Collision system (ray casts, no physics)

The character never goes inside an object because every contact height is **measured** by ray
casting down onto the real mesh:

```python
def ground_z(x, y):   # highest hit on the listed ground meshes
def ray_top(obj, x, y):  # top surface of one object at (x, y)
    inv = obj.matrix_world.inverted()
    ok, loc, n, i = obj.ray_cast(inv @ Vector((x, y, 50)), (inv.to_3x3() @ Vector((0, 0, -1))).normalized())
    return (obj.matrix_world @ loc).z if ok else None
```

| Contact | Formula (Ep01) |
|---|---|
| Feet on terrain | `target.z = ground_z(x, y) + FOOT_OFF` (FOOT_OFF = walk-root height above the ground) |
| Sit on a chair | `CHAIR_TOP = ray_top(studio, chair_xy)`; `lift = CHAIR_TOP + 0.12 - HIPS_H - ground_z - FOOT_OFF` |
| "Doll sit" (owner's choice) | bend only at the hips, legs straight forward: `SIT_FEET = (HIPS_H - IK_H, HIPS_H - IK_H - 0.12)` via `HERO_FEET` |
| Ride a vehicle | `BIKE_SEAT_H = ray_top(bike, seat_xy) - bike_origin_z`; root offset `(0, 0, SEAT_H + 0.22 - HIPS_H) - front*0.35` in the bike's rotation frame |
| Props landing | `gz(x, y)` for letter or sign positions |

For a new object to sit or stand on: find its xy, `ray_top` it, write the offset formula, check a
still frame from the side.

## 8. Vehicles (bike, chariot, horse…)

1. **Find the real front axis.** Compare where the headlight or nose is to the origin
   (`_front` vector). Ep01 bike: front = local −X. The first version flew tail-first.
2. `bike_rot(yaw, pitch, roll) = Rz(yaw) @ Ry(-pitch) @ Rx(roll) @ Rz(-BIKE_A0)`.
3. A state function returns `(loc, yaw, pitch, roll)` per frame; flight uses a Hermite path
   through key points (`FLY_T`, `FLY_P`).
4. Mounting (owner-approved sequence): turn to the vehicle's yaw (12 f) → hop (12 f, the feet
   path lerps standing spot → seat + `1.4*sin(pi*t)` arc, the rotation slerps) → sit astride, hands
   forward (`hands_fwd`) → engine shudder + exhaust puff → ride. Blend the **feet positions**, not
   the root matrices (blending the roots threw him out of frame).
5. Lights and children are parented while the vehicle is parked (`frame_set(500)`).

## 9. Scale gags (giant, tiny)

Scale the root (`S["scale"]`) about the feet. Ep01 giant: 1 → 6.4 (ease-out, 9 f) → settle 6.0
→ wobble → back to 1. Scale the fill light's energy and cutoff with the character (`80*scl`).

## 10. Adding a new character

- [ ] Inspection: bones, IK, actions, height, HIPS_H, toe forward.
- [ ] A walk cycle exists or is retargeted (Mixamo → retarget add-on).
- [ ] Face system present? If not, see `05` (build stickers).
- [ ] Give each character its own ROOT/FEET pair and its own `state(f)` function.
- [ ] Pose library checked in stills (front + side).
