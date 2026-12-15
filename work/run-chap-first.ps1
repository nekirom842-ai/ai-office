$ErrorActionPreference='Continue'
chcp 65001 | Out-Null
[Console]::OutputEncoding=[Text.Encoding]::UTF8
$OutputEncoding=[Text.Encoding]::UTF8
Set-Location 'C:\Users\hazam\ai-workspace'
New-Item -ItemType Directory -Force -Path 'runs' | Out-Null
Remove-Item -LiteralPath 'runs\chap-first.done' -Force -ErrorAction SilentlyContinue
Get-Content -Raw -Encoding UTF8 'work\prompt-chap-first.txt' | & 'C:\Users\hazam\AppData\Roaming\npm\codex.cmd' exec --sandbox read-only --skip-git-repo-check -o 'work\chap-first-report.md' - > 'runs\chap-first.log' 2>&1
$code=$LASTEXITCODE
Set-Content -LiteralPath 'runs\chap-first.done' -Value "exit=$code" -Encoding ascii
