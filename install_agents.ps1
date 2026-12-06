# Copies the vb-* subagent definitions to the Claude Code user agents folder.
# Usage: powershell -File install_agents.ps1 [-Project <path>]  (project install goes to <path>\.claude\agents)
param([string]$Project = "")
$src = Join-Path $PSScriptRoot "agents"
$dest = if ($Project) { Join-Path $Project ".claude\agents" } else { Join-Path $HOME ".claude\agents" }
New-Item -ItemType Directory -Force $dest | Out-Null
$files = Get-ChildItem $src -Recurse -Filter "vb-*.md"
foreach ($f in $files) { Copy-Item $f.FullName (Join-Path $dest $f.Name) -Force; Write-Host "installed $($f.Name)" }
Write-Host "$($files.Count) agents installed to $dest"
