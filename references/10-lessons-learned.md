# 10 · Lessons learned (bugs we hit, causes, fixes)

Read before building. Add every new lesson at the end, numbered.

| # | Symptom | Cause | Fix / rule |
|---|---|---|---|
| 1 | Camera "jumps" at shot frames 216, 790, 1015 | In Blender 5 the camera *data* (lens) shares the camera object's action; setting interpolation on "all curves of `cam.data.animation_data.action`" also changed the **location** curves | Filter `if fc.data_path != "lens": continue` |
| 2 | Lens snap at 0:14.3 (frame 345) | a lens key held CONSTANT, then a jump to the next value | Use LINEAR into the next move; QA the jumps |
| 3 | Laptop shut down mid-render; 2 black frames in the final | Overheating: GUI + render, all threads, no cool-down | Safe controller (8 threads, batches, cool-down, AC check), integrity check, Blender closed |
| 4 | Renders 4× slower than measured | A Blender GUI window open in Rendered view | Close Blender before rendering |
| 5 | Motorcycle flew tail-first | assumed the model's front was +Y; the real front is local −X | Measure the front from the headlight position (`_front`, `BIKE_A0`) |
| 6 | Bike lights/aim in the wrong place | created at frame 1, while the bike was flying | Create children at a parked frame (500) using the rest matrix |
| 7 | Motion blur smeared across cuts | the shutter was open through the camera switch and the root "teleport" | shutter 0 two frames before each cut; baked curves LINEAR |
| 8 | Hop onto the bike threw the hero out of frame | blending two root matrices with different pivots | blend the **feet position** + slerp the rotation |
| 9 | Hero sank into the chair | guessed seat height | ray-cast `CHAIR_TOP`; later the doll sit (`SIT_FEET`) |
| 10 | Hero faced the camera while mounting | yaw never turned to the bike | turn to the bike yaw over 12 f before the hop |
| 11 | "cabin campfire" ran together | voice lines overlapped | `align_vo.py`: sequential placement, GAP 8 f |
| 12 | "Crying" not audible | an SFX on top of the word | move the SFX later, lower its volume; never put an SFX on a key word |
| 13 | Silence at 28–30 s | gap between music cues | crossfades + ambience beds |
| 14 | Subtitle words flashing for 2–3 frames | per-word highlight on fast speech | group words to ≥ 5 frames |
| 15 | Cloned voice rejected | flat, emotionless | stock expressive voice (Liam) + context fields + per-line stability/style |
| 16 | "Exaggerated, cringy" | crash zooms, cartoon SFX, inconsistent loudness | restraint; loudness normalisation per layer |
| 17 | Glitch looked fake | only a face sticker + a position jump | post-process screen glitch on frames, no position jump |
| 18 | Flip "paused upside down" | separate key ranges with a hold mid-air | one continuous arc |
| 19 | Wave palm facing down | the arm pose had no hand twist | `palm` spec: twist search on the hand bone |
| 20 | Neon sign floating | text only | board + frame + posts, blinking together |
| 21 | Python started an interactive REPL and looped on errors | heredoc with `< /dev/null` in the shell tool | write scripts to files, then run them |
| 22 | A background job hung | `cat > file` without input | always use the Write tool / files |
| 23 | faster-whisper crashed: `open() got an unexpected keyword argument 'metadata_errors'` | broken PyAV path | decode with Blender `aud` to 16 kHz WAV, pass a numpy array |
| 24 | Contact sheet crashed | corrupt frames | it revealed the black-frame bug → integrity check added |
| 25 | Wrong render-time estimates | guessed | time 3–5 frames first |
| 26 | Stale frames reused in a new version | resumable renders skip existing frames | new frames folder per version; delete the changed ranges for partial re-renders |
| 27 | Textures on the bike/trees looked messy | mixed texture style in a flat low-poly world | prefer flat materials; test one asset first |
| 29 | A tutorial tip pointed at a menu that EEVEE users don't have (Render → Performance → Threads) | the panel is Cycles-only | check every on-screen menu/shortcut against the real Blender version (Python: panel `COMPAT_ENGINES`, enum items) before recording |
| 30 | Test cameras rendered the same image for every candidate | timeline markers bound to shot cameras switch `scene.camera` at render time | in camera-test scripts set `marker.camera = None` first |
| 31 | Character walked up onto the cabin roof while "walking through the wall" | `ground_z` takes the highest ray hit, which is the roof once inside the footprint | lock the ground height for that move (`S["gz"]`) |
| 32 | A sed path replacement silently did nothing; the Ep02 lip-sync read Ep01's schedule | backslashes in Windows paths broke the sed pattern | make script copies with Python `str.replace` + `assert count == 1` |
| 33 | Gag hidden: a porch table blocked every camera angle of the "walk through the wall" | set dressing in front of the chosen wall | test 3–4 camera candidates per gag shot with stills (`cam_test.py`) before the full render; move the action to a clear spot (the door) |
| 34 | Door leaf / whole office landed in the wrong place after parenting (office ~170 m away) | `parent.matrix_world` read before `view_layer.update()` → stale (identity) parent inverse | always `bpy.context.view_layer.update()` after moving/creating a parent, then `child.matrix_parent_inverse = parent.matrix_world.inverted()` |
| 35 | Gap in the floor under a doorway | room floor and corridor floor each stopped at a wall face; the wall was cut away for the door | add a threshold piece that spans the wall thickness under every opening |
| 36 | Furniture looked huge next to the chibi characters | real-world proportions don't fit chibi bodies (short legs, big head) | chibi rule: desk top ≈ character waist (~40 % of height), chair seat below the hips, door ≈ 1.1× character height; scale furniture ×0.6, room ×0.75 for Tej-size (3.3) characters |
| 37 | A red diamond floated near Sana | Tripo models can contain loose single triangles | on every Tripo import delete loose pieces with < 3 faces (`team_lineup.py`) |
| 38 | Script-built people looked cheap next to Tej | primitives can't match Tripo detail | characters come from Tripo (owner generates; prompts in the style of Tej); I can build environments by script around reused Tripo furniture |
| 39 | Ep03: Tej sat "inside" the chair (hips 0.48 m, seat 0.83 m) | `CHAIR_LIFT` from the hips *bone* height; the collision pass only kept seated bodies above the floor | measure the lowest body vertex over the seat footprint after baking, lift by (seat top + 0.03 − that), re-bake; flag seated frames explicitly (`S["seated"]`) |
| 40 | Ep03: chibi head went 0.4 m into the chair backrest | the big head reaches far behind the hips | lean the spine forward at the desk (−24°, head up 16°) + sit 0.2 m forward; log backrest clearance per height band |
| 41 | Ep03: ticket card cut through face/nose/hands | card placed at fixed offsets from the root / between the hands | per frame, push the card along its normal until its back clears every body vertex inside its rectangle (+5 cm); hold the push max over ±2 frames; keep it below the chin while held |
| 42 | Ep03: "DAY 3" cut off ("AY3"), floating code unreadable | 3D text placed in world space without checking the 9:16 frame | place titles/HUDs in **camera space** (size = % of visible width at that depth); text faces the camera |
| 43 | Ep03: red comment bubbles sank into the head | fixed offsets from the root | BVH ray-cast onto the body surface at both poses they must survive (frozen + typing), keep the outermost hit |
| 44 | `python - <<EOF < /dev/null` started a REPL that wrote 64 MB of errors | same as #21 | never heredoc Python; write the patch to a file and run it |
| 45 | Ep03: seated Tej bow-legged (one leg straight, one knee buckled outward) | seated feet came from the walk's mid-stride IK targets | owner wants the **doll sit** for everyone: key the leg IK influence 0 while seated + FK `sit` pose (same as the teammates) |
| 46 | Ep03: hands inside heads (570 frames over 4 characters) | arm poses never checked against the big chibi heads | hand-vs-head system: ellipsoid from each `mixamorig:Head` vertex group, test wrist + finger tips every frame, swing the upper arm away (smallest angle + 4.5 cm margin), smooth ±3 f, verify = 0 |
| 47 | Ep03: desk shots only showed hair; the freeze orbit went inside a monitor | cameras placed by eye | `cam_clear_scan.py`: ray-cast candidate camera spots to the face, use only clear arcs; camera at face height for chibi heads |
| 48 | Ep03: chest pushed into the desk edge after the forward lean | chibi body deeper than the backrest-to-desk gap | move the chair (and the seat mark) back from the desk; re-check furniture overlap in the build log |
| 28 | Owner wanted the original models back after reduction | aggressive decimation of everything | keep the hero/main assets original; reduce background only; always keep a revert copy |
| 49 | Ep03: seated hero's shins swung up, feet in the face (only the IK rig, teammates fine) | FK sit angles were measured with the leg **IK still active**, so IK bent the leg while `pose_bone.matrix` was set; the stored shin quaternion was wrong (up 36 deg instead of down) | **mute all IK constraints while computing FK poses**, then unmute; chibi shins hang down `(0.3, side, -1.0)`, not flat (flat shins put the toes into the desk); lean 12 deg; seat mark +10 cm if the hair hits the backrest; build now runs a **SELF legs-vs-head** KD-tree check and aborts below 10 cm |

## Ep04 (v4: storyboard -> animatic -> full animation) additions

| # | Problem | Cause | Fix |
|---|---|---|---|
| 50 | Board header plates (TO DO / IN PROGRESS...) flickered frame to frame | depth fighting: a coloured plate placed exactly on the board face (face y = 33.71, plate y = 33.71) | measure the surface's bounding box first; put the plate 0.005-0.02 in FRONT of it and the text further in front. Detect with `qa/flicker_scan.py` |
| 51 | Glass walls shimmered at preview samples | EEVEE screen-space transmission is noisy at 6 samples | glass = alpha blend (Transmission 0, Alpha 0.14, `surface_render_method = 'BLENDED'`, backface culling) and 8 samples |
| 52 | TO DO, IN PROGRESS, CODE REVIEW, DONE, REPEAT, WORK, OK were unreadable on light boards/walls | light text on light backgrounds | **every on-screen word gets its own solid plate** (`label()` = text + dark/coloured plate behind it). Check readability in every still |
| 53 | Backpack read as a "robot face" | two black vertical bars + a pocket on the front looked like eyes | design from reference: dome top, front zip pocket, strap + buckle, grab handle, bottle pocket; no symmetrical dark bars on the front |
| 54 | Padlock looked wrong | a full torus on a box | U-shaped curve shackle (bevelled curve), brass rounded body, keyhole, screws, metal materials |
| 55 | Sprint looked like "a girl running" | walk cycle with a lean, arms swinging sideways | proper run: ~88 degree elbows pumping close to the body, high knee + heel kick, forward lean ~12 deg, head level |
| 56 | Treadmill run looked like jumping | cadence too high and the scenery not synced to the feet | choose cadence (1.5 cycles/s), speed = cadence x 2 x stride, scroll the scenery at exactly that speed; slow the belt when he trips |
| 57 | Fall looked wrong (pose blend, hovering) | only a slerp between run and collapse; the big head and thin body hover when laid flat | keyed trip -> brace -> collapse with ground contact (lowest-vertex grounding) and a small bounce; for a chibi use kneel/forehead-down, not a flat plank |
| 58 | A 6-second action "looked like stop motion" | one static snapshot per beat with short blends and snaps | one continuous motion path across beats (run along a path); switch props at the moment of contact (the tape tears as he crosses) |
| 59 | A camera above the ceiling (z 8.4 > 6.2) saw only the ceiling | storyboard camera chosen without the ceiling height | keep every camera below the ceiling; the camera check must include z < ceiling |
| 60 | Local fix re-rendered the whole video (35 min) | no selective workflow | see `08` section 7: delete only affected frames, re-render, re-encode; `frames_in_view.py` |
| 61 | Selective delete silently did nothing | temp list written to Git-Bash `/tmp`, read by Windows Python | write temp lists next to the scripts |
| 62 | Python patch failed with "malformed \N character escape" | a normal string containing `D:\NotJustTej...` | forward slashes or raw strings; or write the patch to a file (same family as #44) |
| 63 | Owner liked the first hook camera; it had been changed | camera "improved" while changing the title prop | **lock the approved hook camera**; change only the prop and show before/after |
| 64 | Hero looked washed out in the hook frame | hovering near ceiling lights over-lights him | per-beat exposure keys (hook: -1.1); keep skin/hair colour readable |
| 65 | Reported "reviewed every frame" after 16 frames | sparse sampling | dense contact sheets of the changed ranges + `flicker_scan.py`; say exactly what was and was not checked |
| 66 | Beat-timed voice vs animation | animation built first, voice later | build the **animatic** (stills + voice) first; beat length = its voice line (`timeline.json`); the final animation uses the same timeline, so the voice stays valid |
| 67 | Whole video drifted toward the hook framing at the end of every beat; the lowest-point shot was empty | in the new camera loop the end-of-beat aim (`a_end`) was only set for beat 1 and silently reused for every later beat | set `a_end` in every branch; after any camera rewrite print one line per beat (start/end camera, aim, lens) and read it |
| 68 | Lens values of 4 and 2 mm in the last beats | `ray_cast` from the aim hit hidden props/characters and snapped the camera up to the lock | only treat real office objects (`OFF_*`, furniture) as obstacles, skip prop/character/light objects and keep casting; never derive the lens from a clipped distance without a floor |
| 69 | Aim point under the floor, camera saw only a wall | lowering the aim by a distance fraction on a beat whose aim was already near z = 0 | clamp: only lower the aim if it is >= 0.4 and never below 0.4 |
| 70 | Graded frames looked washed out and hazy | bloom threshold 0.70 on a bright office (floors are ~0.8) + extra lights | bloom only from lum > 0.86, smaller gain; always grade-test 8 frames side by side with the raw frames before running the whole sequence |
| 71 | Animation had no title/step cards (only the storyboard had) | the cards were drawn in the storyboard compositor, not in the animation | draw them in the post pass from the same metadata (`S` list) with a pop animation |
| 72 | Tej walked out of the frame during the glider shot | the hop to the next set-up needed longer than the beat had, so the code started a rushed walk right after arrival | walk only when the available time is >= 85 % of the walk; otherwise snap during the whip |
| 73 | Close-ups looked bleached after adding a camera headlight | the light's energy was fixed; at 3 m it is 10x brighter on the face than at 10 m | scale light energy with distance squared per beat |
| 74 | Characters and set looked like different films | cool desaturated realistic office vs warm saturated vinyl-toy characters | re-tint the environment to a warm toy palette in the builder (see `04`), lift blacks, calm gloss |
| 75 | The lip stickers had not been used at all | the Ep04 Tej file had no face system; it lived in the Ep05 source | transplant via `libraries.load` + head-bone relative matrices (see `05` section 5) |

## Day 8 (GTA 6 launch) additions

| # | Problem | Cause | Fix |
|---|---|---|---|
| 76 | Imported (FBX) characters ignored pose code: arms stayed in a T-pose | imported pose bones default to QUATERNION, so setting `rotation_euler` did nothing | set `pb.rotation_mode = "XYZ"` before writing euler values (Tej's bones were already XYZ) |
| 77 | Numeric pose search (hand height, hand-to-target) read stale values | `pose_bone.head` on the original object is not updated until evaluated | read it from `obj.evaluated_get(depsgraph).pose.bones[...]` after `view_layer.update()` |
| 78 | Hand-to-head reach errored by 20 m | the target came from `SM_Head_Main`, but `SM_*` objects are sticker/hair templates sitting at the origin | take head vertices from the real body mesh above the `mixamorig:Head` bone, not from template objects |
| 79 | Whole scene went black when the old night world was replaced | the studio was lit only by the world | give every set (including the studio) its own key / fill / rim lights |
| 80 | `ShaderNodeTexSky.sky_type = "NISHITA"` raised TypeError; `dust_density` missing | Blender 5.x renamed the sky types (`SINGLE_SCATTERING`, `MULTIPLE_SCATTERING`) and changed the properties | try the new enum values and `hasattr` before setting each property |
| 81 | Sub-shot cameras created hard cuts inside a block that the plan calls one take | one camera per sub-shot, each bound to a marker | one camera per scene block with several keys; markers only where a cut is planned |
| 82 | Sunset sky bleached every prop to cream | world strength 1.2 + a strong key on emissive pastel props | world 0.5, key 2000 W, then check a contact sheet before anything else |
| 83 | Intermittent `AttributeError: 'NoneType' ... hide_render` at line 25 in the first second of a background run | seen twice; the identical command succeeded on the next run (no cause found) | re-run once; if it repeats, stop and investigate |
| 84 | Fact check changed the wording | SteamDB: decrypting a preload reads/writes the whole install, so "instant launch" can be false; a leaked preload build shows keys can fail | write "no re-download", not "instant"; keep a `sources.md` per episode |

## Day 8 additions (85-97)
| # | Problem | Cause | Fix |
|---|---|---|---|
| 85 | A huge smear / ghost frame on every camera cut | the motion-blur shutter keys left the shutter half open ON the cut frame (the blur reads the previous camera) | shutter 0 from 3 frames before to 1 frame after every cut, then ramp back |
| 86 | Tej looked stretched in close shots | 22-30 mm lenses a few metres from him | 44-85 mm with the camera pulled back (x1.7 lens, x1.7 distance keeps the framing) |
| 87 | Tej left the frame for 12 s in a walking scene | the camera glided while he stood still, then he walked | anchor the camera key frames to the walk window; solve the camera x from his position at every key |
| 88 | A flat pink frame for 5 s | the pull-back camera went past the sky-dome radius (30) | keep cameras inside the dome, or scale the dome (x14) for map and space stages |
| 89 | Studio sign never visible | an old keyed hide_render (hidden until frame 2401) survived the rebuild | clear animation_data on re-used props and set hide_render explicitly |
| 90 | Props popped at the wrong times after retiming to the voice | keys scaled proportionally instead of placed on word frames | re-key every prop pop on Whisper word frames; use anchors only for lights and cameras |
| 91 | Whole world map was a thin band in 9:16 | a landscape map in a portrait frame | pan across regions; extend ocean + sky dome so no black bars; sequence the fan-out west to east with the pan |
| 92 | Top-down macro made labels unreadable | plates are vertical boards facing -Y | use front or low-oblique macro angles for anything with text |
| 93 | Whisper missed a spoken number ("two hundred" came back as "200") | the transcript uses digits | look the word up as spoken in the transcript ("200"), print the resolved cut frames, assert every shot is >= 8 frames |
| 94 | Voice ran 163 s for a 115 s script | 470 words at Liam 1.2x is about 2.2 words per second | measure first; a 30 s Short needs about 80 words |
| 95 | Spoken ideas had no picture (America, India, three tricks, not 200 GB) | script was animated word-for-word without a visual plan | owner rule: show everything you say (flags, plates, beams, X marks); see references/16 |
| 96 | The Blender MCP / GUI was not needed | all scenes were built headless with patch scripts | keep patch-and-assert builders; never edit by hand |
| 97 | A short job could not be stopped from inside Blender | the render was a child of a background shell | start renders with Start-Process and a log file; stop with TaskStop |
