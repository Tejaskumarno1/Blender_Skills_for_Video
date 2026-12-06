# 15 · Asset and episode tracker (what we have built, used and decided, Ep01 to Ep10)

Created 2026-11-22 from a read-only scan of every `D:\NotJustTej_*` project, `D:\3D_Model_Assets`, `D:\All Final Cut Videos`, the skill files and the `.blend` files (opened headless, nothing saved).
**Keep this file current.** After each episode: add a row to section 1, new props to section 5, new lessons to `10`, new rules to SKILL.md.
Raw scan output: `D:\NotJustTej_Ep04_Databases\References\inventory_raw\*.json` (objects, collections, text, armatures per `.blend`).

## 1. Episode status board

"Final cut" = a 1080p MP4 + cover + POST text exists in `D:\All Final Cut Videos`. Nothing else is counted as finished.

| Ep | Title (day) | Pillar | Status | Frames / fps | Main scene file | Length of work |
|---|---|---|---|---|---|---|
| 01 | "Day One" | learning in public | **Final cut** (+ a Telugu version `..._Telugu_1080p.mp4`) | 1440 @ 24 | `D:\new_2_video` (Ep01 reference builder `scripts/build_ep01_reference.py`) | ten preview versions |
| 02 | "Day Two": 4 (3) animation mistakes | learning in public | **Final cut** | 1440 | `NotJustTej_Ep02\Scenes\Ep02_Animation.blend` | 4 script versions, 2 previews |
| 03 | "Day 3": How a Tech Team Kills a Bug | inside the industry | **Final cut** (`..._HowATechTeamKillsABug_1080p.mp4`) | 1987 | `Ep03\Scenes\Ep03_v3_Animation.blend` | v3 script, 2 audio versions, anime style test |
| 04 | "Day Four": 3 Mistakes on My First Sprint | inside the industry | **NOT published.** v4 animation + cinematic preview with voice exist (`Ep04_v2\Renders\Ep04_preview_v4_voice.mp4`, 2063 f); never finalised | 2063 | `NotJustTej_Ep04_v2\Scenes\Ep04_Animation_v4.blend` | 7 builder backups |
| 05 | 5 AI Projects That Make Your Resume Stand Out | AI tools / career | **Final cut** (`Ep05_5AIProjectsResume_1080p.mp4`) | 1617 | `Ep05\Scenes\Ep05_Animation.blend` (+ `Ep05_Environment.blend`, `Ep05_TejSource.blend`) | v1-v6 previews |
| 06 | 15 Prompts Every Vibe Coder Must Know | AI tools | **Final cut** (`Ep06_15PromptsVibeCoders_1080p.mp4`, v2 encode) | 2424 | `Ep06\Scenes\Ep06_Room_Animation.blend` | corridor plan replaced by one room |
| 07 | My First Pull Request Got 14 Comments | inside the industry | script v1 only (draft, scaffold folder with an Ep04 office copy) | est. 72 s | `Ep07\Scenes\Ep07_Office.blend` (= Ep04 office) | none |
| 08 | The Bug 5 Minutes Before the Demo | inside the industry | script v1 only | est. 74 s | same scaffold | none |
| 09 | Two People, One Line (merge conflict) | inside the industry | script v1 only | est. 76 s | same scaffold | none |
| 10 | What Happens When You Press Deploy? (season finale) | inside the industry | script v1 only | est. 80 s | same scaffold | none |
| LF01-03 | Long-forms: animated series with AI · Scrum for beginners · Claude Code for beginners | — | scripts only (LF02 has an office scaffold) | 6-10 min | — | none |
| **new Ep04** | Day 4 "Which Database Should You Choose?" (Peblo "day4") | tech / interview | Breakdown v2 drafted (~90 s cut, 224 words, 2,060 frames); no voice, no render | ~90 s (was 3:30) | `D:\NotJustTej_Ep04_Databases` | none |

**Numbering conflict to resolve (do not guess):**
- Peblo CONTENT CREATOR notes: day4 = databases, day5 = 5 AI projects, day6 = 15 prompts, day7 = "Claude killed my Instagram excuses", day8:1 = TCP vs UDP, day8:2 = HTTP vs HTTPS, day9 = DNS.
- The `D:` batch (written 2026-11-22 by Claude overnight) assumed Ep07-Ep10 = Pull Request, Bug, Merge Conflict, Deploy. Those four do **not** match Peblo day7-day9. Ask the owner which line is current before building Ep07+.
- The folder `D:\NotJustTej_Ep04` and `Ep04_v2` hold the Sprint episode; the new databases episode lives in `D:\NotJustTej_Ep04_Databases`.

## 2. Characters (cast sheet)

All characters are Tripo models with the **same Mixamo skeleton (65 bones `mixamorig:*`)**, so one walk cycle and pose set drives all. Tripo FBX files are 1 unit tall; in scenes characters are scaled x3.317 (about 3.3 units). Source: `D:\3D_Model_Assets\Characters`.

| Character | Role | Look | Faces | Used in | Notes |
|---|---|---|---|---|---|
| **Tej** (`Hero_Armature`) | hero, the channel's face | curly dark-brown hair, glasses, black jacket, olive cargo trousers, white sneakers, vinyl-toy look | the full sticker system (see 4) | Ep01-Ep06 (and all planned) | 29k faces; IK legs `IK_L`, `IK_R`; `Tej_rigged_with_world_Ep02_Source.blend`; the sticker source is `Ep05_TejSource.blend` |
| **Meera** (`ARM_Meera`) | manager | navy blazer, lanyard, ponytail-style hair, round sunglasses in storyboards | cloned mouths (Ep04) | Ep03, Ep04, planned Ep07-10, Ep06 cameo plan | 11.5k faces; purple role tag |
| **Arjun** (`ARM_Arjun`) | senior developer | **beard**, green hoodie, headphones | cloned mouths | Ep03, Ep04, planned Ep07-10 | 11.9k faces; blue tag; kind, calm lines. **Good stand-in for the Interviewer** (he already has a beard) |
| **Sana** (`ARM_Sana`) | QA tester | ponytail, red glasses, orange sweater | cloned mouths | Ep03, Ep04, planned Ep07-10 | 11.8k faces; green tag |
| Interviewer | databases episode | bearded man, dark shirt (picture) | needed | new Ep04 only | **missing**; Tripo, or recolour Arjun |
| Crowds, mythology cast | — | — | — | none yet | not built; see `11` |

Voice: ElevenLabs **Liam** (`TX3LPaxmHKxFdv7VOQHJ`, `eleven_multilingual_v2`) with context fields; Ep05/06 used 1.1x pace on some lines. Cloned voice was rejected (flat). Teammates get at most two short lines each. Nothing is voiced without the owner's go.

## 3. Environments and sets

| Set | Where | Built by | Used in | Notes |
|---|---|---|---|---|
| Campsite (cabin, campfire, trees, moon) | `3D_Model_Assets\Environments\Campsite` (Tripo `d5160aac`) | Tripo + script | Ep01, Ep02 | fire particles, moon light |
| Creator Studio (desk, chair, armchair, shelves, plant, rug) | `...\Creator_Studio` (Tripo `2537a5ec`) | Tripo | Ep01, Ep02, pieces in the office | |
| Night City street + billboard (EP2_ parts: ~26 sky planes, buildings L/R, lamps, crosswalks, signs 24/7 ARCADE CAFE CODE GAMES NOODLES PIZZA TECH, neon billboard NOT JUST TEJ / @notjusttej) | `...\City_Night\Ep02_City.blend` | script | Ep02 finale; the skyline is also the window backdrop in the office | 218 objects, 1.2k faces |
| **ByteCamp Office** (OFF_ x104: 4 desks, giant Kanban board TO DO / IN PROGRESS / CODE REVIEW / DONE, windows with city backdrop, door and corridor, rug, rolling chairs, water cooler, wall clock, BYTECAMP sign) | `...\ByteCamp_Office\Ep03_Office.blend` | script | Ep03 | chibi proportions rule: desks about waist height |
| **Ep04 Office** (EP4_ parts: meeting room MR with table, 8 chairs, projector + screen + speakerphone + camera + acoustic panels; break room BR with counter, sink, fridge, microwave, coffee machine, dining table; reception; bookshelf with 78 books; file cabinets; vending machine + snacks; coat hooks; plants; fire extinguisher; digital clock; EXIT sign; art skyline canvases; entrance doors) | `Ep04_v2\Scenes\Ep04_Office.blend` (copied into Ep07-10 and LF02 scaffolds as `EpNN_Office.blend`) | script | Ep04 v4 and all planned Ep07-10 | warm toy palette re-tint is applied in the builder (lesson 74) |
| **Arch Street** (night city street, 8 Tripo city props: tree, brick building with NOTJUSTTEJ rooftop sign, orange building, water tower, white van, red car, street lamp, fountain; 5 progress arches; two billboard pairs) | `Ep05\Scenes\Ep05_Environment.blend` | Tripo props + `city_upgrade.py`, `build_env_ep05.py` | Ep05 | props normalised to 1 unit |
| **Ep06 Room** (one cozy night office about 26x26, floor-to-ceiling glass wall to the city, kanban wall, 7 booths in a ring: DESK, PLAN, BACKEND, DOCS, BUILD, AI, TEST; ceiling ring light; floor path ring) | `Ep06\Scenes\Ep06_Room_Environment.blend` | script | Ep06 | 6 Tripo props were specified (`Ep06\References\TRIPO_PROP_LIST.md`: server rack, rolling whiteboard, file shelf, printer, QA test bench, coffee machine); check which were delivered before reusing |
| Motorcycle + ramp | `3D_Model_Assets\Vehicles\Motorcycle` (Tripo `7ce2fd0b`) | Tripo | Ep01, Ep02 | front = local -X |
| Anime test (hearth scene) | `D:\Blender_Renders\hearth*.blend`, `Ep03\Scenes\Ep03_Anime_Test.blend` | style tests | not used in a published episode | decision pending: anime vs low-poly for mythology |

## 4. The face and animation systems we own

| System | Where | How it works |
|---|---|---|
| **Sticker face** | `Ep05_TejSource.blend`; `scripts/ep04_pipeline/faces_ep04.py`, `face_rel.json` | `Face_Control` (eye_l/r 0-12, brow_l/r 0-5, 10 fx flags) + `Mouth_Anchor.viseme` 0-19; all keys CONSTANT. Transplanted to another file with `libraries.load` + head-bone relative matrices; teammates get cloned mouth meshes, closed mouth = viseme -1 |
| **Emotion library `EMO`** | `05` | happy, crying, angry, surprised, wink, glitch, dizzy, vibes; stepped timeline `FACE_TL` |
| **Lip-sync** | `voice_ep01.py`, Ep04/05 scripts | loudness envelope per frame -> viseme, hold >= 2 frames |
| **Walk / pose library** | `ep04_lib.py` | foot-locked walk, pose solver with `dir/palm/rot` specs, gesture library, paths; poses so far: wave, point, arms_out, hands_fwd, gesture, hand_seat, head_up/tilt/right, doll-sit, hurdle run, sprint, trip/brace/collapse, thumbs-up, fist raise, thinking hand-on-chin, stand-up |
| **Per-frame bake** | builder `hero(f)` | root matrix per frame, LINEAR, quaternion sign continuity |
| **Collision** | ray-casts + KD-tree checks | ground_z, ray_top for seats, hand-vs-head ellipsoids, legs-vs-head self check, card push-out |
| **Camera layer** | `build_ep04_v4.py` cinematography section | lenses x1.45, DOF per beat, arcing parallax, handheld shake empties, key + rim lights that follow the camera, motion blur keyed per beat |
| **Post grade** | `post_cine_ep04_v4.py` | S-curve, cool shadows / warm highlights, bloom from lum > 0.86, vignette, grain, cards drawn with ease-out-back pop |
| **Signature camera moves** | `04` 1b | Fail Freeze, Flatten, Smoke Portal, Day Orbit, Learning Lift |

## 5. Props inventory (by episode; reuse candidates for new episodes)

| Ep | Props and on-screen elements (all low-poly, script-built unless stated) |
|---|---|
| 01 | signboard + frame + posts, neon "NO!" letters, ramp, motorcycle (Tripo), chair split from the studio mesh, laptop, campfire + embers, moon |
| 02 | T-pose over fire, smoking laptop, bubbles with chat dots, 3D key shapes, frame cards (tip cards), city (see 3), neon billboard NOT JUST TEJ, DAY 2 title, "sad blush" face text |
| 03 | red beetle BUG + green baby bug, order slip with chef hat, yellow ticket card (WHAT / WHO / SIZE), name stamp, stand-up icons, 15:00 timer ring, magnifier, big red X and green tick, rocket, light bulb, confetti, numbered wall clock, role tags (pills with pointers), neon billboard, DAY 3 title, 1-2-3-4 numbers |
| 04 (Sprint) | frozen sprinter + 12 tickets, 14-lane track and finish tape, EXAM DAY calendar, trip backpack (dome, zip pocket, strap, buckle), padlock (U-shackle), S/M/L tickets, treadmill and hurdles in tests, paper glider + NEXT SPRINT tray, demo curtain, stickies, 7-day mini calendar, rewind effect, step cards, glass walls (alpha-blend), DAY 4 text |
| 05 | big neon 5, PDF-chatbot cube, pages + glowing orb (RAG), GitHub-style issue cards, MCP plug + socket, scoreboard 0 > 41/50, 5 arches, 6 tip cards, billboards (steel / poster) with two-layer neon text, window stickers, Karpathy name card (no likeness) |
| 06 | 15 holo boards (PRD, Design, Architecture, Database, API, Agents, README, Plan, Setup terminal, Features, Auth, MCP, Payment/OpenAI/Storage cards, Tests, Debug), chain of 15 glowing file cards ("Source of Truth"), dust particles, ceiling panels, mullions, booth posts and backdrops, VIBE and NOTJUSTTEJ billboards |
| 07-10 (planned) | red stickies x14, code scroll, STOP/YIELD/PEBBLE trays, red pen, APPROVED stamp · giant beetle, red countdown, bug-report form, rubber duck, paint pot · boxing gloves + conflict-marker ring, master notebook, photocopier, DELETE key, MERGED stamp · belt, build robots, tests gate, staging/production stages, DEPLOY and ROLLBACK buttons, dot crowd, graph |

## 6. Style rules and "nuances" (the unwritten things, now written)

- **Look:** warm, saturated, matte "vinyl toy" for characters, and the world must match (re-tint every environment to a warm toy palette, lift blacks to charcoal, roughness >= 0.55, lesson 74). Flat materials beat textures in low-poly worlds.
- **On-screen words:** every word on its own solid plate; titles and HUDs in camera space; check readability on every still.
- **Cards:** dark rounded card, white text, one yellow keyword, pops with ease-out-back, inside the safe area (top 14 %, bottom 20 % free in 9:16).
- **Channel identity:** "Day N." opener, "Steal this.", the palm-forward wave, "I'm learning in front of you. Follow NOT JUST TEJ!", a next-video tease, the neon sign as the ending, tip cards per block, karaoke captions with yellow highlight, role tags on teammates.
- **Writing:** short lines (3-9 words), a real-life comparison before any tech word, Tej fails first, no jargon without a translation, family-safe, no confidential company names or code.
- **Camera:** one continuous take by default; cinematic cuts only if allowed; the hook camera is locked once approved; motion blur 0 from 2 frames before a cut.
- **Process:** restate first; never modify originals; preview first and final only with approval; audio only on the owner's go; close Blender before rendering; fix locally and re-render only changed frames; never claim "reviewed every frame" after sampling.
- **Laptop limits:** fixed 8 threads, AC power, one heavy job at a time, 92 % CPU/RAM and 80 C GPU cap noted in Ep06, cool-down 30 s for finals.
- **Do not show:** real logos, real people's likeness, invented quotes. Use generic icons and name cards.

## 7. Reusable code and data (copy, do not edit the originals)

| What | Path |
|---|---|
| Full Ep01 builder | `scripts/build_ep01_reference.py` |
| Ep04 v4 pipeline (storyboard -> animatic -> build -> preview -> post -> encode) | `scripts/ep04_pipeline/` (README inside) |
| Voice / SFX / alignment / captions / render / encode / QA scripts | `scripts/` and `scripts/qa/` |
| Inventory script (this scan) | `D:\NotJustTej_Ep04_Databases\Scripts\inspect_blend_inventory.py` (run: `INV_OUT=<json> blender -b <file> -P ...`) |
| 3D asset library | `D:\3D_Model_Assets` (README lists every Tripo ID) |
| Finished videos, covers, POST text | `D:\All Final Cut Videos` |
| Blender | `D:\Programs\Blender\blender.exe` (the Blender MCP "cli" tools look for `blender` on PATH and fail unless `BLENDER_PATH` is set; run Blender directly instead) |

## 8. What the new Ep04 (databases) can reuse

| Need | Reuse from | Action |
|---|---|---|
| Tej with the sticker face | Ep04 v4 file (same rig as Ep05) | copy, never edit |
| Interview room | Ep04 Office (meeting room MR: table, chairs, laptop prop from Ep02/Ep06, glass) | copy `Ep04_Office.blend` |
| Interviewer | Arjun recoloured / re-dressed, or a new Tripo | owner decision |
| Neon stage for scenes 2-8 | Ep05 holo boards and Ep06 booth style | build 6 stations, same card system |
| Question cards, tip cards, "Flatten" | Ep03-Ep06 | reuse functions in `ep04_lib.py` |
| Stamp (REJECTED / HIRED) | Ep03 name stamp, Ep07 APPROVED stamp plan | new red/green stamp prop |
| Neon sign ending, billboard | Ep02 / Ep03 neon billboard | text change only |
| Phone / food app, DB cylinders, menu docs, ring, architecture tree | none | new, simple script builds; own icons, no real logos |
| Day Orbit, Fail Freeze, Flatten, Learning Lift | `04` and Ep04 v4 camera layer | reuse |

## 10. Posted-episode analysis (from `D:\All Final Cut Videos`, not from Peblo)

Scanned 2026-11-22: drives C, D, F. Finished episodes exist **only on D:**. F: and C: hold personal phone/camera videos, school projects and downloaded reference reels (not opened). A Google Drive search for NotJustTej/Ep0 returned nothing.
**What this folder proves and does not prove:** each episode has a MP4, a cover, and a `*_POST.txt` posting kit (YouTube Shorts + Instagram Reels). The files cannot show that a post went live or how it performed. No views, retention or follower data exists on any drive. Performance needs YouTube Studio / Instagram Insights exports.

| Ep | File | Length | Kit | Title style (YT) | CTA | Hashtags (IG, 15) |
|---|---|---|---|---|---|---|
| 01 | DayOne_1080p.mp4 + Telugu version | 60.0 s | POST.txt, Cover.png | "I Don't Know Animation... So I Made THIS in Blender" | follow for Day 2; pinned comment announces Day 2 | #notjusttej #blender #learninginpublic #btech ... |
| 02 | Ep02_1080p.mp4 | 60.0 s | POST.txt, Cover.png | "3 Blender Animation Mistakes Beginners Make (and How to Fix Them)" | **save** + subscribe; pinned question "which mistake, 1/2/3?" | #blendertips #blendertutorial ... |
| 03 | HowATechTeamKillsABug_1080p.mp4 | 82.8 s | POST.txt, Cover.png | "How a Real Tech Team Kills a Bug (4 Steps)" | "steal this: make a free board"; pinned question Trello/Jira/Notion | #softwareengineering #codereview #agile #kanban ... |
| 04 | none | — | **no kit, no final** | — | — | — |
| 05 | 5AIProjectsResume_1080p.mp4 | 67.4 s | POST.txt, Cover.png, Requirements.md | "5 AI Projects That Make Your Resume Stand Out (Not Another PDF Chatbot)" | **comment PROJECTS -> DM pack** | #aiprojects #resume #placements #rag #mcp ... |
| 06 | 15PromptsVibeCoders_1080p.mp4 | 101.0 s | POST.txt, Cover.png, MasterPrompt.md | "15 Prompts Every Vibe Coder MUST Know (Stop AI Breaking Your Code)" | **comment VIBE -> DM pack** | #vibecoding #promptengineering #claudecode ... |

All 1080x1920, 24 fps, with sound. Every kit has 3 title options (all end with `#Shorts`), a description with numbered steps, ~20 YouTube tags, an Instagram caption with number emojis, 15 hashtags, a cover note and a pinned-comment line.

**Patterns**
1. Format: every title has a number (3, 4, 5, 15) and a pain or promise. Shorts titles carry `#Shorts`.
2. Length is growing: 60, 60, 83, 67, 101 s. The skill's guide says retention drops after about 90 s; Ep06 is over it. A 3:30 databases video would be double that.
3. CTA moved from "follow" (Ep01) to "save" (Ep02) to a free takeaway (Ep03) to **comment-keyword -> DM a file** (Ep05, Ep06). The keyword mechanic needs an automation (ManyChat) or manual replies; the kits say so.
4. Pillar shift: learning in public (Ep01-02), inside the industry (Ep03), AI tools and career (Ep05-06). The "Day N." counter stops in Ep05/06 titles.
5. Audience tags are consistent: #btech #cse #studentlife, "learning in public", "not just tej".
6. Cover and frame: Instagram uses an uploaded Cover.png; YouTube Shorts can only pick a frame, and each kit names the frame time.
7. Repeated unresolved note in every kit: "check the Instagram handle @notjusttej matches your real handle". Confirm once and delete the line.
8. The Ep06 kit notes the captions spell the channel "Notjusttej" (the voice reads it that way).
9. Gaps: no Ep04 kit or video; Ep01 has a Telugu cut but no other episode is bilingual; Ep05's "free" course links were verified by search on 2026-11-21 only.

**Plan for more insight:** export YouTube Studio and Instagram Insights per post (views, average view duration, retention graph, saves, shares, follows), save as CSV in `D:\All Final Cut Videos\Analytics\`, then fill the hook-slot analytics loop (`templates/09`).

## 11. Real performance (read in the built-in browser, 2026-11-22; read-only)

Sources: YouTube Studio (channel `UCLoDIEf6fD17oWYaJ3RtjPA`) and Instagram `@notjusttej`. Numbers move fast; re-read before using them.

| Ep | YouTube Short (posted) | YT views / comments | Instagram Reel | IG views |
|---|---|---|---|---|
| 01 Day One | Nov 19 | 1,199 / 11 | yes | 655 |
| 02 3 mistakes | Nov 20 | 1,147 / 5 | yes | 1,692 |
| 03 Tech team kills a bug | Nov 21 | 12 / 2 | yes | 1,265 |
| 04 | not made | — | — | — |
| 05 5 AI projects | Nov 22 | 8 / 0 (first hours) | yes | 58 (first hours) |
| 06 15 prompts | **not posted on either platform** | — | — | — |

- **YouTube channel:** 28 subscribers (+28 in 28 days), 2.3K views and 11.1 watch hours in 28 days. Shorts: 63.7 % stayed to watch, 36.3 % swiped away. **Traffic sources for Shorts (28 days): Shorts feed 93.2 %, External 2.1 %, YouTube search 1.8 %, other YouTube features 1.0 %, channel pages 0.9 %.** (An earlier version of this file wrongly read the 93.2 % as External; the page's tab labels were mixed into the list. Ep02's 950 of 995 Shorts-feed views confirm the corrected reading.) Audience: 100 % new viewers.
- **Instagram:** 4 posts, 23 followers, 0 following.
- **Reading it:** Ep01 and Ep02 got about 1.1-1.7K each; Ep03 got 12 on YouTube but 1,265 on Instagram, so the YouTube drop is not the video alone (it was posted with extra hashtags `#office #roleplay #animation #tech #blender`; Ep05 too). The Shorts feed does recommend the channel (see the traffic reading below); Ep03 and Ep05 simply have not been pushed yet. Ep05 numbers are too young to judge.
**Per-video retention (YouTube Studio, 2026-11-22 ~17:00; page path `/video/<id>/analytics/hub_engagement`)**

| Ep | Video ID | Views | Avg view duration | Avg % viewed | Still watching at 0:30 | Stayed to watch (Shorts feed) | Main source |
|---|---|---|---|---|---|---|---|
| 01 | ClHZduuN3lc | 1.2K | 0:21 of 60 s | 36 % | 28.8 % | 60.7 % | not read |
| 02 | NGYCX1OsjBI | 1.1K | 0:24 of 60 s | 39 % | 35.3 % | 66.5 % | **Shorts feed 950 of 995 in the last 48 h** |
| 03 | WthQZugylM4 | 12 | 0:51 of 83 s (about 61 %, tiny sample) | — | not ready | 80 % (n=8) | — |
| 05 | i2QwvCbYv-8 | 8 | 0:38 of 68 s (about 56 %, tiny sample) | — | not ready | 42.9 % (n=7) | — |

- **Traffic reading:** the Shorts feed is the main source for the whole channel (93.2 % over 28 days) and for Ep02 (950 of 995 views in 48 h, 66.5 % stayed to watch). YouTube does recommend the channel when a video holds viewers. There is no sign that views come mainly from shared links.
- Best retention so far: **Ep02** (66.5 % stayed, 39 % average viewed). Ep01 was weaker (60.7 %, 36 %). Ep03/Ep05 samples are far too small to judge; re-read after 2 days (retention curves "can take up to 2 days").
- Viewers are young: Ep02's top group is male 13-17; top countries US 18 %, UK 11 %, India 7 %.
- **Lesson for the next episodes:** the video people retained best was the 60 s "mistakes" format, with a fail-first hook and one clear lesson. Keep new hooks that strong in the first 3 s: about 1 in 3 viewers swipes away at the start.

## 9. Open items found during this scan
1. Numbering conflict between Peblo and the `D:` Ep07-Ep10 drafts (section 1).
2. Sprint Ep04 is finished as a preview but unpublished; keep its folders untouched (the new databases episode uses a separate folder).
3. Ep06's six planned Tripo props: delivery status unknown (`Ep06\Assets\props` is empty).
4. Ep05's five "free" course links were never supplied; Ep05 said "good guides" instead of "free".
5. Real logos are not used anywhere; keep it that way.
6. `D:\NotJustTej_Ep04_Databases` is the only folder written to during this scan (plus this file). Originals were opened read-only.


## 12. Day 8: "How can GTA 6 launch without crashing the internet?" (added 2026-11-24)

| Item | Value |
|---|---|
| Folder | `D:\NotJustTej_Day8_GTA6Launch` (Peblo note "day6" text; the owner chose "Day 8" for the folder and opener; tracker open item: Peblo day8 = TCP vs UDP, confirm posting order) |
| Status | script v2 approved (fixes F1-F4), camera plan approved with 4 cuts (f721, f1081, f1561, f2401), set + previs stills built (`Scenes\Day8_Set_v3.blend`); NO animation bake, NO voice, NO final render |
| Length | owner kept the full ~115 s (2760 f) against the 90 s guide |
| Builder | `Scripts\build_day8_set_v3.py` (patched from v2 by `patch_v3.py`), props kit `d8_props.py`, collision `d8_collision.py` |
| Cast | Tej (hero, sticker face keyed per beat), Meera / Arjun / Sana as 14 instanced crowd extras (static, arms down) |
| Sets | 6 neon-sunset stages (globe, herd racks, preload bar + padlock, unlock folder, recap cards) + the Creator Studio for hook and ending |
| New props (reusable) | rounded-box kit, network globe, server rack, data centre, padlock, key, clock, calendar, folder, check, warning triangle, rimmed label pill, low-poly palm |
| Systems added | collision (ray-cast floor + BVH intersection + free-spot search + camera check), 2-bone numerical reach (hands on head), safe-area composition check, per-block cameras with markers, face emotion keys, top-down floor-plan renders |
| Signature moves used | locked hook + partial Day Orbit (S01), Flatten (S06 recap), Learning Lift (S07) |
| Docs | `01-brief_day8.md`, `HOOK_ENERGY_MAP_day8.md` + `Day8_wave.png`, `sources.md`, `FLOOR_PLANS_day8.md`, `AUDIO_CUE_SHEET_day8.md` (plan only), `SCRIPT_HOOKS_PROPOSAL_day8_v3.md` (not applied), `STYLE_GUIDE_day8.md` |
| Open | transitions at f241 and f2041 (separate set zones, no cut planned); sit pose for the desk (doll sit, `03`); karaoke captions + tip cards need the voice; script v3 approval; `sources.md` softening of "instant" |
