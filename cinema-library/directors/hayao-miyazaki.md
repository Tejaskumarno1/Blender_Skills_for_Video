# Hayao Miyazaki and Studio Ghibli (study)

Films named here, each seen in search results: My Neighbor Totoro, Spirited Away, Princess Mononoke, Howl's Moving Castle, Ponyo, The Boy and the Heron. Labels: [S] sourced (search-result summaries, see Sources; mostly secondary), [K] general knowledge, [I] my interpretation. Researched 2026-12-02 with four searches; no page was opened in full, so every [S] rests on a snippet or summary.

## Principles worth taking
1. **Deliberate emptiness (ma).** Miyazaki is reported, in a 2002 interview with Roger Ebert, as defining ma as emptiness placed on purpose, and as clapping to show that the gap between claps is the ma [S, via secondary sites repeating the interview; the interview text itself was not retrieved]. He is quoted as saying "The time in between my clapping is Ma." Lesson: a quiet beat is a designed unit with a length, not leftover time.
2. **Quiet everyday action carries feeling.** Commentators cite scenes of gazing at a river, riding a train in silence, or sharing a meal, which do not push the plot [S, weak: essays and blogs]. [I] The audience learns the character from how they do small things.
3. **Story found while drawing.** In a 2002 Midnight Eye interview he is reported to say the story is not finished when production starts and develops as he draws storyboards (called e-konte at Ghibli); he has called this way of working dangerous [S, interview summarised by trade and blog sources]. Animator Takeshi Honda, on The Boy and the Heron, described work and drawing proceeding in tandem rather than a fully storyboarded film [S, The Ringer]. Lesson: boards are a thinking tool, but see the warning below for a small team.
4. **Image boards before boards.** Image boards are loose pictures that prepare a work, separate from continuity storyboards [S, weak: Animation Obsessive and a quoted account]. Lesson: paint the mood and a few key frames before fixing a shot list.
5. **Food and small physical detail drawn with love.** Ghibli's food is said to come from meals Miyazaki himself enjoyed [S, Creative Bloq]; Dazed praises details such as shaking twigs on a broomstick and a wobbling cake. A trade piece credits wind in backgrounds and weight in small motions for liveliness [S, weak: bdnews24]. Lesson: give one ordinary object a specific, weighty, appetising motion.
6. **Sound treated shot by shot.** Hisaishi recalled Miyazaki being very particular about individual sounds on Totoro [S, search summary of an interview]; an academic abstract argues Japanese film's taste for silence led to sparse, asynchronous scoring, including Hisaishi's Miyazaki scores [S, academic abstract, not read in full]. Hisaishi is reported as refusing directors who use music only to underline sound effects [S]. Lesson: music is a partner to the picture, not a blanket over it.
7. **Few contrasts, no constant peak.** Ebert is quoted secondhand saying constant tension numbs the audience [S, weak]. [I] Alternate intensity with calm so the loud moment lands.

## Not found, not claimed
- No sourced detail on how wind, water or smoke is drawn (the one source with technique claims on steam and blur could not be verified and was not used).
- No primary Miyazaki statement on silence in the sound mix; the silence claim in item 6 is Hisaishi/academic, not Miyazaki's own words.
- No frame counts, timings or durations for ma; no measured pause lengths.
- The full Ebert and Midnight Eye interviews were not retrieved; only fan, blog and trade summaries of them.

## Apply to an original film
- Write the quiet beats into the shot list on purpose (a held shot of a kettle, a hand on a door), with a planned length.
- Pick one ordinary action (eating, pouring, hanging washing) and give it a signature motion.
- Keep music out of at least one emotional beat and let a real sound (wind, cup, footstep) carry it.
- Make image-board frames for mood and key moments first; lock the shot list after.
- Alternate calm and intensity; do not run every scene at the same pitch.

## Do not copy
Totoro, soot sprites, the bathhouse, Ghibli character designs, specific food scenes and recipes, Hisaishi's themes, named compositions, the studio's colour scripts.

## Blender translation
Held static camera on a locked tripod empty for ma shots; Depth of Field with a slow focus pull; wind via a Wind force field or noise-driven Shape Keys on grass and cloth, kept small; liquids by Mantaflow or a cheap shader-driven surface; food and everyday props with soft bevelled forms and slow secondary motion (overlap, settle) on a few keys; toon or painterly look via the installed `painterly-style`, `anime-style` and `cozy-wholesome-mood` skills; pauses and silence logged in the cue sheet (`audio-designer`), with one real foley sound per quiet beat.

## What does not translate to Blender
- Hand-drawn texture: the line wobble, painted backgrounds and drawn imperfection are not produced by 3D shading; a toon or painterly shader approximates the look but not its source. [K]
- Frame-by-frame life: each drawing is a decision by an animator, and Ghibli's liveliness is attributed to that, including reported weight in small motions [S, weak]. Interpolated keys and simulations are smoother and more uniform; a small film must key sparse poses by hand and accept less richness.
- Story-by-drawing needs a large, trusted team and long schedule [I]; a small Blender project should lock a short beat sheet before building assets, because late changes cost modelling, rigging and render time.

## Sources
All searched 2026-12-02. Reliability notes cover what I could see (search summaries only).
- https://www.rogerebert.com/interviews/hayao-miyazaki-interview : ma definition and clapping (Ebert, 2002). Reliability: high as a primary interview, but only reached via the summary; wording confirmed through repeated secondary quotes.
- https://www.finaldraft.com/blog/hayao-miyazaki-says-ma-is-an-essential-storytelling-tool : ma as storytelling tool. Medium-low, trade blog.
- https://medium.com/@nayeonpark/ma-the-best-moments-in-a-studio-ghibli-film-are-silent-27210e215b21 and https://abeckoningworld.substack.com/p/the-mysterious-power-of-ma-in-storytelling : quiet-scene examples. Low, personal essays.
- https://www.creativebloq.com/art/animation/quote-of-the-day-by-hayao-miyazaki-its-a-dangerous-way-to-make-an-animated-film-and-i-wish-it-could-be-different-we-never-know-where-the-story-will-go-but-we-just-keep-working-on-the-film-as-it-develops : "dangerous" way of working. Medium, design-trade site quoting an interview.
- https://www.theringer.com/2023/12/13/movies/the-boy-and-the-heron-hayao-miyazaki-takeshi-honda-animation : Honda on work in tandem with the boards. Medium-high, journalism quoting an animator.
- https://www.slashfilm.com/865373/studio-ghiblis-scripting-process-is-practically-nonexistent and https://animationobsessive.substack.com/p/the-image-boards-of-hayao-miyazaki : scripting and image boards. Medium (film and animation-history outlets); snippets only.
- https://creativebloq.com/news/studio-ghibli-food and https://www.dazeddigital.com/artsandculture/article/36294/1/all-the-studio-ghibli-food-wed-love-to-eat-what-it-means : food animation. Medium-low, general-audience press.
- https://bdnews24.com/film/rfnufoi77g : wind and weight in motion. Low, general press.
- https://www.proquest.com/docview/1476396384/abstract/74B1CE293E5045CBPQ/1 : academic abstract on sparse scoring in Hisaishi's Miyazaki scores. Medium-high (scholarly), abstract only.
- https://www.scmp.com/lifestyle/arts-entertainment/article/1783245/composer-joe-hisaishi-how-score and https://kotaku.com/composer-joe-hisaishi-describes-his-creative-process-1841442868 : Hisaishi on working with directors and Totoro sound detail. Medium, press interviews; reached via summary.
