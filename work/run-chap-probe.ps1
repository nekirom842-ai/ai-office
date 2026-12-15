$ErrorActionPreference='Continue'
chcp 65001 | Out-Null
[Console]::OutputEncoding=[Text.Encoding]::UTF8
$OutputEncoding=[Text.Encoding]::UTF8
Set-Location 'C:\Users\hazam\ai-workspace'
New-Item -ItemType Directory -Force -Path 'runs' | Out-Null
Remove-Item -LiteralPath 'runs\chap-probe.done' -Force -ErrorAction SilentlyContinue
Get-Content -Raw -Encoding UTF8 'work\prompt-chap-probe.txt' | & 'C:\Users\hazam\AppData\Roaming\npm\codex.cmd' -a never exec --sandbox read-only --skip-git-repo-check -o 'work\chap-probe-report.md' - > 'runs\chap-probe.log' 2>&1
$code=$LASTEXITCODE
Set-Content -LiteralPath 'runs\chap-probe.done' -Value "exit=$code" -Encoding ascii
