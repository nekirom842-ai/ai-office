$ErrorActionPreference='Continue'
chcp 65001 | Out-Null
[Console]::OutputEncoding=[Text.Encoding]::UTF8
$OutputEncoding=[Text.Encoding]::UTF8
Set-Location 'C:\Users\hazam\ai-workspace'
Remove-Item -LiteralPath 'runs\chap-check-t029.done' -Force -ErrorAction SilentlyContinue
Get-Content -Raw -Encoding UTF8 'work\prompt-chap-check.txt' | & 'C:\Users\hazam\AppData\Roaming\npm\codex.cmd' exec --skip-git-repo-check -o 'work\chap-check-t029-report.md' - > 'runs\chap-check-t029.log' 2>&1
$code=$LASTEXITCODE
Set-Content -LiteralPath 'runs\chap-check-t029.done' -Value "exit=$code" -Encoding ascii
