$ErrorActionPreference='Continue'
chcp 65001 | Out-Null
[Console]::OutputEncoding=[Text.Encoding]::UTF8
$OutputEncoding=[Text.Encoding]::UTF8
Set-Location 'C:\Users\hazam\ai-workspace'
New-Item -ItemType Directory -Force -Path 'runs' | Out-Null
Set-Content -LiteralPath 'runs\T048-jane.done' -Value 'running' -Encoding ascii
$prompt=Get-Content -LiteralPath 'work\prompt-gemini-t048.txt' -Encoding UTF8 -Raw
& 'C:\Users\hazam\AppData\Local\agy\bin\agy.exe' -p $prompt --dangerously-skip-permissions --model gemini-4-hydrogen-medium > 'runs\T048-jane.log' 2>&1
$code=$LASTEXITCODE
Set-Content -LiteralPath 'runs\T048-jane.done' -Value "exit=$code" -Encoding ascii
