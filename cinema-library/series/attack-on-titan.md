# Attack on Titan (series study)

Scope: the anime adaptation (2013-2023, four seasons) of Hajime Isayama's manga. Evidence labels as elsewhere: [S] sourced (search-result summary, see `sources.md`; mostly snippets, some weak), [K] general knowledge, [I] my interpretation. Date researched 2026-12-02. This is a study of how problems were solved, not a template to copy.

## Who made it (credits differ slightly between sources: check an official staff list before quoting)
- Seasons 1-3 animated by Wit Studio; season 4 (The Final Season) by MAPPA [S, Wikipedia, Anime News Network].
- Tetsuro Araki directed season 1 and was chief director on seasons 2-3 with Masashi Koizuka directing; for the final season Yuichiro Hayashi is credited as director, with Jun Shishido as chief director in some sources [S, with a source disagreement].
- Music: Hiroyuki Sawano for seasons 1-3; Kohta Yamamoto and Sawano for season 4 [S, Wikipedia].

## Principles worth taking
1. **Scale is a reveal, not a size.** The Colossal Titan appears above the wall; the horror comes from an image that changes what the audience believes about the world [K]. Lesson: one early image that resets the scale of the story, shown simply, before any explanation.
2. **A camera that moves with the character.** CG was used for the omni-directional mobility gear scenes from the early seasons so the camera could swing and move along with the characters [S, weak: forum-quality summary of a trade article]. Lesson: for fast traversal, put the camera on the action's path instead of cutting between static angles.
3. **2D character acting on 3D space.** Reviewers praise sequences that blend 3D background or camera work with hand-drawn character animation; fan opinion on CG titans and CG-heavy fights is split [S, anecdotal]. Lesson: a hybrid is a style decision; the join must be controlled (shared lighting, line weight, motion blur) or it reads as two films.
4. **Plant early, pay late.** The story hints at hidden identities long before the reveal (a near-transformation at a castle; early hints among the recruits) [S, weak: TV Tropes and listicles]. [I] Lesson for a short film: the object or gesture that pays off at the end must be planted early and shown plainly once, so the audience recognises it when it returns.
5. **Silence before the peak.** A 2018 conference paper on Sawano's music for the series reports a shared structure in which the music fades out before the most exciting scene and silence comes [S, academic: Kuching conference paper]. Lesson for the audio plan: pull the music out one beat before the highest image rather than swelling over it.
6. **Long-term plotting.** Commentators praise how many long threads were woven into a clean narrative and argue the ending was planned from the start [S, weak]. [I] Treat the "planned from the start" claim as unproven.
7. **Dread from a limited toolset.** [I] The early seasons keep the threat simple (a few rules about what titans do) and spend the effort on fear, pursuit and loss, not on explaining the system. Lesson: constrain the world to a few rules and play them hard.

## Not found, not claimed
- No sourced analysis of episode-ending cliffhangers was found. Do not state a rule such as "every episode ends on a reveal" from this study; if the owner wants a series rhythm study, it needs a further search or the owner's own notes.
- No technical breakdown of rigs or measured scale (the one article about scale was returned without its body text).
- Audience data, ratings and sales: not researched.

## Apply to an original film or series
- Open with one image that resets the audience's sense of scale or danger, then withhold the explanation.
- Plant the payoff object in the first third and show it once, plainly.
- Put the camera on the path of fast action; keep slow scenes locked.
- Drop the music before the peak image; let one real sound carry it.
- For a recurring content series keep the rules of the world few and fixed (`series_bible.md`), and let each episode change one thing.

## Do not copy
Titan designs, the mobility gear, named characters and their reveals, specific twists, Sawano's themes, the wall as a setting.

## Blender translation
Camera on a Follow Path or Track To constraint parented to a moving empty for traversal shots; a 24-35 mm lens low to the ground with a small foreground object for scale; retime keys for slow-motion; for the hybrid look the installed `anime-style` and `manga-style` skills (toon shading, hard colour breaks, line art) over 3D sets; sound planned in `sound_design.md` with an explicit silence beat before the peak.
