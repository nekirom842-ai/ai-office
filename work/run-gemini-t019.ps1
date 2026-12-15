$ErrorActionPreference='Continue'
chcp 65001 | Out-Null
[Console]::OutputEncoding=[Text.Encoding]::UTF8
$OutputEncoding=[Text.Encoding]::UTF8
Set-Location 'C:\Users\hazam\ai-workspace'
New-Item -ItemType Directory -Force -Path 'runs' | Out-Null
Remove-Item -LiteralPath 'runs\T019-research.done' -Force -ErrorAction SilentlyContinue
$deadline=(Get-Date).AddMinutes(120)
while (-not (Test-Path -LiteralPath 'runs\T019-dev.done') -and (Get-Date) -lt $deadline) { Start-Sleep -Seconds 20 }
$prompt=Get-Content -LiteralPath 'work\prompt-gemini-t019.txt' -Encoding UTF8 -Raw
& 'C:\Users\hazam\AppData\Local\agy\bin\agy.exe' -p $prompt --dangerously-skip-permissions --model gemini-4-hydrogen-low > 'runs\T019-research.log' 2>&1
$code=$LASTEXITCODE
Set-Content -LiteralPath 'runs\T019-research.done' -Value "exit=$code" -Encoding ascii
