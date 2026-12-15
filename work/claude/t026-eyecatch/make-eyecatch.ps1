# T026 アイキャッチ生成（ffmpegのみ使用・ネット接続なし・上書きしない）
# 使い方（作業フォルダ ai-workspace で）:
#   powershell -NoProfile -ExecutionPolicy Bypass -File work\claude\t026-eyecatch\make-eyecatch.ps1
# 出力: work\t026-eyecatch.png（1280x720）。既にあれば何もしない（-n）。
$ErrorActionPreference = 'Stop'
Set-Location (Resolve-Path "$PSScriptRoot\..\..\..")
$ff = 'tools\ffmpeg\bin\ffmpeg.exe'
$fp = 'tools\ffmpeg\bin\ffprobe.exe'
& $ff -hide_banner -loglevel error -n -filter_complex_script work/claude/t026-eyecatch/filter.txt -frames:v 1 work/t026-eyecatch.png
if ($LASTEXITCODE -ne 0) { Write-Host "ffmpeg failed: $LASTEXITCODE"; exit 1 }
& $fp -v error -select_streams v:0 -show_entries stream=width,height -of csv=p=0 work/t026-eyecatch.png
Write-Host ("bytes: " + (Get-Item work\t026-eyecatch.png).Length)
