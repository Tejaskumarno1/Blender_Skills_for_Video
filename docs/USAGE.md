# Usage

## Choose a mode
| You want | Say | Entry point |
|---|---|---|
| A Short or episode in the NotJustTej style | "make an episode about ..." | `SKILL.md` sections 1-7 (unchanged pipeline) |
| A short film, animated movie or trailer | "start a film project: ..." | `film/PROTOCOL.md` |
| A Reel, Short, vlog, ad or long-form video as content | "plan a Reel about ..." | `content/PROTOCOL.md` and `visual-first/README.md` |

The main Claude session is the Executive Producer. It restates your request, waits for a yes, creates the project folder from `templates/film/PROJECT_TREE.md`, then delegates one document to one agent at a time.

## Film project, step by step
1. Give the title, length, format, tone and whether the screenplay is faithful (A), significantly adapted (B) or original (C).
2. G1 approve the brief. The screenwriter writes `story_analysis.md` and `screenplay.md`; the story editor reviews. G2 approve.
3. The director writes `director.md`. G3 approve.
4. Character designer, production designer, set designer, art director produce their documents. G4 and G5 approve.
5. Cinematographer, storyboard artist and animation director produce the shot list, storyboard and animation plan. G6 approve (cuts are approved here).
6. Production manager builds the breakdowns and schedule. G7 approve, then the Blender TD builds previews.
7. Post supervisor plans editing, sound, grade and delivery. G8 approve before any final render or paid audio.

At each gate the agent that owns the document writes it, and nothing approved is changed without your yes. Changes are written as `_proposed` versions and logged.

## Content project, step by step
Brief and strategy (C1), research and script or beat sheet (C2), shot-by-shot, retention map and silent test (C3), animatic and the eight-test quality gate (C4), edit plan and audio plan (C5), your review (C6), final render (C7), publishing plan and analytics review (C8). A video that fails the quality gate returns to the script or shot plan.

## Talking to a specific agent
Ask for it by name, for example "use vb-film-director to review my storyboard" or "run vb-retention-analyst on this shot list". Agents are limited to their own documents.

## What the agents will not do without your yes
Generate voice, SFX or music (paid), start a final render, post or schedule anything, change an approved document, or delete original files.

## Cinema library and visual-first module
Load one file at a time: `cinema-library/techniques/NN-*.md` for a craft question, `cinema-library/directors/*.md` for a director study, `visual-first/*.md` for silent comprehension and the quality gate. Evidence labels: [S] sourced, [K] general knowledge, [I] interpretation.

## Example
`examples/the_ninth_cup/` is a test project (see `docs/TEST_REPORT.md`).
