$ErrorActionPreference='Continue'
Set-Location 'C:\Users\hazam\ai-workspace'
New-Item -ItemType Directory -Force -Path 'runs' | Out-Null
$prompt=Get-Content -LiteralPath 'work\prompt-claude-t012.txt' -Encoding UTF8 -Raw
& 'C:\Users\hazam\.local\bin\claude.exe' -p $prompt --permission-mode acceptEdits 2>&1 | Out-File -LiteralPath 'runs\T012-dev.log' -Encoding utf8
$code=$LASTEXITCODE
Set-Content -LiteralPath 'runs\T012-dev.done' -Value "exit=$code" -Encoding ascii
