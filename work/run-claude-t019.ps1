$ErrorActionPreference='Continue'
chcp 65001 | Out-Null
[Console]::OutputEncoding=[Text.Encoding]::UTF8
$OutputEncoding=[Text.Encoding]::UTF8
Set-Location 'C:\Users\hazam\ai-workspace'
New-Item -ItemType Directory -Force -Path 'runs' | Out-Null
Remove-Item -LiteralPath 'runs\T019-dev.done' -Force -ErrorAction SilentlyContinue
$deadline=(Get-Date).AddMinutes(90)
while (-not (Test-Path -LiteralPath 'runs\T018-dev.done') -and (Get-Date) -lt $deadline) { Start-Sleep -Seconds 20 }
$prompt=Get-Content -LiteralPath 'work\prompt-claude-t019.txt' -Encoding UTF8 -Raw
& 'C:\Users\hazam\.local\bin\claude.exe' -p $prompt --permission-mode acceptEdits --model haiku --effort low > 'runs\T019-dev.log' 2>&1
$code=$LASTEXITCODE
Set-Content -LiteralPath 'runs\T019-dev.done' -Value "exit=$code" -Encoding ascii
