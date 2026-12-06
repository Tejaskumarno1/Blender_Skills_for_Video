# 16 · Visual storytelling and shot craft (added after Day 8)

Owner rule, stated while building the Day 8 GTA 6 Short: **everything we SAY must also be SHOWN.**
A viewer who mutes the video should still follow the story from the picture alone.

## 1. The voice-to-visual check (do it for every line before building)

For each spoken line, write the picture that proves it. If a noun, place, number or claim has no picture, the line is not ready.

| Spoken | Show it as |
|---|---|
| a country or place ("America", "India", "Mumbai") | its **flag** on a pole next to the object + a map position + a label plate; zoom to the place when it is named |
| a thing ("server", "key", "lock", "calendar") | one clear 3D icon with a plate (kit icons: rack, datacenter, padlock, key, calendar, bar, clock, folder, phone) |
| a number ("200 GB", "15,000 km", "millions") | a number plate, or the quantity itself (120 dots for "millions of gamers") |
| movement ("travels from America") | a beam / arrow with a packet that really moves along it, in the right direction and speed (slow = long curved red beam, fast = short green) |
| contrast ("too slow", "near you") | the bad version first (red, long), then undo it (beam snaps back) and show the good version (green, short) |
| an action ("one click") | a cursor, a click ring, the result (check mark + FAST plate) |
| a list ("three tricks") | numbered plates 1, 2, 3 appear on the words "one / two / three" |
| a negation ("not 200 GB again") | the same plate crossed with a red X |
| an emotion ("crashed", "calm") | a warning triangle / a calm "OK" plate, plus Tej's face and pose |
| the call to action ("follow") | a FOLLOW plate; "next video" = an icon of the next topic (padlock for encryption) |

Every visual **pops on the word** (use the Whisper word frames), never earlier or later by a second.

## 2. Flags (country shorthand)
- Build flags from the prop kit (pole = cylinder, stripes = boxes, stars = small spheres). **No real logos**, but national flags are fine.
- US: 7 red/cream stripes + navy canton with a grid of white dots. India: saffron / cream / green stripes + a navy ring (chakra).
- Put the flag **inside the same group as the object** (name prefix `MAP_Origin_Flag...`) so it pops and hides with it.

## 3. Shot craft for vertical Shorts (what worked, what failed)
- **Pace:** a new shot every 1.5-3 s (the Day 8 Short has 17 shots in 29.6 s). Cut on the word that changes the picture.
- **Lens rule:** whenever Tej is in frame, use 44-85 mm and pull the camera back. Wide lenses (22-30 mm) close to him stretch his body (owner complaint). Close-ups use 85 mm. Wide lenses only for scenery without Tej.
- **Earth-zoom opening:** start in orbit (satellite ring, stars), dive straight down onto the map; dots pop as you fall.
- **Orbit moves** around the hero object (the origin server, Mumbai) instead of straight pushes. **Macro inserts** (phone click, key into lock) give energy.
- **Follow the packet:** the camera rides along the beam from origin to user (shows distance without a number).
- **Impact shake** (aim noise 0.4+) on the moment of failure ("Too slow!"), **punch-in** (lens +20 % in 6 frames) on the hook word.
- **Portrait framing:** a landscape world map is a thin strip in a 9:16 frame. Never show the whole map for long: pan across the Americas, then Asia (the fan-out of copies is sequenced west -> east to match the pan). Extend the ocean plane and add a sky dome so the frame never shows black bars.
- **Presenter in the world:** Tej stands IN the map (giant) in front of it; the camera flies from him to the place being discussed.
- **Top-down shots hide plates and text** (they are vertical boards). Use steep-but-oblique or front macro angles for anything with words.
- **Tej must stay in frame while he moves:** key the camera to the walk window (anchor the camera key frames to the walk start/end), never leave him standing while the camera glides away.
- Retiming: **the voice is the master clock.** Place lines back to back (3-4 frame gaps), derive every shot cut and prop pop from word frames, never from guessed frame numbers.
- Reference style (2026 Reels guidance): 8-15 cuts per 30 s, map-zoom hook with labelled highlights, orbital camera moves, closing presenter shot. These are vendor-blog claims, so use them as rules of thumb, not data.

## 4. Mistakes to avoid (see lessons 85-97)
Motion blur smear on cuts, stretched characters, camera inside the sky dome (flat pink frame), hidden objects left over from an old keyed `hide_render`, props popping on proportionally scaled frames instead of word frames.


## See also
The `visual-first/` module extends this file with a silent comprehension test, an anticipation engine, a per-video retention map and an eight-test quality gate. Start at `visual-first/README.md`. The hook and energy map is in `templates/09-hook-and-energy-map.md`.
