# The one prompt (for the owner to paste into ChatGPT or any image tool)

How to use: fill the `[...]` slots once, paste the whole block, and then say "next" after each image. One image holding everything would be too small to trace, so the block asks for **five separate images, one after another**, all of the same original character. Save them as `01_INPUTS/1_turnaround.png` ... `5_background.png` and note the tool, date and the prompt in `inputs_log.md`. The skill does not generate images; you do, and you own the result: use only your own original character.

```
You are drawing production art for a 2D anime-style short film. Make ONE ORIGINAL character, not a copy of any existing character, real person, studio or named artist's style. Keep the SAME character, proportions and colours in every image. Produce FIVE separate images, one at a time; after each image stop and wait for me to say "next".

CHARACTER
Name: [Mika]. Age and build: [12 years old, small, 5.5 heads tall]. Face: [round face, big dark eyes, short bob hair]. Outfit: [yellow raincoat, blue shorts, red boots, red scarf]. Personality for acting: [shy but curious].
Palette (flat colours only, use exactly these): skin [#f2c9a5], hair [#2b2438], coat [#f2c230], shorts [#3a5ba8], boots [#c8402f], scarf [#c8402f], eyes [#3a2a22 with white highlight], mouth [#b5483f].
SETTING for image 5: [a rainy village bus stop at dusk: a wooden shelter, a bench, a puddle, a lamp post, hills in the distance].

STYLE RULES FOR IMAGES 1-4 (so I can trace them)
- Pure white background (#FFFFFF), nothing else in the image, no text, no labels, no numbers, no arrows, no frames, no signatures, no watermark.
- Clean uniform pure black outline (#000000), same thickness everywhere, no sketchy double lines.
- Flat colour fills only: no gradients, no soft shading, no shadows, no glow, no texture, no blur, no anti-aliased halos. Colours must match the palette.
- Every closed shape fully closed (no gaps in the outline). Eyes' white areas filled white.
- High resolution, at least 2048 pixels on the long side, lots of white space between items so they can be cut apart.
- Same proportions and same drawing style in every image.

IMAGE 1 - TURNAROUND: the full body standing, neutral relaxed pose, arms slightly away from the body, in four views side by side: front, three-quarter, side, back. Same height lines in all four.

IMAGE 2 - PARTS SHEET (for cut-out animation): the character taken apart and drawn as separate pieces, each piece COMPLETE (draw the hidden part too, as if nothing overlaps it), front view, in a loose grid with wide gaps: head with hair and ears but no eyes and no mouth; torso with coat; upper arm; lower arm with hand (one set; I will mirror it); upper leg; lower leg with boot (one set); scarf pieces; and the eyes: open, closed, happy arc, wide, looking left, looking right. Mouths: closed, small open, wide open, "oh", smile, frown. Hands: open, fist, pointing.

IMAGE 3 - EXPRESSIONS: head and shoulders only, front view, eight expressions in a grid: neutral, happy, sad, surprised, angry, scared, embarrassed, tired. Eyes, brows and mouth change; the head shape stays identical.

IMAGE 4 - WALK: side view, full body, four key poses of a walk cycle in a row (contact, down, passing, up) and two key poses of a run, all facing right, feet on the same ground line (draw no ground).

IMAGE 5 - BACKGROUND: the setting above as an anime background painting, 16:9, wide shot, painterly but clean, soft colours, no characters, no text, a clear open area in the lower middle where a character will stand, and a visible ground line. Then, if you can, the same background again as a NIGHT version with the lamp lit (second image), as image 5b.

After image 5 (and 5b) reply with a one-line list of the hex colours you actually used.
```

## Example filled test project (small, original)
"Mika waits at the bus stop in the rain, checks her wrist for a watch she does not have, hears the bus, smiles." About 8 seconds, three shots: wide (Mika enters and stands), close-up (blink, glance, small smile), wide (the bus lights sweep across her). Colour script: dusk for shots 1-2, night with the lamp lit for shot 3. This is the project used to test `/anime` on real generated art; log the result in `docs/TEST_REPORT.md`.

## Acceptance checklist (the skill checks your images against this before tracing)
White background, no text or labels, black closed outlines, flat colours that match the palette, each part complete and separated, same proportions in all views, hands and mouths present, resolution 2048 px or more, original character. A failed item means regenerate that image, not trace it.
