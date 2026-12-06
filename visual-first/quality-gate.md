# Visual Quality Gate (before final editing)

Run all eight tests on the animatic or the preview. If any fails, revise the visual storytelling first. Do not move to final editing, sound or captions on a video that failed.

| # | Test | Pass condition | How to run |
|---|---|---|---|
| 1 | Silent comprehension | All seven questions answered from picture (`silent-comprehension-test.md`) | Watch with audio off |
| 2 | First-three-seconds hook | Within about the first three seconds the viewer sees an interesting situation, contradiction, mystery or action. "Three seconds" is a working guide, not a platform rule | Watch only the first 3 s; write what a stranger would think is happening |
| 3 | Visual continuity | Same characters, costumes, props, lighting direction and screen direction across cuts; no jumps that were not planned | Step through cuts; use `scripts/qa/` jump detector |
| 4 | Character intention | The viewer can tell what the character wants in every scene, and actions follow from it | Per scene, write the want; check it is visible |
| 5 | Anticipation and payoff | Each anticipation point is answered; the payoff satisfies the original curiosity | Walk `retention_map.md` row by row |
| 6 | Unnecessary-shot | Every shot has a narrative purpose; removing it would lose information, progress or feeling | Try deleting each shot; if nothing is lost, remove it |
| 7 | Mobile-screen readability | Subjects and text are readable at phone size; text sits on plates; safe areas respected | View on a phone or at 360 px wide; check platform UI overlap zones |
| 8 | Ending satisfaction | The last image or beat feels complete or loops cleanly; no abrupt stop | Watch the last 5 s without sound, then with |

## Report
Write `quality_gate_v<N>.md` with each test, result (Pass, Fail), evidence (shot IDs, timestamps), and the exact revision needed. Do not say "reviewed every frame" after sampling (SKILL.md rule 14). State what was actually checked.

## After a fail
1. Fix the story beat, not just the polish.
2. Update `retention_map.md` and the shot-by-shot record.
3. Re-run the failed tests and any test the change could affect.
4. Record the version and the change.

## Limits
Passing the gate means the story is clear and well built. It does not predict views or retention. Never state expected percentages.
