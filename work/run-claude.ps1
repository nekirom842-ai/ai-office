$ErrorActionPreference = 'Continue'
Set-Location 'C:\Users\hazam\ai-workspace'
$prompt = Get-Content -LiteralPath 'work\prompt-claude-impl.txt' -Encoding UTF8 -Raw
& 'C:\Users\hazam\.local\bin\claude.exe' -p $prompt --permission-mode acceptEdits 2>&1 | Out-File -LiteralPath 'work\claude-t009-impl.log' -Encoding utf8
"exit=$LASTEXITCODE"
