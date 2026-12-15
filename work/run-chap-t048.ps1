$ErrorActionPreference='Continue'
chcp 65001 | Out-Null
[Console]::OutputEncoding=[Text.Encoding]::UTF8
$OutputEncoding=[Text.Encoding]::UTF8
Set-Location 'C:\Users\hazam\ai-workspace'
Set-Content -LiteralPath 'runs\t048-chap.done' -Value 'running' -Encoding ascii
Get-Content -Raw -Encoding UTF8 'work\prompt-chap-t048.txt' |
  & 'C:\Users\hazam\AppData\Roaming\npm\codex.cmd' exec -s read-only -c 'approval_policy="never"' -c 'windows.sandbox="unelevated"' --skip-git-repo-check -o 'work\t048-chap-report.md' - > 'runs\t048-chap.log' 2>&1
$code=$LASTEXITCODE
Set-Content -LiteralPath 'runs\t048-chap.done' -Value "exit=$code" -Encoding ascii
