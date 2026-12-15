$ErrorActionPreference='Continue'
chcp 65001 | Out-Null
[Console]::OutputEncoding=[Text.Encoding]::UTF8
$OutputEncoding=[Text.Encoding]::UTF8
Set-Location 'C:\Users\hazam\ai-workspace'
Remove-Item -LiteralPath 'runs\chap-probe2.done' -Force -ErrorAction SilentlyContinue
Get-Content -Raw -Encoding UTF8 'work\prompt-chap-probe.txt' | & 'C:\Users\hazam\AppData\Roaming\npm\codex.cmd' -a never -s workspace-write exec --skip-git-repo-check -o 'work\chap-probe2-report.md' - > 'runs\chap-probe2.log' 2>&1
$code=$LASTEXITCODE
Set-Content -LiteralPath 'runs\chap-probe2.done' -Value "exit=$code" -Encoding ascii
