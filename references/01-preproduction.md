# 01 · Pre-production: brief, story, script, high/low points

## 1. Intake (P0)

Ask, or infer and confirm, every item. Fill in `templates/01-brief.md`.

| Question | Why it matters |
|---|---|
| Format: Short/Reel (9:16, ≤ 60 s) or long-form (16:9, minutes)? | Resolution, caption position, pacing, render time |
| Purpose: channel promo, story, tutorial, recreating a reference? | Structure and call to action |
| Characters: which models, rigged or not, face system? | Animation approach |
| World: which environment, time of day, mood? | Lighting and polygon budget |
| Tone: funny, epic, devotional, calm? | Voice settings, music and SFX palette |
| Language of the voice and subtitles: English, Hindi, Telugu, bilingual? | ElevenLabs model (`eleven_multilingual_v2` handles Indian languages) and caption font |
| Single take or cuts allowed? | Default: single take (owner's rule) |
| Reference videos? | See `09` §Reference analysis |
| Deadline / quality: preview only, or final? | Final needs approval |

## 2. Script structure: Short (60 s)

The Ep01 structure, which worked:

| Time | Frames | Beat | Energy |
|---|---|---|---|
| 0–2 s | 1–48 | **Hook**: the most striking image (bike flying past a huge moon) plus a cold-open line | HIGH |
| 2–4 s | 49–96 | Freeze or record-scratch: "You're probably wondering how I got here." | drop |
| 4–9 s | 97–216 | Introduction: name, wave, honest self-deprecating line ("I don't know animation") | low-mid |
| 9–15 s | 217–360 | First conflict or gag ("NO!" slams down → jump/flip) | HIGH |
| 15–25 s | 361–600 | Tour of the world (cabin, campfire, moon) + the "laptop is crying" joke | mid |
| 25–30 s | 601–720 | Chaos peak (phonk drop, giant growth, spin) | PEAK |
| 30–38 s | 721–912 | Calm reset (lo-fi, walk to the studio): the emotional low point | LOW |
| 38–46 s | 913–1104 | Rhythm gag (chair spins on "No plan / No skills / Just vibes") + reveal (motorcycle) | rising |
| 46–52 s | 1105–1248 | Climax (bike, ramp, flight): music anthem | PEAK |
| 52–60 s | 1249–1440 | Landing + call to action (neon sign "NOT JUST TEJ / @notjusttej", point, "follow", wave, "See you in episode two") | warm |

Rules:
- **Alternate high and low** every 5–10 s. Never two peaks back to back without a breath.
- Lines are **short** (1–8 words). A line longer than ~3 s is split (`L18a/b/c`).
- Each line gets an **ID** (`L01`, `L04b`…), a delivery (stability, style) and whether the speaker
  is on camera (`on`: true/false). On-camera lines get lip-sync.
- Mark **anchor words** (`NO`, `motorcycle`, `follow`, `Tej`…) that must land on a visual beat.
  They become `WANT` anchors in `align_vo.py` and entries in `events.json`.
- Write the script in Markdown with: beat table, per-shot description, dialogue table, a
  high/low-points graph (ASCII is fine), SFX and music cues, and on-screen text.

## 3. Script structure: long-form story (see `11` for detail)

- 3 acts → chapters of 1–3 min → scenes → shots.
- Narration-led (one narrator voice), with character voices for dialogue.
- Every chapter has its own mini arc (setup → tension → turn), so it can be rendered and
  reviewed on its own.

## 4. High points and low points (the energy map)

Draw it before any audio work. Music, SFX density, camera speed and lighting all follow it.

```
energy
 PEAK |          █                █
 HIGH | █     █  █               ██
 MID  |  █ ██ ██ █    █   ██ ███ ██ █
 LOW  |   █         ██ ███          ██
      0s   10   20   30   40   50   60s
```

| Energy | Camera | Music | SFX | Light |
|---|---|---|---|---|
| PEAK | fast moves, arcs, low angles, motion blur | drop / anthem | impacts | saturated, party colours |
| HIGH | push-ins, orbits | groove + build | accents | warm, bright |
| LOW | slow dolly, long lens, static | lo-fi / pads / silence | ambience only | moonlight, soft |

## 5. Things that made the script better

- A **hook** in the first second, before any introduction.
- Self-deprecating honesty ("I don't know animation. Like… at all.") is more relatable than hype.
- **Rule of three** with a twist ("No plan. No skills. Just vibes.").
- The call to action is part of the story (the neon sign lights up on the word "Tej").
- A promise of the next episode at the end ("See you in episode two").
- Remove the "editing" talk from the script. The owner asked for the story only.

## 4b. Hook slots, the lowest point and the first frame (owner rules)

Fill `templates/09-hook-and-energy-map.md` **before** the beat sheet. The map is the skeleton the script hangs on.
1. **Frame 1 = a visual hook** (frozen/impossible figure + a number + a promise). Lock its camera once approved.
2. **Hook slots H1..Hn** at every peak, each with time, energy 1-10, and a description. Analytics later say which slot to move.
3. **One lowest point at ~65 %**: quiet, slow, close, no music, a teammate's one soft line. Then the payoff peak.
4. **Low points are not filler**: they carry the real-life comparison and the fix (the owner likes them).
5. **Complete but not complete**: teach 3 ideas fully, list what is left out, end with a recap picture and a tease.
6. Show the wave to the owner as a chart + HIGH/low badges on the storyboard cards. Approve it before building anything.
