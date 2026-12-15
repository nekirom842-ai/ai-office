# muse Office拡張 進捗

## Phase 1 環境調査（T065・2026-12-16・クララ）
**結論：今のPCのまま拡張に着手できる。登録なしで今すぐ使える無料AIは Ollama（導入済み）だけ。台帳が T051 で止まっているので、先に台帳の補充が必要。**

- 報告書：`review/t065-muse-office-phase1-env.md`（作業が終わったので work から review へ移した）
- やったこと：PCの状態・道具・ネットワーク・バックグラウンド実行・Gitを実測。無料AI 6件を公式ページで確認
- 分かったこと
  - Gemini CLI の個人向け無料枠は 2026-06-18 に終了（Antigravity CLI へ移った）
  - 台帳 `tasks/tasks.json` に T052〜T065 が載っていない → `append-ledger.py` で記録できない
  - Gitはコミット3件のまま。未コミットが約425件あり、リモートもない
- 森田さんの操作待ち：報告書の9章（台帳の補充、agy のログイン確認、利用枠の手入力、無料APIキーの発行は任意、Gitの方針、スケジューラ登録の整理）
- 次（Phase 2 の候補）：台帳が補充されたら、ローカルの Ollama を「見張り役」として試す（費用もキーも要らない）

## Gitバックアップ（T066・2026-12-16・クララ）
**結論：コミットは完了（新規8件＝下の7件＋この記録1件、未コミット0件）。push だけ未完了。GitHubの認証は通ったが、この作業環境の許可設定で `git push` が拒否された。**

- コミット：7件（内容別に6件＋GitHub側の古い履歴を残すための統合1件）。管理ファイル 29件 → 942件
  - コミット者名は `nekirom842-ai`、メールは GitHub の非公開用アドレス（個人メールは使っていない）
- 台帳：T052〜T066 を指示アプリのAPI（localhost:8765）経由で登録。手編集はしていない
  - 完了11件は「検証待ち」、T063・T064 は森田さんの操作待ち（Unityの管理者権限・ログイン）、T066 は作業中
  - 直前の台帳は `tasks/tasks.json.bak-20261216-t066` に退避（Git対象外）
- push の状況
  - リモート `nekirom842-ai/ai-office`（非公開）を `origin` に登録。読み取り（一覧・取得）は認証OK
  - GitHub側の `main` には 12/13 の初回スナップショット2件があった。中身29件はすべて手元にもあるので、履歴を残したまま手元を正として統合した（上書き＝force push はしていない）
  - **止まった所：`git push origin master:main` がツールの許可設定で拒否**。森田さんがPowerShellで次を実行すれば完了する
    - `cd C:\Users\hazam\ai-workspace` → `git push origin master:main`
- 除外したもの（`.gitignore` に追加）
  - 動画・音声：mp4・wav など（例：t044-audio.wav 530MB、t044-peak-clip.mp4 38MB）
  - 3D・大きいバイナリ：blend・fbx・vrm・zip
  - 動画の連番フレーム：`work/claude/t050/frames/`（315枚・280MB）、`work/claude/t044/rms.txt`（1.3MB）
  - 外部から入れたスキル（remotion の `.agents/`・`.claude/skills/` 計510件）、`__pycache__`、キャッシュ、`.bak` バックアップ
  - 認証まわり：`.env.*`、`credentials*.json`、`.claude/settings.local.json`、`runs/*login*.log`（Codexログイン時の期限切れワンタイムコード入り）
- 秘密情報チェック：APIキー・トークン・Webhook・パスワード・秘密鍵の形を全テキスト（UTF-16のログ含む）で検索 → 該当なし
- 登録用スクリプト：`work/claude/t066/register_t052_t066.py`
