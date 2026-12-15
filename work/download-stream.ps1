$ErrorActionPreference='Continue'
$url='https://drive.usercontent.google.com/download?id=1-FvqKYjK-Xk-5NkV9Y_ZdQGTH4w1ggbO&export=download&confirm=t'
$out='C:\Users\hazam\ai-workspace\inbox-video\stream-full.mp4'
Remove-Item -LiteralPath 'C:\Users\hazam\ai-workspace\runs\stream-download.done' -Force -ErrorAction SilentlyContinue
$sw=[Diagnostics.Stopwatch]::StartNew()
& curl.exe -L --fail --retry 3 -o $out $url 2> 'C:\Users\hazam\ai-workspace\runs\stream-download.log'
$code=$LASTEXITCODE
$sw.Stop()
$size=0
if (Test-Path $out) { $size=(Get-Item $out).Length }
"exit=$code size=$size seconds=$([int]$sw.Elapsed.TotalSeconds)" | Set-Content -LiteralPath 'C:\Users\hazam\ai-workspace\runs\stream-download.done' -Encoding ascii
