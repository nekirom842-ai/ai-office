# setup-blender.ps1 (T054) -- portable Blender (official zip) into tools\blender\. No admin, no installer.
# ASCII only on purpose (Windows PowerShell 5.1 reads BOM-less UTF-8 as ANSI).
#
# Usage (from C:\Users\hazam\ai-workspace):
#   powershell -NoProfile -ExecutionPolicy Bypass -File scripts\setup-blender.ps1 -Plan   (show plan only)
#   powershell -NoProfile -ExecutionPolicy Bypass -File scripts\setup-blender.ps1         (download + verify + extract)
#
# Source: https://download.blender.org/release/Blender5.2/  (5.2 = LTS series; 5.2.5 checked 2026-12-14)
# SHA256 is checked twice: against the value pinned below AND against the official .sha256 file.
# Download goes to tools\_dl\<timestamp>\ (fresh folder). Nothing is executed from there. Nothing is deleted.
# Log: runs\setup-blender.log

param([switch]$Plan, [int]$MinFreeGB = 5)

$ErrorActionPreference = 'Stop'
[Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12
$root = Split-Path -Parent $PSScriptRoot
Set-Location $root
New-Item -ItemType Directory -Force -Path 'runs', 'tools' | Out-Null
$log = Join-Path $root 'runs\setup-blender.log'
function Log([string]$m) { $line = (Get-Date -Format 'yyyy-MM-dd HH:mm:ss') + '  ' + $m; Write-Output $line; Add-Content -Path $log -Value $line -Encoding UTF8 }

$ver     = '5.2.5'
$zipName = "blender-$ver-windows-x64.zip"
$base    = 'https://download.blender.org/release/Blender5.2/'
$pinned  = '1fad54a676c3bb08fdcb5a2ae1eaaf02f8c492af02bd5ca292bcdbb28b6bb29a'
$dest    = Join-Path $root 'tools\blender'
$exe     = Join-Path $dest 'blender.exe'

$free = [math]::Round((Get-PSDrive -Name ($root.Substring(0,1))).Free / 1GB, 1)
Log "plan: $zipName (~405 MB zip, ~1.2 GB extracted) -> tools\blender\  free=$free GB"
if ($Plan) { Log 'plan only. nothing downloaded.'; exit 0 }
if (Test-Path $exe) { Log 'blender: already present'; & $exe --version | Select-Object -First 1; exit 0 }
if (Test-Path $dest) { Log 'ABORT: tools\blender exists but has no blender.exe. Move it to archive\ first.'; exit 2 }
if ($free -lt $MinFreeGB) { Log 'ABORT: not enough free space.'; exit 3 }

$dl = Join-Path $root ('tools\_dl\' + (Get-Date -Format 'yyyyMMdd-HHmmss'))
New-Item -ItemType Directory -Force -Path $dl | Out-Null
$ProgressPreference = 'SilentlyContinue'
$zip = Join-Path $dl $zipName; $sum = Join-Path $dl "blender-$ver.sha256"

$sw = [Diagnostics.Stopwatch]::StartNew()
Invoke-WebRequest -Uri ($base + $zipName) -OutFile $zip -UseBasicParsing
Invoke-WebRequest -Uri ($base + "blender-$ver.sha256") -OutFile $sum -UseBasicParsing
Log ("downloaded {0} MB in {1:n0} s" -f [math]::Round((Get-Item $zip).Length / 1MB, 1), $sw.Elapsed.TotalSeconds)

$official = ((Select-String -Path $sum -Pattern ([regex]::Escape($zipName)) | Select-Object -First 1).Line -split '\s+')[0]
$got = (Get-FileHash $zip -Algorithm SHA256).Hash
if (-not (($got -ieq $pinned) -and ($got -ieq $official))) {
    Log "ABORT: SHA256 MISMATCH got=$got pinned=$pinned official=$official. not installed."; exit 4
}
Log 'sha256 OK (pinned + official)'

$ex = Join-Path $dl 'extract'
$sw.Restart()
Expand-Archive -Path $zip -DestinationPath $ex
$inner = Get-ChildItem $ex -Directory | Select-Object -First 1
Move-Item -Path $inner.FullName -Destination $dest
Log ("extracted to tools\blender ({0}, {1:n0} s)" -f $inner.Name, $sw.Elapsed.TotalSeconds)

& $exe --version | Select-Object -First 3 | ForEach-Object { Log ("version: " + $_) }
Log 'done. zip kept in tools\_dl\ (move to archive\ if not needed).'
