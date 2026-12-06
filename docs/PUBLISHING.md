# Publishing to GitHub

Nothing has been published. These are notes for when the owner decides to.

## Decide first
1. **Licence.** None is chosen. The existing scripts and references are the owner's work; pick a licence deliberately (for example MIT for permissive reuse, or all rights reserved by leaving it out). Do not adopt a licence from a research repo. Add a `LICENSE` file once decided.
2. **What is public.** The pipeline files describe a personal channel ("NotJustTej"), the owner's laptop paths and an episode tracker. Review `SKILL.md`, `references/00`, `10`, `12`, `15` and `scripts/ep04_pipeline/` and remove or generalise anything private before publishing.
3. **Secrets.** A scan for common key patterns found none, but scan again right before publishing. Keys must stay in environment variables.
4. **Backups.** `SKILL_backup_*.md` files are working backups; leave them out of a public repo (add to `.gitignore`).

## Suggested layout of the repository
The skill folder as it is, with `README.md`, `LICENSE`, `ATTRIBUTION.md` and `docs/` at the root. Add a `.gitignore` for `SKILL_backup_*.md`, `__pycache__/`, renders and audio.

## Steps (only on the owner's explicit request)
```powershell
cd D:\Blender_Skills_for_Video
git init
git add -A
git status
```
Review the list, then commit and create the remote repository yourself or ask Claude to do it, naming the repository, its visibility (private or public) and the account. Creating a public repository and pushing are outward-facing actions and need an explicit yes.

## Claude Code plugin option
To distribute as a plugin, add a `.claude-plugin/plugin.json` and move agents and skills into the plugin layout. This has not been done or tested.

## After publishing
Credit third-party work in `ATTRIBUTION.md`, keep `research/RESEARCH_REPORT.md` dated, and re-check licences of any repo you start to reuse.
