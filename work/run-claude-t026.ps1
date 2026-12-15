$ErrorActionPreference='Continue'
chcp 65001 | Out-Null
[Console]::OutputEncoding=[Text.Encoding]::UTF8
$OutputEncoding=[Text.Encoding]::UTF8
Set-Location 'C:\Users\hazam\ai-workspace'
New-Item -ItemType Directory -Force -Path 'runs' | Out-Null
Remove-Item -LiteralPath 'runs\T026-dev.done' -Force -ErrorAction SilentlyContinue
$prompt=Get-Content -LiteralPath 'work\prompt-claude-t026.txt' -Encoding UTF8 -Raw
& 'C:\Users\hazam\.local\bin\claude.exe' -p $prompt --permission-mode acceptEdits > 'runs\T026-dev.log' 2>&1
$code=$LASTEXITCODE
Set-Content -LiteralPath 'runs\T026-dev.done' -Value "exit=$code" -Encoding ascii
Write-Output "claude-exit=$code"
