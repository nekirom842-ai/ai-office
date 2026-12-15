$ErrorActionPreference='Continue'
chcp 65001 | Out-Null
Set-Location 'C:\Users\hazam\ai-workspace'
Set-Content -LiteralPath 'runs\t044-transcribe.done' -Value 'running' -Encoding ascii
python work\transcribe.py > 'runs\t044-transcribe.log' 2>&1
$code=$LASTEXITCODE
Set-Content -LiteralPath 'runs\t044-transcribe.done' -Value "exit=$code" -Encoding ascii
