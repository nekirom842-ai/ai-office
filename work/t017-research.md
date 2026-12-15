# T017 GPU実装時の処理速度調査（調査部・確認日: 2026-12-13）

対象PC: Intel Core i7-6700（4C8T / AVX2 / DDR4-2133）/ RAM 16GB / GPU未認識  
比較対象: GTX 1060（6GB）級 / RTX 3060（12GB）級  
※数値は出典ベースの目安であり、出典で直接確認できない項目は「**推定**」と明記。CPU実測値との統合は開発部にて実施。

---

## 1. 処理別の速度目安とCPU（i7-6700）比倍率

| 処理内容（想定条件） | CPUのみ（i7-6700） | GTX 1060（6GB）級 | CPU比倍率 | RTX 3060（12GB）級 | CPU比倍率 | 備考・制約 |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **文字起こし（Whisper系）**<br>faster-whisper / whisper.cpp | small: 1.2〜1.5x<br>medium/large: **0.5〜0.67x**（実時間より遅い） | small/medium (INT8/FP16): **5〜10x**<br>large (INT8・推定): **3〜6x** | 同規模比 **約4〜8倍**<br>（medium/large比 **約7〜15倍**・推定） | large-v3 / Turbo (FP16): **15〜25x+** | medium/large比 **約20〜40倍以上**（推定） | 1060はTensorコア非搭載、6GBではlarge長尺でOOM注意。3060は12GBでlarge FP16が余裕動作。 |
| **動画エンコード（1080p 30fps）**<br>x264 vs `h264_nvenc` | x264 (faster〜medium): **15〜25 fps**（0.5〜0.83x） | Pascal NVENC: **250〜380 fps**（8.3〜12.7x） | **約12〜20倍** | Ampere NVENC: **400〜500+ fps**（13.3〜17x+） | **約20〜30倍** | 3060は第7世代NVENCで圧縮効率・画質が大幅向上。1060はAV1非対応。 |
| **軽量LLM（7B/8B Q4_K_M）**<br>llama.cpp / Ollama | 生成: **3〜6 tok/s**<br>Prefill: 30〜60 tok/s | 生成: **15〜25 tok/s**<br>（※VRAM 6GBギリギリ） | **約4〜6倍**（VRAM完結時・推定） | 生成: **45〜55 tok/s**（代表値 ~50 tok/s） | **約9〜15倍** | 7B Q4は重みのみで約4.5〜5GB。1060は長文コンテキストでVRAM溢れ（極端な速度低下/OOM）の恐れ。 |
| **画像生成（SD 1.5）**<br>512×512 / 20〜30 steps | 標準SD1.5: **5〜15分/枚**（300〜900秒）<br>（※軽量特化CPU版で10〜60秒） | **0.6〜1.0 it/s**<br>（**25〜35秒/枚**） | **約10〜25倍**（標準比・推定） | **5.5〜10+ it/s**<br>（**2〜5秒/枚**） | **約80〜200倍以上**（標準比・推定） | 1060は`--medvram`必須・SDXL困難。3060はSDXL(1024×1024)も約26〜28秒/枚で動作。 |

---

## 2. 3時間動画の編集補助（想定所要時間の比較材料）

開発部のCPU実測と統合するための各工程の前提と概算時間（対象：1080p / 30fps / 3時間＝180分＝324,000フレーム）。

| 工程 | 想定作業・速度前提 | CPUのみ（i7-6700） | GTX 1060（6GB）級 | RTX 3060（12GB）級 |
| :--- | :--- | :--- | :--- | :--- |
| **① 文字起こし** | 3時間音声（medium/large級またはsmall実用）<br>CPU: 0.5〜1.3x / 1060: 5〜8x / 3060: 15〜20x（推定） | **約138〜360分** | **約23〜36分** | **約9〜12分** |
| **② カット候補抽出** | 文字起こし全文から7B Q4で不要箇所判定・要約出力<br>前提: 入力合計 約35,000 tok + 出力合計 約4,000 tok（※分割処理）<br>Prefill + 生成速度から概算（推定） | **約20〜35分**<br>（生成4.5 tok/s・Prefill 45 tok/s想定） | **約4〜8分**<br>（生成20 tok/s想定※長文分割必須） | **約2〜3分**<br>（生成50 tok/s想定） |
| **③ 書き出し** | 1080p 30fps（カット後2時間＝216,000フレーム想定）<br>CPU: 20 fps / 1060: 300 fps / 3060: 450 fps（推定） | **約180分**（3時間） | **約12分** | **約8分** |
| **合計目安（推定）** | 上記①〜③の単純合算（手作業確認時間は除く） | **約338〜575分<br>（約5.6〜9.6時間）** | **約39〜56分** | **約19〜23分** |

※CPU単独でiGPU（HD 530）のQuickSync（QSV）を使う場合、書き出しのみ高速化可能だが画質・AI処理（Whisper/LLM）の負荷は解消されない。  
※GTX 1060（6GB）はAI処理のVRAM容量が厳しく、文字起こし（large）やLLM（長文コンテキスト）でメモリ不足リスクが残る。実用安定性ではRTX 3060（12GB）が明確に有利。

---

## 3. 出典（確認日: 2026-12-13）

- **Intel Core i7-6700 仕様・ベンチマーク**: PassMark CPU Benchmarks  
  https://www.cpubenchmark.net/cpu.php?cpu=Intel+Core+i7-6700+%40+3.40GHz&id=2598
- **Whisper系（faster-whisper / whisper.cpp）**:
  - SYSTRAN/faster-whisper 公式ベンチマーク（13分音声・VRAM使用量）  
    https://github.com/SYSTRAN/faster-whisper
  - faster-whisper ローカルGPU文字起こし速度目安（RTX 3060等）  
    https://media.tcdigital.jp/ai-knowledge-flow/articles/local-gpu-faster-whisper-transcription/
  - whisper.cpp CPU（AVX2）実行速度議論  
    https://github.com/ggml-org/whisper.cpp/issues/611
- **動画エンコード（NVENC）**:
  - NVIDIA Video Codec SDK 公式ベンチマーク  
    https://developer.download.nvidia.com/designworks/video-codec-sdk/Video-Benchmark-Ada-July-2023.pdf
  - FFmpeg ハードウェアエンコード比較資料（Streaming Learning Center）  
    https://streaminglearningcenter.com/wp-content/uploads/2019/05/SME-2019-FFmpeg-Hardware.pdf
- **軽量LLM（7B Q4 / llama.cpp / Ollama）**:
  - LocalScore GPU Benchmark（RTX 3060 12GB / tok/s）  
    https://www.localscore.ai/accelerator/43
  - ModelFit RTX 3060 12GB 推論・VRAM評価  
    https://modelfit.io/gpu/rtx-3060/
  - Zenn（RTX 3060 12GB スペック・帯域）  
    https://zenn.dev/dalab/articles/574b7fd4c42313
  - VirtualizationHowTo（GTX 1060 6GBでのAIワークロード検証・VRAM制約）  
    https://www.virtualizationhowto.com/2025/05/still-worth-it-running-ai-workloads-on-a-gtx-1060-in-2025/
- **画像生成（Stable Diffusion）**:
  - Tom's Hardware（RTX 3060 12GB GPU比較・SDベンチマーク）  
    https://www.tomshardware.com/pc-components/gpus/rtx-4060-vs-rtx-3060-12gb-gpu-faceoff
  - GIGAZINE（Stable Diffusion GPUベンチマーク一覧）  
    https://gigazine.net/gsc_news/en/20230126-stable-diffusion-gpu-benchmarks/
