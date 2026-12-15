# setup-free-tools.ps1 (T021)  -- installs ONLY free (0 yen) tools. No account, no login, no purchase.
# ASCII only on purpose (Windows PowerShell 5.1 reads BOM-less UTF-8 as ANSI).
#
# Usage (from C:\Users\hazam\ai-workspace):
#   powershell -NoProfile -ExecutionPolicy Bypass -File scripts\setup-free-tools.ps1 -Plan          (show sizes / free space only, download nothing)
#   powershell -NoProfile -ExecutionPolicy Bypass -File scripts\setup-free-tools.ps1                (pip: ruff pytest faster-whisper / jq / ffmpeg)
#   powershell -NoProfile -ExecutionPolicy Bypass -File scripts\setup-free-tools.ps1 -WithOllama -OllamaModel qwen2.5:7b   (+ Ollama + 7B Q4 model, ~6 GB)
#
# What it does:
#   - pip install --user ruff pytest faster-whisper      (~150 MB incl. ctranslate2/onnxruntime)
#   - jq 1.7.1 single exe -> tools\jq\jq.exe            (~1 MB, sha256 checked against the release's sha256sum.txt)
#   - ffmpeg release essentials (gyan.dev) -> tools\ffmpeg\bin\ffmpeg.exe (~100 MB zip, sha256 checked)
#   - (-WithOllama) Ollama installer (~1 GB, per-user install) + model pull (qwen2.5:7b Q4_K_M ~4.7 GB)
# Downloads go to a fresh folder tools\_dl\<timestamp>\ and are never executed from there except the official Ollama installer.
# Nothing is deleted. Re-running skips what is already installed.
# Log: runs\setup-free-tools.log

param(
    [switch]$Plan,
    [switch]$WithOllama,
    [string]$OllamaModel = 'qwen2.5:7b',
    [int]$MinFreeGB = 20
)

$ErrorActionPreference = 'Continue'
[Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12
$root = Split-Path -Parent $PSScriptRoot
Set-Location $root
New-Item -ItemType Directory -Force -Path 'runs', 'tools' | Out-Null
$log = Join-Path $root 'runs\setup-free-tools.log'
function Log([string]$m) { $line = (Get-Date -Format 'yyyy-MM-dd HH:mm:ss') + '  ' + $m; Write-Output $line; Add-Content -Path $log -Value $line -Encoding UTF8 }

$jqUrl     = 'https://github.com/jqlang/jq/releases/download/jq-1.7.1/jq-windows-amd64.exe'
$jqSumUrl  = 'https://github.com/jqlang/jq/releases/download/jq-1.7.1/sha256sum.txt'
$ffUrl     = 'https://www.gyan.dev/ffmpeg/builds/ffmpeg-release-essentials.zip'
$ffSumUrl  = 'https://www.gyan.dev/ffmpeg/builds/ffmpeg-release-essentials.zip.sha256'
$olUrl     = 'https://ollama.com/download/OllamaSetup.exe'

$free = [math]::Round((Get-PSDrive -Name ($root.Substring(0,1))).Free / 1GB, 1)
Log "free space on drive: $free GB (min required $MinFreeGB GB)"
Log 'plan: pip ruff+pytest+faster-whisper ~0.15GB / jq ~1MB / ffmpeg ~0.1GB(zip)+0.2GB(extracted)'
if ($WithOllama) { Log "plan: Ollama ~1GB + model $OllamaModel ~4.7GB (Q4_K_M). Est. time at 50Mbps: ~20 min" }
if ($Plan) { Log 'plan only. nothing downloaded.'; exit 0 }
if ($free -lt $MinFreeGB) { Log 'ABORT: not enough free space.'; exit 3 }

$dl = Join-Path $root ('tools\_dl\' + (Get-Date -Format 'yyyyMMdd-HHmmss'))
New-Item -ItemType Directory -Force -Path $dl | Out-Null
$ProgressPreference = 'SilentlyContinue'   # makes Invoke-WebRequest much faster on PS 5.1

function Get-File([string]$url, [string]$out) {
    $sw = [Diagnostics.Stopwatch]::StartNew()
    Invoke-WebRequest -Uri $url -OutFile $out -UseBasicParsing
    $mb = [math]::Round((Get-Item $out).Length / 1MB, 1)
    Log ("downloaded {0} ({1} MB, {2:n0} s)" -f (Split-Path $out -Leaf), $mb, $sw.Elapsed.TotalSeconds)
}

# 1) pip packages
Log 'pip: installing ruff pytest faster-whisper (--user)'
$sw = [Diagnostics.Stopwatch]::StartNew()
& python -m pip install --user --disable-pip-version-check ruff pytest faster-whisper 2>&1 | Out-File -Append -FilePath $log -Encoding UTF8
Log ("pip exit={0} ({1:n0} s)" -f $LASTEXITCODE, $sw.Elapsed.TotalSeconds)

# 2) jq
$jqExe = Join-Path $root 'tools\jq\jq.exe'
if (Test-Path $jqExe) { Log 'jq: already present' } else {
    $jqDl = Join-Path $dl 'jq-windows-amd64.exe'; $sumDl = Join-Path $dl 'jq-sha256sum.txt'
    Get-File $jqUrl $jqDl; Get-File $jqSumUrl $sumDl
    $want = (Select-String -Path $sumDl -Pattern 'jq-windows-amd64\.exe' | Select-Object -First 1).Line.Split(' ')[0].Trim()
    $got = (Get-FileHash $jqDl -Algorithm SHA256).Hash
    if ($want -and ($got -ieq $want)) {
        New-Item -ItemType Directory -Force -Path (Split-Path $jqExe) | Out-Null
        Copy-Item $jqDl $jqExe; Log 'jq: installed tools\jq\jq.exe (sha256 OK)'
    } else { Log "jq: SHA256 MISMATCH or missing (want=$want got=$got). not installed." }
}

# 3) ffmpeg
$ffExe = Join-Path $root 'tools\ffmpeg\bin\ffmpeg.exe'
if (Test-Path $ffExe) { Log 'ffmpeg: already present' } else {
    $zip = Join-Path $dl 'ffmpeg-release-essentials.zip'; $sum = Join-Path $dl 'ffmpeg.sha256'
    Get-File $ffUrl $zip; Get-File $ffSumUrl $sum
    $want = ((Get-Content $sum -Raw).Trim() -split '\s+')[0]
    $got = (Get-FileHash $zip -Algorithm SHA256).Hash
    if ($got -ieq $want) {
        $ex = Join-Path $dl 'ffmpeg-extract'
        Expand-Archive -Path $zip -DestinationPath $ex
        $inner = Get-ChildItem $ex -Directory | Select-Object -First 1
        Copy-Item -Recurse $inner.FullName (Join-Path $root 'tools\ffmpeg')
        Log ('ffmpeg: installed tools\ffmpeg (' + $inner.Name + ', sha256 OK)')
    } else { Log "ffmpeg: SHA256 MISMATCH (want=$want got=$got). not installed." }
}

# 4) Ollama (optional)
if ($WithOllama) {
    $ol = Get-Command ollama -ErrorAction SilentlyContinue
    if (-not $ol) {
        $cand = Join-Path $env:LOCALAPPDATA 'Programs\Ollama\ollama.exe'
        if (Test-Path $cand) { $ol = Get-Item $cand }
    }
    if (-not $ol) {
        $setup = Join-Path $dl 'OllamaSetup.exe'
        Get-File $olUrl $setup
        $sig = Get-AuthenticodeSignature $setup
        Log ('Ollama installer signature: ' + $sig.Status + ' / ' + $sig.SignerCertificate.Subject)
        if ($sig.Status -ne 'Valid') { Log 'ABORT: installer signature not valid.'; exit 4 }
        $sw = [Diagnostics.Stopwatch]::StartNew()
        Start-Process -FilePath $setup -ArgumentList '/VERYSILENT', '/NORESTART', '/SUPPRESSMSGBOXES' -Wait
        Log ("Ollama installed ({0:n0} s)" -f $sw.Elapsed.TotalSeconds)
        $ol = Get-Item (Join-Path $env:LOCALAPPDATA 'Programs\Ollama\ollama.exe')
    } else { Log 'Ollama: already present' }
    $olPath = if ($ol.Source) { $ol.Source } else { $ol.FullName }
    $sw = [Diagnostics.Stopwatch]::StartNew()
    & $olPath pull $OllamaModel 2>&1 | Select-Object -Last 3 | Out-File -Append -FilePath $log -Encoding UTF8
    Log ("ollama pull $OllamaModel exit={0} ({1:n0} s)" -f $LASTEXITCODE, $sw.Elapsed.TotalSeconds)
}

Log 'done. next: powershell -NoProfile -ExecutionPolicy Bypass -File scripts\bench-t021.ps1'

