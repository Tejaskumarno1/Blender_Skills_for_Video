# Installs the /anime slash command stub (anime/SKILL.md) to the Claude Code user skills folder.
# Usage: powershell -File install_anime_command.ps1
$sd = Join-Path $HOME ".claude\skills\anime"
New-Item -ItemType Directory -Force $sd | Out-Null
Copy-Item (Join-Path $PSScriptRoot "anime\SKILL.md") (Join-Path $sd "SKILL.md") -Force
Write-Host "installed /anime skill stub to $sd"
