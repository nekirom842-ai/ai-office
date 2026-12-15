
## bench run 2026-12-13T03:04:42+09:00  CPU: Intel(R) Core(TM) i7-6700 CPU @ 3.40GHz / RAM: 15.7 GB
### ffmpeg encode (30 s 1080p30 source: sample-1080p.mp4)
| encoder | settings | wall s | x realtime | fps | result |
|---|---|---|---|---|---|
| libx264 (CPU) | -c:v libx264 -preset veryfast -crf 23 | 5.1 | 5.88 | 176.3 | OK |
| libx264 (CPU) | -c:v libx264 -preset medium -crf 23 | 9.4 | 3.19 | 95.6 | OK |
| libx265 (CPU) | -c:v libx265 -preset fast -crf 26 | 22.0 | 1.36 | 40.8 | OK |
| h264_qsv (iGPU) | -c:v h264_qsv -preset medium -global_quality 23 | 4.8 | 6.25 | 187.4 | OK |
| hevc_qsv (iGPU) | -c:v hevc_qsv -preset medium -global_quality 25 | 11.9 | 2.51 | 75.4 | OK |
| stream copy | -c:v copy | 0.1 | 268.72 | 8061.5 | OK |
### faster-whisper (CPU, int8, beam 1, ja)
| model | load s | audio s | transcribe s | x realtime | text head / error |
|---|---|---|---|---|---|
| - | - | - | - | - | faster-whisper NOT INSTALLED or failed |
### Ollama (qwen2.5:7b, CPU) - local API 127.0.0.1:11434 only
- Ollama: not available (リモート サーバーに接続できません。). Install with setup-free-tools.ps1 -WithOllama
- finished 2026-12-13T03:05:41+09:00

## bench run 2026-12-13T03:05:59+09:00  CPU: Intel(R) Core(TM) i7-6700 CPU @ 3.40GHz / RAM: 15.7 GB
### ffmpeg encode (30 s 1080p30 source: sample-1080p.mp4)
| encoder | settings | wall s | x realtime | fps | result |
|---|---|---|---|---|---|
| libx264 (CPU) | -c:v libx264 -preset veryfast -crf 23 | 5.6 | 5.35 | 160.4 | OK |
| libx264 (CPU) | -c:v libx264 -preset medium -crf 23 | 10.5 | 2.85 | 85.5 | OK |
| libx265 (CPU) | -c:v libx265 -preset fast -crf 26 | 22.2 | 1.35 | 40.5 | OK |
| h264_qsv (iGPU) | -c:v h264_qsv -preset medium -global_quality 23 | 4.7 | 6.34 | 190.2 | OK |
| hevc_qsv (iGPU) | -c:v hevc_qsv -preset medium -global_quality 25 | 11.9 | 2.53 | 75.9 | OK |
| stream copy | -c:v copy | 0.1 | 259.3 | 7778.9 | OK |
### faster-whisper (CPU, int8, beam 1, ja)
| model | load s | audio s | transcribe s | x realtime | text head / error |
|---|---|---|---|---|---|
| - | - | - | - | - | faster-whisper NOT INSTALLED or failed |
### Ollama (qwen2.5:7b, CPU) - local API 127.0.0.1:11434 only
- Ollama: not available (リモート サーバーに接続できません。). Install with setup-free-tools.ps1 -WithOllama
- finished 2026-12-13T03:06:56+09:00

## bench run 2026-12-13T03:39:43+09:00  CPU: Intel(R) Core(TM) i7-6700 CPU @ 3.40GHz / RAM: 15.7 GB
### ffmpeg encode (30 s 1080p30 source: sample-1080p.mp4)
| encoder | settings | wall s | x realtime | fps | result |
|---|---|---|---|---|---|
| libx264 (CPU) | -c:v libx264 -preset veryfast -crf 23 | 5.2 | 5.77 | 173.2 | OK |
| libx264 (CPU) | -c:v libx264 -preset medium -crf 23 | 9.4 | 3.2 | 95.9 | OK |
| libx265 (CPU) | -c:v libx265 -preset fast -crf 26 | 21.2 | 1.41 | 42.4 | OK |
| h264_qsv (iGPU) | -c:v h264_qsv -preset medium -global_quality 23 | 4.7 | 6.35 | 190.5 | OK |
| hevc_qsv (iGPU) | -c:v hevc_qsv -preset medium -global_quality 25 | 11.9 | 2.53 | 75.8 | OK |
| stream copy | -c:v copy | 0.1 | 275.2 | 8256 | OK |
### faster-whisper (CPU, int8, beam 1, ja)
| model | load s | audio s | transcribe s | x realtime | text head / error |
|---|---|---|---|---|---|
| - | - | - | - | - | faster-whisper NOT INSTALLED or failed |
### Ollama (qwen2.5:7b, CPU) - local API 127.0.0.1:11434 only
- Ollama: not available (リモート サーバーに接続できません。). Install with setup-free-tools.ps1 -WithOllama
- finished 2026-12-13T03:40:38+09:00
