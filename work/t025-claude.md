# T025 YouTube自アカウント動画の編集パイプライン — 手順書（クララ / 2026-12-13）

対象は森田さん自身のYouTubeアカウントの動画のみ（権利許可済み）。
取得は YouTube Studio のダウンロード等の公式手段のみ。ログイン・ダウンロード操作は森田さんが行う。
本パイプラインはネット送信・ログイン・アップロードを一切しない（例外: faster-whisper のモデル初回ダウンロード）。

## 作ったもの

| ファイル | 役割 |
|---|---|
| `inbox-video\` (+ `README.txt`) | 動画受け取りフォルダ。元動画は読むだけで変更しない |
| `scripts\video_pipeline.py` | 本体。`scan` / `status` / `check` / `build` |
| `scripts\templates\jane-video-request.md` | ジェーンへの依頼文テンプレート（scan 時に文字起こしを差し込んで自動生成） |
| `scripts\test_video_pipeline.py` | テスト（Whisper はスタブ、ffmpeg があれば30秒サンプルで実書き出し） |
| `.gitignore` 追記 | 動画本体・`work\video\` を履歴に入れない |

## 全体の流れ

```
森田さん: YouTube Studio → 動画 → ダウンロード → inbox-video\ に保存
   ↓ python -I scripts\video_pipeline.py scan   （手動 or --watch）
work\video\<動画名>\ transcript.json / transcript.srt / jane-request.md / state.json
   ↓ jane-request.md をジェーンに渡す
ジェーン: カット候補・切り抜き候補を JSON で返す → work\video\<動画名>\plan.json に保存
   ↓ 森田さん（またはふわ）: 不要な候補を "adopt": false に
   ↓ python -I scripts\video_pipeline.py check <plan.json>
   ↓ python -I scripts\video_pipeline.py build <plan.json>        → edit.ps1（ffmpegコマンド一覧）生成
   ↓ 中身確認後: build <plan.json> --run（または edit.ps1 を実行）  → 対象PCで書き出し
work\video\<動画名>\out\ edited.mp4 / edited.srt / clip-<id>.mp4 / clip-<id>.srt
   ↓ 森田さんが最終確認（アップロードは森田さんが YouTube Studio で手動）
```

## 0. 事前準備（森田さんのPowerShell実行待ち）

- ffmpeg: `tools\ffmpeg\bin\ffmpeg.exe` に **導入済み**（T021 実測で動作確認済み、h264_qsv も可）
- faster-whisper: **未導入**（T021 bench 時点）。森田さんが次を実行:
  ```powershell
  cd C:\Users\hazam\ai-workspace
  powershell -NoProfile -ExecutionPolicy Bypass -File scripts\setup-free-tools.ps1
  ```
  未導入のまま scan すると「faster-whisper が未導入です」と表示して止まる（ジョブは pending、導入後の scan で再開）。
- 初回 scan 時に Whisper モデルを Hugging Face から自動ダウンロード（small ≒480MB、medium ≒1.5GB）。

## 1. 動画を置く

YouTube Studio →「コンテンツ」→ 対象動画の︙メニュー →「ダウンロード」。保存先を `C:\Users\hazam\ai-workspace\inbox-video\` にする。
- ダウンロード途中の `.crdownload` 等は拡張子で無視。最終更新から30秒未満のファイルも「書き込み中」として次回に回す（`--min-age` で変更可）。
- 同名でサイズが違う動画は `<名前>-2` のように別ジョブになる。

## 2. 文字起こし（scan）

```powershell
cd C:\Users\hazam\ai-workspace
python -I scripts\video_pipeline.py scan                 # 1回処理して終了
python -I scripts\video_pipeline.py scan --model medium  # 精度優先（遅い）
python -I scripts\video_pipeline.py status               # ジョブ一覧
```
主なオプション: `--model tiny|base|small|medium`（既定 small）、`--beam 5`（精度↑速度↓）、`--lang ""`（言語自動判定）、`--no-vad`（無音スキップ無効）、`--retry`（error ジョブ再処理）。
処理状況・エラーは `work\video\pipeline.log` に追記される。

### 自動で始めたい場合（常駐は勝手に登録していません）

- **前面で監視**（ウィンドウを開いている間だけ。Ctrl+C で停止）:
  ```powershell
  python -I scripts\video_pipeline.py scan --watch --interval 60
  ```
- **定期実行にしたい場合**（森田さんが判断・操作）: タスクスケジューラ →「基本タスクの作成」→ 毎日/ログオン時 → 操作「プログラムの開始」
  - プログラム: `python`　引数: `-I scripts\video_pipeline.py scan`　開始: `C:\Users\hazam\ai-workspace`
  - 二重起動は `work\video\.scan.lock` で防止（6時間以上古いロックは自動で無効）。
  - ※クララは登録していません（OS設定変更にあたるため）。

## 3. ジェーンへの依頼

`work\video\<動画名>\jane-request.md` をそのままジェーンに渡す（依頼文・出力形式・文字起こし入り）。
ジェーンの返答を `work\video\<動画名>\plan.json` に保存する。```json の囲みや前後の文章が残っていても読める。

plan.json の形式:
```json
{
  "cuts":  [{"start": "01:02.5", "end": "01:10", "reason": "言い直し", "confidence": "high", "adopt": true}],
  "clips": [{"id": "c1", "start": "03:15", "end": "03:58", "title": "…", "vertical": true, "adopt": true}],
  "notes": "…"
}
```
- 時刻は `mm:ss` / `hh:mm:ss` / 小数秒 / 秒数。`adopt: false` の候補は使われない。
- `vertical: true` は中央を 9:16 で切り出して 1080x1920 にする（被写体が端にいると切れる点に注意）。
- 別の場所の動画を使う場合は `"source": "パス"` を追加できる。

## 4. 検証と書き出し（check / build）

```powershell
python -I scripts\video_pipeline.py check work\video\<動画名>\plan.json   # 時刻・範囲・重複IDを検証
python -I scripts\video_pipeline.py build work\video\<動画名>\plan.json   # edit.ps1 を作るだけ（書き出さない）
python -I scripts\video_pipeline.py build work\video\<動画名>\plan.json --run              # 書き出し(x264)
python -I scripts\video_pipeline.py build work\video\<動画名>\plan.json --run --encoder qsv  # iGPUで約2倍速
```
- カット版 `out\edited.mp4`: カット区間以外をつないだ本編（再エンコード: x264 CRF20 / AAC 192k）。重なるカットは自動結合、0.3秒未満の端切れは捨てる。
- 切り抜き `out\clip-<id>.mp4`。
- 字幕 `out\*.srt`: 文字起こしの時刻をカット後の時間軸に写したもの。YouTube Studio の字幕アップロードに使える（誤字は要修正）。
- 既存の出力ファイルは上書きしない（ffmpeg `-n`、`--run` でも既存はスキップ）。作り直す時は古い out\ を archive\ へ移す。
- 目安（T021実測 i7-6700, 1080p30）: x264 medium ≒ 実時間の3倍速、h264_qsv ≒ 6倍速。

## 5. 最終確認（森田さん）

`out\` の動画を再生して、カットのつなぎ目・切り抜きの始まり/終わり・縦型の構図を確認。
アップロード・公開は森田さんが YouTube Studio で行う（パイプラインは何も送信しない）。

## 検証状況（正直に）

| 項目 | 状態 |
|---|---|
| コード作成・目視レビュー | 済 |
| 構文確認・テスト実行 (`python -m pytest scripts\test_video_pipeline.py`) | **未実行**: 今回のセッションでは python/ffmpeg 実行が承認待ちで動かせなかった |
| ffmpeg 実書き出し（trim+concat、縦型crop、-ss切り抜き） | **未検証**（テスト `test_build_real_ffmpeg` で T021 の30秒サンプルを使い自動確認する作り） |
| faster-whisper 文字起こし | **未検証**（未導入。API呼び出しは T021 の bench_whisper.py と同じ形） |
| 長尺動画（1時間超）の処理時間・依頼文の長さ | 未検証 |

**最初にやること（森田さん or 次の作業AI）**: `python -m pytest scripts\test_video_pipeline.py -q` を実行し、全件 pass を確認。
faster-whisper 導入後、短い自分の動画1本で scan → 依頼 → build --run を通しで試す。

## 既知の制限・注意

- 縦型は単純な中央切り出し（顔追跡なし）。
- カットはフレーム単位の再エンコードなので画質は CRF20 相当で再圧縮される（劣化は小さいが無劣化ではない）。
- 長い動画は jane-request.md が長くなり、ジェーンの入力上限を超える可能性がある（目安: 1時間で数万字）。その場合は分割して依頼する運用が必要。
- 音声のない動画にも対応（ffprobe で判定）。ffprobe が無い場合は音声ありとみなす。
