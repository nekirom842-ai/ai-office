# svg-to-png.ps1 (T033 / suggestion box ID36, ID40)
# Fallback when image generation (e.g. Nano Banana) fails: draw the picture as SVG, then convert to PNG here.
#   1st: Microsoft Edge headless screenshot (installed with Windows; no download, no network)
#   2nd: tools\ffmpeg (only works if the ffmpeg build has the librsvg decoder)
# Never overwrites an existing PNG. Reads only the given SVG. Sends nothing.
#
# Usage (run from C:\Users\hazam\ai-workspace):
#   powershell -NoProfile -ExecutionPolicy Bypass -File scripts\svg-to-png.ps1 -Svg work\t029-images\t029-00-eyecatch.svg
#   powershell -NoProfile -ExecutionPolicy Bypass -File scripts\svg-to-png.ps1 -Svg in.svg -Png out.png -Width 1280 -Height 720
# Exit codes: 0 = PNG written / 1 = failed (see message) / 3 = PNG already exists (not overwritten)
# ASCII only on purpose: Windows PowerShell 5.1 reads BOM-less UTF-8 scripts as ANSI.

param(
    [Parameter(Mandatory = $true)][string]$Svg,
    [string]$Png = '',
    [int]$Width = 0,
    [int]$Height = 0
)

$ErrorActionPreference = 'Stop'
$svgPath = (Resolve-Path -LiteralPath $Svg).Path
if (-not $Png) { $Png = [IO.Path]::ChangeExtension($svgPath, '.png') }
$pngPath = [IO.Path]::GetFullPath($Png)
if (Test-Path -LiteralPath $pngPath) {
    Write-Output ('SKIP: already exists, not overwritten: ' + $pngPath)
    exit 3
}

# Size: take width/height (or viewBox) from the SVG unless given.
if ($Width -le 0 -or $Height -le 0) {
    $head = (Get-Content -LiteralPath $svgPath -TotalCount 5 -Encoding UTF8) -join ' '
    if ($head -match 'width="(\d+)"[^>]*height="(\d+)"') { $Width = [int]$Matches[1]; $Height = [int]$Matches[2] }
    elseif ($head -match 'viewBox="[\d.]+\s+[\d.]+\s+([\d.]+)\s+([\d.]+)"') { $Width = [int][double]$Matches[1]; $Height = [int][double]$Matches[2] }
    else { $Width = 1280; $Height = 720 }
}

$edgeCandidates = @(
    (Join-Path ${env:ProgramFiles(x86)} 'Microsoft\Edge\Application\msedge.exe'),
    (Join-Path $env:ProgramFiles 'Microsoft\Edge\Application\msedge.exe')
)
$edge = $edgeCandidates | Where-Object { $_ -and (Test-Path -LiteralPath $_) } | Select-Object -First 1

if ($edge) {
    $uri = ([Uri]$svgPath).AbsoluteUri
    $profileDir = Join-Path $env:TEMP ('svg2png-' + [guid]::NewGuid().ToString('N'))
    $argList = @('--headless=new', '--disable-gpu', '--hide-scrollbars', '--no-first-run',
        ('--user-data-dir="' + $profileDir + '"'),
        ('--window-size=' + $Width + ',' + $Height),
        ('--screenshot="' + $pngPath + '"'), $uri)
    $p = Start-Process -FilePath $edge -ArgumentList $argList -NoNewWindow -PassThru -Wait
    if (Test-Path -LiteralPath $pngPath) {
        Write-Output ('OK (Edge): ' + $pngPath + ' ' + $Width + 'x' + $Height)
        exit 0
    }
    Write-Output ('Edge did not produce a PNG (exit ' + $p.ExitCode + '). Trying ffmpeg.')
}

$ff = Join-Path (Split-Path -Parent $PSScriptRoot) 'tools\ffmpeg\bin\ffmpeg.exe'
if (Test-Path -LiteralPath $ff) {
    & $ff -hide_banner -loglevel error -n -i $svgPath -vf ('scale=' + $Width + ':' + $Height) -frames:v 1 $pngPath
    if ((Test-Path -LiteralPath $pngPath)) {
        Write-Output ('OK (ffmpeg): ' + $pngPath)
        exit 0
    }
}
Write-Output 'FAILED: neither Edge nor ffmpeg could convert. Hand the SVG to the supervisor (convert on the phone/app side) and note it in the report.'
exit 1
