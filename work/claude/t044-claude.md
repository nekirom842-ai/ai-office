# T044 配信動画の切り抜き編集（自分の配信.mp4）— クララ初動報告

## 結論
- **「自分の配信.mp4」はまだPCに届いていない**（inbox-video は README.txt のみ）。文字起こしは未着手、レンダリングもしていない
- 受け入れ準備はできている: 宛先パス確定、空き容量は十分、ffmpeg は動作確認済み
- **faster-whisper（DLL問題）は今回も未確認**。このセッションでは Python の文字起こし実行が権限で止められた。記録上は過去3回とも失敗で、「直った」記録はワークスペース内に見当たらない → 受入前に森田さんかふわに1行コマンドで確認してほしい（下記）

## PC側の確認結果（2026-12-13 実測）
- **宛先パス**: `C:\Users\hazam\ai-workspace\inbox-video\`（ファイル名は `自分の配信.mp4` のままでよい）
- **ファイル**: なし（`video_pipeline.py status` も「ジョブなし」）
- **空き容量**: Cドライブ 約178GB空き。受入3.7GB＋作業分（文字起こし数MB、切り抜き書き出し数百MB）に十分
- **ffmpeg**: `tools\ffmpeg\bin\ffmpeg.exe`（9.1）起動OK。スクリプトは自動でここを使う
- **faster-whisper**: 実行できず未確認
  - 過去の記録 `work\claude\t021-bench\results.md`: 12/13 03:04・03:05・03:39 の3回とも「NOT INSTALLED or failed」
  - 「T021でVC++ランタイム修正後にsmall成功」の記録は見つからなかった（別PC・別記録にあるなら場所を教えてほしい）
  - 確認コマンド（森田さんかふわが実行、2〜5分。初回は small モデル約480MBを自動取得）:
    `powershell -NoProfile -ExecutionPolicy Bypass -File scripts\bench-t021.ps1 -SkipFfmpeg -SkipOllama -WhisperModels small`
    → 結果は `work\claude\t021-bench\results.md` の末尾に追記される。表に文字が出れば成功、`failed`/`ERROR` なら DLL問題が残っている

## ふわへ: 転送のやり方（推奨）
- **分割はいらない**（3.7GBは1ファイルのままで問題なし）
- 推奨: このPCのブラウザで Google Drive「動画受け取り」→「自分の配信.mp4」をダウンロード → 終わってから `inbox-video\` へ**移動**（同じCドライブなので一瞬）
  - Driveは大きいファイルで「ウイルススキャンできません」確認が出る。森田さん本人の動画なので「ダウンロード」で進めてよい
  - Google ドライブ（パソコン版アプリ）が入っていれば、そこからコピーでも可
- **所要時間（計算値・推定）**: 回線 100Mbps で約5分、30Mbps で約17分、10Mbps で約50分
- 受入確認: エクスプローラーのサイズが Drive 表示（約3.7GB）と一致すること。途中ファイル（`.crdownload`）は動画扱いされないので誤処理はしない
- ダウンロード途中のファイルを直接 inbox-video に置かないこと（念のため、スクリプトは最終更新から30秒経ったものだけ処理する）

## 受入後すぐの手順
1. （DLL確認が済んでいれば）`python -I scripts\video_pipeline.py scan` を1回実行 → 文字起こし
   - 出力先: `work\video\自分の配信\`（`transcript.json`／`transcript.srt`／`jane-request.md`。約1時間を超えると `jane-request-part1.md`…に自動分割）
   - 所要時間は未実測。small・CPUで実時間の数分の1〜同程度と推定（数時間の配信なら1時間以上かかりうる）
   - 失敗したら `state.json` に原因が残る。直した後は `--retry` 付きで再実行
2. ジェーンに `jane-request*.md` を渡し、切り抜き候補を `plan.json` 形式で返してもらう（分割時は `merge` でまとめる）
3. `python -I scripts\video_pipeline.py check work\video\自分の配信\plan.json` で形式確認 → **候補一覧を森田さんに提示し承認をもらう**
4. 承認後にだけ `build ... --run` で 9:16・字幕付き書き出し（縦型の位置は `crop_x`）→ `out\`
5. チャップ（またはふわ）が検証 → 森田さん最終確認

## 分担
- ふわ: Driveから取得 → inbox-video へ移動、DLL確認コマンドの実行依頼
- クララ: 文字起こし実行、ジェーン用材料の整理、承認後のレンダリング
- ジェーン: 切り抜き候補出しのみ（文字起こし後に呼ぶ）
- 森田さん: 候補承認、最終確認
- チャップ: 書き出し結果の検証

## 目安箱
- 【権限・効率化】クララの許可リストに `python -I scripts\video_pipeline.py scan`（`--retry` 含む）と `python -I scripts\bench_whisper.py *` を足してほしい。今回は実測が止まり、DLL状態を確かめられなかった
- 【指示の出し方】「〜で成功済みのはず」と書くときは、記録の場所（ファイル名）も添えてほしい。探す手間と、記録と食い違ったときの判断が速くなる
- 【改善案】Driveから受け取ったら「受入完了（サイズ一致）」をふわが台帳に1行書く決まりにすると、クララが自動で文字起こしに入れる

根拠: inbox-video・work\video 一覧、Get-PSDrive、ffmpeg -version、video_pipeline.py status、work\claude\t021-bench\results.md（いずれも 2026-12-13 確認）。転送時間は 3.7GB÷回線速度の計算値。
