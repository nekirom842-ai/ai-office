# bench-t021.ps1 (T021 / continuation of T017) -- CPU-only measurements on this PC. Short samples only.
# ASCII only on purpose (Windows PowerShell 5.1).
#
# Usage (from C:\Users\hazam\ai-workspace, after scripts\setup-free-tools.ps1):
#   powershell -NoProfile -ExecutionPolicy Bypass -File scripts\bench-t021.ps1
#   powershell -NoProfile -ExecutionPolicy Bypass -File scripts\bench-t021.ps1 -WhisperModels tiny,base,small,medium -OllamaModel qwen2.5:7b
#   powershell -NoProfile -ExecutionPolicy Bypass -File scripts\bench-t021.ps1 -InputVideo D:\some\clip.mp4   (use a real clip instead of the synthetic one)
# Output: work\claude\t021-bench\results.md (+ results.jsonl, samples). Network: only Hugging Face model download on
# first whisper run; Ollama is called on 127.0.0.1 only. Nothing is deleted.

param(
    [string]$InputVideo = '',
    [int]$Seconds = 30,
    [string]$WhisperModels = 'tiny,base,small',
    [string]$OllamaModel = 'qwen2.5:7b',
    [switch]$SkipFfmpeg, [switch]$SkipWhisper, [switch]$SkipOllama
)

$ErrorActionPreference = 'Continue'
$root = Split-Path -Parent $PSScriptRoot
Set-Location $root
$out = Join-Path $root 'work\claude\t021-bench'
New-Item -ItemType Directory -Force -Path $out | Out-Null
$md = Join-Path $out 'results.md'; $jl = Join-Path $out 'results.jsonl'
Remove-Item Alias:md -Force -ErrorAction SilentlyContinue
function Md([string]$s) { Write-Output $s; Add-Content -Path $md -Value $s -Encoding UTF8 }
function Jl($o) { Add-Content -Path $jl -Value ($o | ConvertTo-Json -Compress) -Encoding UTF8 }

$cpu = (Get-CimInstance Win32_Processor | Select-Object -First 1).Name
$ram = [math]::Round((Get-CimInstance Win32_ComputerSystem).TotalPhysicalMemory / 1GB, 1)
Md ''; Md ('## bench run ' + (Get-Date -Format 'yyyy-MM-ddTHH:mm:sszzz') + "  CPU: $cpu / RAM: $ram GB")

# ---------- 1) ffmpeg CPU / QSV ----------
$ff = Join-Path $root 'tools\ffmpeg\bin\ffmpeg.exe'
if (-not $SkipFfmpeg) {
    if (-not (Test-Path $ff)) { Md '- ffmpeg: NOT INSTALLED (run scripts\setup-free-tools.ps1)' } else {
        $src = $InputVideo
        if (-not $src) {
            $src = Join-Path $out 'sample-1080p.mp4'
            if (-not (Test-Path $src)) {
                # synthetic 1080p30 with moving content + tone; lossless-ish high bitrate so decode cost is realistic
                & $ff -hide_banner -loglevel error -y -f lavfi -i "testsrc2=size=1920x1080:rate=30" -f lavfi -i "sine=frequency=440:sample_rate=48000" `
                    -t $Seconds -c:v libx264 -preset ultrafast -crf 16 -pix_fmt yuv420p -c:a aac $src
            }
        }
        Md "### ffmpeg encode ($Seconds s 1080p30 source: $(Split-Path $src -Leaf))"
        Md '| encoder | settings | wall s | x realtime | fps | result |'
        Md '|---|---|---|---|---|---|'
        $cases = @(
            @{ n = 'libx264 (CPU)'; a = @('-c:v', 'libx264', '-preset', 'veryfast', '-crf', '23') },
            @{ n = 'libx264 (CPU)'; a = @('-c:v', 'libx264', '-preset', 'medium', '-crf', '23') },
            @{ n = 'libx265 (CPU)'; a = @('-c:v', 'libx265', '-preset', 'fast', '-crf', '26') },
            @{ n = 'h264_qsv (iGPU)'; a = @('-c:v', 'h264_qsv', '-preset', 'medium', '-global_quality', '23') },
            @{ n = 'hevc_qsv (iGPU)'; a = @('-c:v', 'hevc_qsv', '-preset', 'medium', '-global_quality', '25') },
            @{ n = 'stream copy'; a = @('-c:v', 'copy') }
        )
        $i = 0
        foreach ($c in $cases) {
            $i++
            $dst = Join-Path $out ("enc-$i.mp4")
            $sw = [Diagnostics.Stopwatch]::StartNew()
            $err = & $ff -hide_banner -loglevel error -y -i $src -t $Seconds @($c.a) -c:a copy $dst 2>&1
            $s = $sw.Elapsed.TotalSeconds
            $ok = ($LASTEXITCODE -eq 0)
            $res = if ($ok) { 'OK' } else { 'FAIL: ' + (($err | Out-String).Trim() -replace '\s+', ' ').Substring(0, [Math]::Min(80, (($err | Out-String).Trim() -replace '\s+', ' ').Length)) }
            $xr = if ($ok) { [math]::Round($Seconds / $s, 2) } else { '-' }
            $fps = if ($ok) { [math]::Round($Seconds * 30 / $s, 1) } else { '-' }
            Md ("| {0} | {1} | {2:n1} | {3} | {4} | {5} |" -f $c.n, ($c.a -join ' '), $s, $xr, $fps, $res)
            Jl @{ kind = 'ffmpeg'; encoder = $c.n; args = ($c.a -join ' '); wall_sec = [math]::Round($s, 2); ok = $ok }
        }
    }
}

# ---------- 2) faster-whisper ----------
if (-not $SkipWhisper) {
    $wav = Join-Path $out 'speech-ja.wav'
    if (-not (Test-Path $wav)) {
        # offline Japanese TTS sample (Windows SAPI), ~60 s, 16 kHz mono
        Add-Type -AssemblyName System.Speech
        $tts = New-Object System.Speech.Synthesis.SpeechSynthesizer
        $ja = $tts.GetInstalledVoices() | Where-Object { $_.VoiceInfo.Culture.Name -eq 'ja-JP' } | Select-Object -First 1
        if ($ja) { $tts.SelectVoice($ja.VoiceInfo.Name) }
        $fmt = New-Object System.Speech.AudioFormat.SpeechAudioFormatInfo(16000, [System.Speech.AudioFormat.AudioBitsPerSample]::Sixteen, [System.Speech.AudioFormat.AudioChannel]::Mono)
        $tts.SetOutputToWaveFile($wav, $fmt)
        $line = [string]::Concat([char[]](0x672c,0x65e5,0x306f,0x52d5,0x753b,0x7de8,0x96c6,0x306e,0x901f,0x5ea6,0x30c6,0x30b9,0x30c8,0x3067,0x3059,0x3002))  # "honjitsu wa douga henshuu no sokudo tesuto desu."
        $text = (@($line) * 12) -join ' '
        $tts.Speak($text); $tts.Dispose()
        Md ('- speech sample: ' + (Split-Path $wav -Leaf) + ' voice=' + $(if ($ja) { $ja.VoiceInfo.Name } else { 'default (no ja-JP voice)' }))
    }
    Md "### faster-whisper (CPU, int8, beam 1, ja)"
    Md '| model | load s | audio s | transcribe s | x realtime | text head / error |'
    Md '|---|---|---|---|---|---|'
    $lines = & python -I (Join-Path $root 'scripts\bench_whisper.py') --audio $wav --models $WhisperModels 2>$null
    if (-not $lines) { Md '| - | - | - | - | - | faster-whisper NOT INSTALLED or failed |' }
    foreach ($l in $lines) {
        Add-Content -Path $jl -Value $l -Encoding UTF8
        try { $r = $l | ConvertFrom-Json } catch { continue }
        $tail = if ($r.error) { 'ERROR ' + $r.error } else { $r.text_head }
        Md ("| {0} | {1} | {2} | {3} | {4} | {5} |" -f $r.model, $r.load_sec, $r.audio_sec, $r.transcribe_sec, $r.x_realtime, $tail)
    }
}

# ---------- 3) Ollama 7B Q4 ----------
if (-not $SkipOllama) {
    Md "### Ollama ($OllamaModel, CPU) - local API 127.0.0.1:11434 only"
    try {
        $body = @{ model = $OllamaModel; prompt = 'Explain in about 150 words how to cut a 3-hour video into highlight clips.'; stream = $false; options = @{ num_predict = 200; temperature = 0 } } | ConvertTo-Json
        $r = Invoke-RestMethod -Uri 'http://127.0.0.1:11434/api/generate' -Method Post -Body $body -ContentType 'application/json' -TimeoutSec 900
        $gen = [math]::Round($r.eval_count / ($r.eval_duration / 1e9), 2)
        $pp = if ($r.prompt_eval_duration) { [math]::Round($r.prompt_eval_count / ($r.prompt_eval_duration / 1e9), 2) } else { '-' }
        Md ("- generate: {0} tok/s ({1} tokens) / prompt eval: {2} tok/s / load {3:n1} s / total {4:n1} s" -f $gen, $r.eval_count, $pp, ($r.load_duration / 1e9), ($r.total_duration / 1e9))
        Jl @{ kind = 'ollama'; model = $OllamaModel; gen_tok_s = $gen; prompt_tok_s = $pp; eval_count = $r.eval_count; total_sec = [math]::Round($r.total_duration / 1e9, 1) }
    } catch { Md ('- Ollama: not available (' + $_.Exception.Message + '). Install with setup-free-tools.ps1 -WithOllama') }
}
Md ('- finished ' + (Get-Date -Format 'yyyy-MM-ddTHH:mm:sszzz'))

