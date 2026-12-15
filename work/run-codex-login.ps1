$ErrorActionPreference='Continue'
chcp 65001 | Out-Null
[Console]::OutputEncoding=[Text.Encoding]::UTF8
$OutputEncoding=[Text.Encoding]::UTF8
Set-Location 'C:\Users\hazam\ai-workspace'
New-Item -ItemType Directory -Force -Path 'runs' | Out-Null
Remove-Item -LiteralPath 'runs\codex-login.done' -Force -ErrorAction SilentlyContinue
& 'C:\Users\hazam\AppData\Roaming\npm\codex.cmd' login --device-auth > 'runs\codex-login.log' 2>&1
$code=$LASTEXITCODE
Set-Content -LiteralPath 'runs\codex-login.done' -Value "exit=$code" -Encoding ascii
