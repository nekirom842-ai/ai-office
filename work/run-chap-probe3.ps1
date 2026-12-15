$ErrorActionPreference='Continue'
chcp 65001 | Out-Null
[Console]::OutputEncoding=[Text.Encoding]::UTF8
$OutputEncoding=[Text.Encoding]::UTF8
Set-Location 'C:\Users\hazam\ai-workspace'
Remove-Item -LiteralPath 'runs\chap-probe3.done' -Force -ErrorAction SilentlyContinue
Get-Content -Raw -Encoding UTF8 'work\prompt-chap-probe.txt' | & 'C:\Users\hazam\AppData\Roaming\npm\codex.cmd' -a never -s read-only -c 'windows.sandbox="unelevated"' exec --skip-git-repo-check -o 'work\chap-probe3-report.md' - > 'runs\chap-probe3.log' 2>&1
$code=$LASTEXITCODE
Set-Content -LiteralPath 'runs\chap-probe3.done' -Value "exit=$code" -Encoding ascii
