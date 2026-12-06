# Phase 1 Research Report

Checked: 2026-11-30, via the GitHub API (`gh api`). Stars, licences and push dates come from the API, not from third-party summaries. File trees were listed for `director-skills`, `film-studio-skills` and `screenwriting-skills`; only the `director-skills` provenance note and the `screenwriting-skills` README were read. The remaining repos were not opened beyond API metadata, so their entries say so. No code has been copied; copied code would need an entry in ATTRIBUTION.md.

## Candidates

| Repo | Stars | Licence | Last push | What the files show | Verdict |
|---|---|---|---|---|---|
| [jtydhr88/screenwriting-skills](https://github.com/jtydhr88/screenwriting-skills) | 2226 | MIT | 2026-11-24 | 27 skills (SKILL.md + reference.md), Claude plugin + Codex manifests. Bodies are in Chinese; answers follow the user's language. Distilled from craft books and scripts. | **Adapt ideas, do not vendor.** Install as a separate plugin if wanted for dialogue/character craft. Our `screenplay` knowledge stays in our own wording. |
| [0xhughs/director-skills](https://github.com/0xhughs/director-skills) | 25 | MIT | 2026-06-02 | Master SKILL.md routing to sub-skills (continuity bible, image prompting, video prompting, etc.) with references, templates, checklists, tests. Targets AI image/video generators. | **Adapt structure.** Its router + checklists + tests layout is a good model. Its prompt libraries target external generators, not Blender. |
| [machina-exm/film-studio-skills](https://github.com/machina-exm/film-studio-skills) | 189 | **none declared** | 2026-08-14 | 7 SKILL.md files (film-breakdown, shot-prompt, reference-board, asset-passport, stress-test, studio-init, setup). | **Reject for reuse** (no licence means no right to copy). Read for ideas only. |
| [Gregory-Esman/ai-film-pipeline](https://github.com/Gregory-Esman/ai-film-pipeline) | 16 | NOASSERTION | 2026-06-12 | Orchestrator + QC skills for Higgsfield video. Not opened. | **Reject** (licence unclear, tied to one paid tool). |
| [fibuladev/robotiko-v2](https://github.com/fibuladev/robotiko-v2) | 2 | NOASSERTION | 2026-11-17 | Git-native film pipeline with approval ledger. Not opened. | **Reject for reuse**; the approval-ledger idea matches what we already do. |
| [OpenMontageInc/OpenMontage](https://github.com/OpenMontageInc/OpenMontage) | 84531 | **AGPL-3.0** | 2026-11-16 | Agentic video production system (12 pipelines, 700+ files per its description). Not opened. | **Reject copying** (AGPL would force our skill open under AGPL). Reference only. |
| [MCKRUZ/ComfyUI-Expert](https://github.com/MCKRUZ/ComfyUI-Expert) | 95 | MIT | 2026-03-18 | Archived; ComfyUI-specific. | **Reject** (archived, unrelated stack). |
| [SamurAIGPT/Generative-Media-Skills](https://github.com/SamurAIGPT/Generative-Media-Skills) | 55 | MIT | 2026-09-29 | Skills that call the muapi.ai paid API. | **Reject** (paid external API, not Blender). |
| [ahujasid/blender-mcp](https://github.com/ahujasid/blender-mcp) (now `mcp-for-blender`) | 36451 | **GPL-3.0** (API; some web summaries say MIT, API wins) | 2026-11-29 | Blender socket add-on + MCP server. | **Not needed.** This machine already has a working `Blender` MCP server (execute code, screenshots, docs search). Do not add a second integration. |
| [VoltAgent/awesome-claude-code-subagents](https://github.com/VoltAgent/awesome-claude-code-subagents) | 26862 | MIT | 2026-11-02 | Collection of subagent `.md` files; no film agents. | **Use as format reference** for agent frontmatter only. |
| [benhardaway77/blender-mcp-skills](https://github.com/benhardaway77/blender-mcp-skills) | 5 | none declared | 2026-04-10 | Blender MCP prompt routing skills. | **Reject** (no licence). |

Not found: a repo that implements separate Claude Code subagents for a full film crew. Our design is therefore mostly original.

## Reuse inside this machine (no download)
`~/.claude/skills` already holds blender-director, camera-cinematography, lighting, lookdev, rendering, animation, rigging, character-artist, environment-artist, set-dressing, audio-designer, compositing, style packs. The new agents should **invoke these by name** instead of duplicating them.

## Audit of the existing skill (`video-blender`)
- Keep unchanged: owner rules 1-16, phases P0-P14, laptop-safety and render rules, refs 02-10, 12, 15, scripts, ep04 pipeline.
- Overlaps to reconcile: ref 01 and 14 (script) vs new short-form writers; ref 11 (long-form) vs film mode; ref 13 (script to screenplay, director's breakdown) vs new screenwriter/director agents (new agents should build on 13, not replace it); ref 16 + template 09 (show everything you say, hook/energy map) vs the new silent-comprehension module (extend 16, reference template 09 from `retention_map`).
- Conflicts to resolve in the router:
  1. Rule 4 (single long take by default) vs film mode, which needs cuts. Resolution: Mode A may cut, but only with owner approval at the shot-list gate; Mode B keeps rule 4.
  2. Rule 6b (no paid audio without permission) applies to every new agent; sound/music agents plan only.
  3. SKILL.md is already ~17 KB; the router must shrink it by moving no content out except by link, never by deleting rules.
- Subagents: Claude Code loads them from `~/.claude/agents` or `<project>/.claude/agents`, not from inside a skill folder. We keep the source in `agents/` and install with a script.

## Proposed architecture
As in the approved plan. Naming: skill name stays `video-blender`; new agents use prefix `vb-` (e.g. `vb-film-director`) to avoid collisions with existing agents.

## Open issues for approval
1. Write 25 agents (15 film + 10 content) now, or ship the 6 core film agents first and add the rest in Phases 2 and 4 as planned. Plan says the latter.
2. Cinema library will rely on my own film knowledge plus web sources fetched in Phase 3, flagged as established craft vs interpretation.
