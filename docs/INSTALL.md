# Install

## Requirements
- Claude Code (desktop app or CLI) with skills and subagents support.
- Blender with the Blender MCP server and add-on connected, for any build or render step. Planning documents work without Blender.
- Python 3 for `scripts/lint_agents.py` and the existing pipeline scripts. Other pipeline needs (ElevenLabs key, faster-whisper, OpenCV) are listed in `references/12-tools-and-setup.md`. No key is stored in this folder; keys come from environment variables.

## 1. Put the skill where Claude Code finds it
Keep the folder at `D:\Blender_Skills_for_Video`. To make it a global skill, copy or link it as `~/.claude/skills/video-blender` (the skill name in `SKILL.md` is `video-blender`). To use it in one project only, place it in `<project>/.claude/skills/video-blender`.

## 2. Install the agents
Subagents are loaded from an agents folder, not from inside a skill. Run:

```powershell
powershell -NoProfile -File D:\Blender_Skills_for_Video\install_agents.ps1
```

This copies the 29 `vb-*` agents from `agents/film`, `agents/content` and `agents/anime` to `~/.claude/agents`. The `/anime` slash command is a separate, optional step: `powershell -File install_anime_command.ps1` copies `anime/SKILL.md` to `~/.claude/skills/anime/`. For one project only:

```powershell
powershell -NoProfile -File D:\Blender_Skills_for_Video\install_agents.ps1 -Project D:\MyFilm
```

Start a new Claude Code session afterwards. Agents are read at session start.

## 3. Check the setup
```powershell
python -I D:\Blender_Skills_for_Video\scripts\lint_agents.py
```
It checks frontmatter, names, agent cross-references and file paths. It does not test the agents' behaviour.

## 4. Blender
Start Blender, enable the MCP add-on and start its server. If a Blender step reports it cannot connect to localhost:9876, the server is not running. The film and content agents still produce documents without it.

## Updating agents
Edit the source in `agents/`, then run `install_agents.ps1` again.
