$ErrorActionPreference='Continue'
Set-Location 'C:\Users\hazam\ai-workspace'
New-Item -ItemType Directory -Force -Path 'runs' | Out-Null
$prompt=Get-Content -LiteralPath 'work\prompt-gemini-t012.txt' -Encoding UTF8 -Raw
& 'C:\Users\hazam\AppData\Local\agy\bin\agy.exe' -p $prompt --dangerously-skip-permissions --model gemini-4-hydrogen-medium 2>&1 | Out-File -LiteralPath 'runs\T012-research.log' -Encoding utf8
$code=$LASTEXITCODE
Set-Content -LiteralPath 'runs\T012-research.done' -Value "exit=$code" -Encoding ascii
