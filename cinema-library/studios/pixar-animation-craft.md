# Pixar animation craft (studio study)

Scope: Pixar shorts and features as a model for the craft of a short 3D animated film. Evidence labels: [S] sourced (search-result summaries only, no full pages read), [K] general knowledge, [I] my interpretation. Date researched 2026-12-02. Already covered elsewhere and not repeated: the WALL-E / Chaplin / Keaton silent-comprehension notes in `visual-first/research-notes.md`.

## Principles worth taking
1. **Silent storytelling is a design constraint, not a gimmick.** Stanton is reported as saying that dropping dialogue removes something to hide behind and pushes the acting and music to carry the story [S, secondary report of an interview]. WALL-E's sound designer preferred "nonverbal" to "silent" [S]. [I] Lesson: write the film so each beat is an action with a visible cause and effect, then add sound as texture, not explanation.
2. **"2+2": give the audience the parts, not the sum.** Stanton and Bob Peterson are credited with this idea of showing halves and letting viewers assemble the whole [S, weak: Wikipedia summary; no primary interview found]. Lesson: show two facts and let the viewer infer the third.
3. **Story rules from a Pixar storyboard artist.** Emma Coats posted 22 rules in 2011 (two cited: admire a character for trying more than for succeeding; find the essence of the story and its most economical telling) [S, via reprints; wording differs between copies]. [I] These are one artist's tweets, not official studio doctrine.
4. **Squash and stretch, anticipation, timing, arcs, exaggeration, secondary action, appeal** are the principles John Lasseter applied to 3D in his 1987 SIGGRAPH paper, tied to *Luxo Jr.* (1986) [S, paper hosted on university course sites; read only through summaries]. Squash and stretch conveys mass and rigidity by deforming shape during action [S]. Appeal is tied to design, simplicity and behaviour; the lamps read as childlike through behaviour [S].
5. **Character without a face.** [K] Luxo Jr. and WALL-E carry emotion through a head tilt, a pause and where the "eyes" point. Lesson: sell thought by the direction of attention, then the reaction, then the action.
6. **Silhouette and eyeline.** [K] A pose should read as a flat black shape; the audience follows eyelines to what matters. [S] sources searched did not cover these; treat as common animation teaching, not a Pixar quotation.
7. **Staging for readability.** [K] One idea per shot, clear foreground/midground/background separation, the actor's face or key prop lit and uncluttered, camera held still while the viewer reads.
8. **Story reel before animation.** Story artists draw boards; editorial cuts them in sequence with scratch voice, music and effects, adds timing, and the director gives notes, sometimes sending a sequence back several times [S, Frame.io, Bordwell, book listing "Making the Cut at Pixar"]. Editorial is involved from the start [S]. Lesson: judge story, length and clarity in a timed reel before any expensive animation or render.

## Not found, not claimed
- No verbatim primary Stanton passage on "2+2" or on the opening act; no exact silent running time (sources disagree, 30 vs 35 minutes).
- Nothing sourced on silhouette, eyelines or staging as Pixar-stated rules.
- Pixar's own publications (e.g. Pixar in a Box lessons, Pixar Story Spine material) were not read. Reel durations and board counts quoted in secondary pages are not repeated here.
- Pixar short-film-specific production practices beyond *Luxo Jr.*: not researched.

## Apply to an original film
- Write the film as a string of readable actions; test by watching the animatic muted.
- Pick one thing the character wants and show visible effort against an obstacle.
- Make the animatic (stills with timing) first; cut and re-cut it, and only then block animation.
- Give each main character a distinct silhouette and one signature way of looking at things.
- Use squash and stretch on soft or cartoon bodies, and anticipation before each big move.

## Do not copy
Characters (lamps, WALL-E, EVE), specific gags and sequences, the junk-world setting, story rules text verbatim, Pixar designs and music.

## Blender translation
- Animatic: a storyboard sequence on the Video Sequencer (stills plus timed text and scratch audio), or Grease Pencil boards with camera markers via `Bind Camera to Markers`.
- Silhouette check: temporary black Emission/Holdout material or Workbench flat colour with a white world, render stills of key poses.
- Squash and stretch: Lattice or Shape Keys or scale keys on a control bone with volume-preserving scaling; Graph Editor for overshoot and settle.
- Eyelines and attention: Track To / Damped Track constraint on the eye or head toward a target empty, keyed to change target on the beat.
- Staging: one-light key plus rim, long lens for isolation, depth of field with a focus empty; keep the camera static while viewers read.

## Sources
Searched 2026-12-02 (WebSearch, summaries only; no page read in full).
- https://www.nyfa.edu/student-resources/pixars-rules-for-great-storytelling/ and https://gizmodo.com/the-22-rules-of-storytelling-according-to-pixar-5916970 : the 2011 Coats rules. Reliability: moderate (reprints of tweets; wording varies).
- https://en.wikipedia.org/wiki/Andrew_Stanton and https://filmfreeway.com/articles/andrew-stanton-on-the-art-of-the-story/ : "2+2" attribution. Reliability: weak to moderate (secondary).
- https://www.hollywoodreporter.com/news/wall-e-took-uphill-path-122930 and https://editorial.rottentomatoes.com/article/exclusive-the-world-of-walle : WALL-E first act, Burtt's "nonverbal" remark, Stanton comment on dialogue. Reliability: moderate (press).
- https://blog.frame.io/2018/06/18/making-incredibles-2/ , https://www.davidbordwell.net/blog/2008/04/10/a-glimpse-into-the-pixar-kitchen/ , https://www.oreilly.com/library/view/making-the-cut/9781000575170/xhtml/chapter2.xhtml : boards, story reel and editorial process. Reliability: moderate (trade article, film scholar's blog, book chapter listing).
- https://courses.cs.washington.edu/courses/cse557/08wi/projects/animator/linkedItems/lasseter.pdf and https://history.siggraph.org/?p=116057 : Lasseter 1987 paper (principles, Luxo Jr.). Reliability: high for the paper's existence and title; content known only from summaries here.
