$ErrorActionPreference='Continue'
chcp 65001 | Out-Null
[Console]::OutputEncoding=[Text.Encoding]::UTF8
$OutputEncoding=[Text.Encoding]::UTF8
Set-Location 'C:\Users\hazam\ai-workspace'
New-Item -ItemType Directory -Force -Path 'runs' | Out-Null
Remove-Item -LiteralPath 'runs\T044-dev-addendum.done' -Force -ErrorAction SilentlyContinue
Set-Content -LiteralPath 'runs\T044-dev-addendum.log' -Value 'waiting for T044-dev.done' -Encoding utf8
$waited=0
while (-not (Test-Path 'runs\T044-dev.done') -and $waited -lt 5400) {
  Start-Sleep -Seconds 20
  $waited += 20
}
if (-not (Test-Path 'runs\T044-dev.done')) {
  Set-Content -LiteralPath 'runs\T044-dev-addendum.done' -Value 'exit=timeout-waiting-first-run' -Encoding ascii
  exit 1
}
$prompt=Get-Content -LiteralPath 'work\prompt-claude-t044-addendum.txt' -Encoding UTF8 -Raw
& 'C:\Users\hazam\.local\bin\claude.exe' -p $prompt --permission-mode acceptEdits > 'runs\T044-dev-addendum.log' 2>&1
$code=$LASTEXITCODE
Set-Content -LiteralPath 'runs\T044-dev-addendum.done' -Value "exit=$code" -Encoding ascii
