$ErrorActionPreference = 'Continue'
Set-Location 'C:\Users\hazam\ai-workspace'
$prompt = Get-Content -LiteralPath 'work\prompt-gemini-verify.txt' -Encoding UTF8 -Raw
& 'C:\Users\hazam\AppData\Local\agy\bin\agy.exe' -p $prompt --dangerously-skip-permissions 2>&1 | Out-File -LiteralPath 'work\gemini-t009-verify.log' -Encoding utf8
"exit=$LASTEXITCODE"
