# T034: SVG -> PNG (1280x720) using headless Microsoft Edge. Run manually:
#   powershell -ExecutionPolicy Bypass -File work\t034-images\convert-png.ps1
$edge = "C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
if (-not (Test-Path $edge)) { $edge = "C:\Program Files\Microsoft\Edge\Application\msedge.exe" }
$dir = $PSScriptRoot
foreach ($n in "t034-encode-time", "t034-workflow") {
    $svg = Join-Path $dir "$n.svg"
    $png = Join-Path $dir "$n.png"
    & $edge --headless=new --disable-gpu --hide-scrollbars --force-device-scale-factor=1 --window-size=1280,720 "--screenshot=$png" $svg
    Start-Sleep -Seconds 2
    if (Test-Path $png) {
        Add-Type -AssemblyName System.Drawing
        $img = [System.Drawing.Image]::FromFile($png)
        "{0}: {1}x{2}" -f $n, $img.Width, $img.Height
        $img.Dispose()
    } else { "$n : PNG not created" }
}
