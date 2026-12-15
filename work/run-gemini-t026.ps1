$ErrorActionPreference='Continue'
chcp 65001 | Out-Null
[Console]::OutputEncoding=[Text.Encoding]::UTF8
$OutputEncoding=[Text.Encoding]::UTF8
Set-Location 'C:\Users\hazam\ai-workspace'
New-Item -ItemType Directory -Force -Path 'runs' | Out-Null
Remove-Item -LiteralPath 'runs\T026-research.done' -Force -ErrorAction SilentlyContinue
$prompt=Get-Content -LiteralPath 'work\prompt-gemini-t026.txt' -Encoding UTF8 -Raw
& 'C:\Users\hazam\AppData\Local\agy\bin\agy.exe' -p $prompt --dangerously-skip-permissions --model gemini-4-hydrogen-high > 'runs\T026-research.log' 2>&1
$code=$LASTEXITCODE
Set-Content -LiteralPath 'runs\T026-research.done' -Value "exit=$code" -Encoding ascii
