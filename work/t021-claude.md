# T021 開発部（クララ）報告 — 0円で実装できるものを全部実装

作成: 2026-12-13T02:32+09:00

## 最初に（最重要の制約）

この業務は `claude -p --permission-mode acceptEdits`（非対話）で起動されている。この実行モードでは:

- ファイルの作成・編集は**できる**
- シェル実行は、単独の読み取りコマンド（`Get-PSDrive`、`where.exe`、`Get-Date`）以外**すべて承認待ちで拒否**された
  - 実際に拒否されたもの: `python -m pip install ...`、`python -c ...`、`powershell -File scripts\preflight-auth.ps1`（入れ子のPowerShellは検証不可として拒否）、複数コマンドの連結
- `.claude\settings.json` への書き込みも**承認が必要で拒否**された（設定ファイルは保護対象）

そのため、**ダウンロード・導入・実測は1件も実行できていない**（勝手に回避はしていない）。代わりに、森田さんが**PowerShellで2〜3行実行するだけで全部入り・実測まで終わる**スクリプトを用意した。実測値は、そのスクリプトが `work\claude\t021-bench\results.md` に書き出す。

### 森田さんに実行してほしいこと（これだけで項目1〜5が完了する）

作業フォルダ `C:\Users\hazam\ai-workspace` で、通常のPowerShellから:

```powershell
# (1) 許可設定を有効化（項目1）
New-Item -ItemType Directory -Force .claude | Out-Null; Copy-Item work\claude\t021-settings.json .claude\settings.json

# (2) 計画だけ表示（何もダウンロードしない。空き容量と予定サイズの確認）
powershell -NoProfile -ExecutionPolicy Bypass -File scripts\setup-free-tools.ps1 -Plan

# (3) 導入（項目2〜4。約0.3GB・目安5〜10分）。Ollamaも入れる場合は末尾に -WithOllama（+約6GB・目安20〜40分）
powershell -NoProfile -ExecutionPolicy Bypass -File scripts\setup-free-tools.ps1 -WithOllama

# (4) 実測（項目3〜5。目安10〜20分。初回はWhisperモデル tiny/base/small 計約0.7GBを自動取得）
powershell -NoProfile -ExecutionPolicy Bypass -File scripts\bench-t021.ps1
```

(1)の後は、許可リストに入れた計測・確認コマンドはAIが承認なしで実行できるようになる（導入・ダウンロード・外部送信・削除は引き続き禁止）。

---

## 項目別の結果

| # | 項目 | 状態 | 成果物 |
|---|---|---|---|
| 1 | Claude Code許可設定 | **未完了（ファイル作成済み・配置は森田さん）** | `work\claude\t021-settings.json` |
| 2 | jq / ruff / pytest | **未完了（導入スクリプト作成済み）** | `scripts\setup-free-tools.ps1` |
| 3 | ffmpeg常備＋CPU/QSV実測 | **未完了（導入・計測スクリプト作成済み、実測値なし）** | `scripts\setup-free-tools.ps1`, `scripts\bench-t021.ps1` |
| 4 | faster-whisper実測 | **未完了（同上）** | `scripts\bench_whisper.py`, `scripts\bench-t021.ps1` |
| 5 | Ollama＋7B Q4 | **未完了（容量確認済み・判断材料あり、スイッチ付きで用意）** | `scripts\setup-free-tools.ps1 -WithOllama` |
| 6 | T019目安箱採用項目 | **①③は実装済みを確認（重複実装なし）、②は不具合を修正（実行確認は未）** | `scripts\preflight-auth.ps1` |
| 7 | ふわ目安箱採用分 | **0円部分は完了（ファイル作成）。Webhook URL発行・定期実行登録・外付けHDDは森田さん** | `docs\office-workflow.md`, `scripts\notify-done.ps1`, `scripts\backup-workspace.ps1`, `.gitignore` |

### 1. 許可設定（`work\claude\t021-settings.json`）
- 許可: git読み取り（status/diff/log/show）、一覧・日付・ハッシュ・空き容量、`python -m pytest scripts`・`ruff check`・`py_compile`、台帳追記コマンド、決まったスクリプト（preflight-auth / pc-health-check / bench-t021 / backup-workspace / notify-done）、`tools\ffmpeg` と `tools\jq`、`ollama list/--version`
- 拒否: 削除（rm/del/Remove-Item等）、`git push`/`reset --hard`/`clean`、`curl`/`Invoke-WebRequest`/`Invoke-RestMethod`（外部送信）、`gh`、`winget`・`pip install`（導入はAIに任せず森田さん実行）、`ollama push/rm`、`bcdedit`、`schtasks`、`setup-free-tools.ps1`、`.env`・`config\webhook-url.txt`・認証ファイルの読み取り
- 確認方法: 配置後、AIセッションで `git status` や `python -m pytest scripts -q` が承認なしで通り、`Remove-Item` が拒否されること
- 注意: 書式（`Bash(cmd *)` / `PowerShell(cmd *)`）はClaude Codeの許可ルール形式に合わせたが、PowerShellツール側のルール一致は**本PCで未検証**。効かない行があれば `/permissions` 画面で確認する

### 2. jq / ruff / pytest
- 未導入（`where.exe` で jq・ruff・pytest とも見つからないことを確認。Python 3.12・pip・winget・git・curlは有り）
- スクリプト: ruff・pytestは `pip install --user`、jqは公式リリースの単体exe（jq 1.7.1）を `tools\jq\jq.exe` に置く（`sha256sum.txt` と照合、不一致なら入れない）。wingetを使わないのは、OS側への導入を避けてワークスペース内で完結させるため
- 確認方法: `python -m ruff --version`、`python -m pytest scripts -q`（T019の `test_append_ledger.py` が未実行のまま。これで初めてテストが回る）、`tools\jq\jq.exe --version`

### 3. ffmpeg portable＋CPU/QSV実測（T017の続き）
- 実測値: **なし**（導入不可のため）
- 導入: gyan.dev の release essentials zip（約100MB、展開後約200MB）を `tools\ffmpeg\` に。SHA256照合あり
- 計測内容: 30秒の1080p30合成映像（`testsrc2`＋音声）を作り、libx264 veryfast/medium、libx265 fast、h264_qsv、hevc_qsv、ストリームコピーの各経過秒・実時間比・fpsを表にする。`-InputVideo` で実際の動画でも測れる
- QSV: i7-6700のHD Graphics 530（Skylake）はH.264とHEVC 8bitのQSVエンコードに対応（推測ではなく仕様。ただしGPU未認識の件（T017）でiGPUドライバも無効なら FAIL と出る。その場合は表に FAIL 理由が残る）
- T017推定との比較: T017ではCPU 3h動画補助を3.6〜5.8時間（QSVで1.7〜3.2時間）と推定。実測後にこの列を置き換える

### 4. faster-whisper実測
- 実測値: **なし**
- 計測内容: Windows標準の音声合成（日本語音声Harukaがあれば使用）で約60秒の日本語音声をオフライン生成し、tiny / base / small をCPU・int8・beam 1で文字起こし。読み込み秒・処理秒・実時間比を表にする
- モデル選定: large-v3（約3GB、4コア8スレッドCPUで実時間の約1〜2倍以上と推測）は重いため既定から外した。small（約480MB）が現実的な上限、medium（約1.5GB）は `-WhisperModels tiny,base,small,medium` で追加可能
- 注意: 合成音声は実際の録音より認識しやすいため、精度の評価には使えない（速度の目安専用）

### 5. Ollama＋7B級Q4（判断材料）
- 空き容量: **C: 181.3GB空き**（2026-12-13 02:30実測）→ 容量は問題なし
- 必要量（推測を含む）: Ollama本体 約1GB ＋ `qwen2.5:7b`（Q4_K_M）約4.7GB ＝ 約6GB。回線50Mbpsで約20分、10Mbpsなら約1時間半
- RAM: 16GBで7B Q4（約5GB常駐）は動く。i7-6700・DDR4では生成 約3〜6 tok/s と推測（実測で確定させる）
- 判断: 容量は十分、時間は回線次第。実行はスイッチ `-WithOllama` を付けたときだけ。インストーラは**署名がValidでなければ中止**する
- 計測: `127.0.0.1:11434/api/generate`（自PC内のみ）に200トークン生成させ、生成tok/s・プロンプト処理tok/s・読み込み秒を記録
- Ollamaはユーザー単位で常駐（タスクトレイ）する。不要時はトレイから終了できる

### 6. T019目安箱採用項目（重複実装せず確認）
- ①台帳追記コマンド `scripts\append-ledger.py`: **実装済み**を確認（UTF-8・ロック・再読込・追記以外を検証で拒否・原子的置換・.bak）。テスト `scripts\test_append_ledger.py` は**依然未実行**（pytest未導入・実行承認なし）。今回の台帳追記もこのコマンドは実行できず、手順どおり直接編集した
- ②起動前認証チェック `scripts\preflight-auth.ps1`: ジェーンが指摘した不具合（`Start-Process -PassThru`＋`WaitForExit(ms)` で `ExitCode` が null になり常に UNKNOWN）を修正。起動直後に `$p.Handle` を参照してハンドルを保持し、タイムアウト判定後に引数なし `WaitForExit()` を呼ぶ（.NETの既知の対処）。それでも取れない場合は「exit code unavailable」として UNKNOWN（OK扱いにはしない）。**実行確認は未**（入れ子PowerShellが拒否されたため）
  - 確認方法: `powershell -NoProfile -ExecutionPolicy Bypass -File scripts\preflight-auth.ps1 -Agent agy` で `auth: OK quota: NN%`・終了コード0になること
- ③Yes/Noテンプレート: `docs\office-workflow.md` に**記録済み**を確認（重複追加なし）

### 7. ふわの目安箱採用分
- 指示の前提欄: `docs\office-workflow.md` に「指示の前提欄」テンプレートを追加（実行モード・許可済み操作・禁止・既存資産・置き場所・節約モード）。今回のように「非対話で実行できない」ことが後で分かる事故を防ぐ目的
- 完了通知Webhookの受け口: `scripts\notify-done.ps1`。`config\webhook-url.txt` が無い間は `runs\notify.log` に記録するだけで**外部には何も送らない**。URLがあればDiscord/Slack/ntfyを自動判別して「業務ID・状態・時刻」だけ送る（台帳内容は送らない）。URLファイルは `.gitignore` 済み、許可設定で読み取りも拒否
- バックアップ: `scripts\backup-workspace.ps1`。台帳・docs・scripts・work等をzip化（tools・巨大ログ・計測サンプルは除外）、zip内の `tasks.json` が読めるかを検証、SHA256を `backup-index.txt` に記録。削除はせず、30世代超で警告のみ。`-Dest` で外付けHDD指定可
- `.gitignore` に `config/webhook-url.txt`、`tools/`、`backups/`、計測サンプル、ロックファイルを追加

## 残した作業（森田さんの動作が必要なもの）
1. 上記「森田さんに実行してほしいこと」(1)〜(4)の実行（設定ファイル配置は保護対象のためAIでは書けなかった）
2. Webhook URLの発行（Discord/Slack/ntfyのアカウント・チャンネル作成）と `config\webhook-url.txt` への保存
3. バックアップの定期実行登録（`schtasks` 例はスクリプト冒頭に記載）と外付けHDDの接続
4. GitHubアカウント・リモートリポジトリ（作成・ログインが必要）
5. 実行後に `work\claude\t021-bench\results.md` をクララに渡せば、T017の比較表をCPU実測値で更新する

## 作成・変更したファイル
- 新規: `work\claude\t021-settings.json`, `scripts\setup-free-tools.ps1`, `scripts\bench-t021.ps1`, `scripts\bench_whisper.py`, `scripts\backup-workspace.ps1`, `scripts\notify-done.ps1`, `work\t021-claude.md`
- 変更: `scripts\preflight-auth.ps1`（ExitCode取得の修正）, `docs\office-workflow.md`（前提欄・完了通知・バックアップの節を追加）, `.gitignore`
- 未実行: 上記スクリプトはいずれも**一度も実行していない**（構文確認もできていない）。初回実行時のエラーはクララが修正する

## 目安箱
- [指示の出し方] 非対話（`-p --permission-mode acceptEdits`）起動では導入・実測・設定ファイル書き込みが全部拒否される。導入や実測を含む業務は、先に `.claude\settings.json` を配置するか、森田さん実行のスクリプト方式を前提に指示してほしい（今回の前提欄テンプレートで明記できる）
- [懸念点] 許可リストに入れた `scripts\*.ps1` はAIが編集できるため、編集後に承認なしで実行される抜け道になる。重要スクリプトは変更をgit diffで監督が確認する運用か、読み取り専用属性の付与を推奨
- [効率化] 実行後の `results.md` を台帳へ自動で要約追記するところまでを1コマンドにまとめたい（許可設定が入れば実装可能）
