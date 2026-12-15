# AIオフィス業務フロー

画面上に会社のオフィスがあり、各部署が1つの業務を分担して取り組む形を目標とする。
GPU問題は最初の業務にすぎず、あらゆる問題解決・制作・調査・日常業務を同じ流れで回す。

## 部署

- **監督室（ふわ）**：指示受付、提案の取りまとめ、分担決定、進捗管理、最終報告
- **開発部（Claude Code）**：構築、実装、ファイル作業、自動化
- **調査部（Gemini系）**：調べもの、ファクトチェック、代替案
- **検証部（担当外のAI）**：成果物の検収、指摘、再現確認。作った本人は検証しない
- **GPUラボ（ローカルモデル）**：GPU復旧後に追加。生成、文字起こし、分類、監視
- **社長室（森田さん）**：指示、最終承認、物理作業、購入・削除・公開の決定

## 業務の流れ

1. **指示受付**：森田さんの指示を `inbox/` とタスクボードに登録する（状態: `intake`）
2. **提案**：関係する各AIが進め方・分担案・リスクを提案する（状態: `proposal`）
3. **分担決定**：監督が提案を比較して担当と検証者を決め、サブタスクに分ける（状態: `assigned`）
4. **作業と過程報告**：担当が作業し、区切りごとに進捗率と報告を残す（状態: `in_progress`）
5. **検証**：担当外のAIが成果物を検証し、合格か差し戻しを判定する（状態: `verification`）
6. **進捗確認**：監督が全タスクの進捗を確認し、滞留やブロックを森田さんに知らせる
7. **完成と報告**：検収済み成果物を `done/` に置き、結果と残課題を報告する（状態: `done`）

小さな業務では提案フェーズを省略してよい。大きな業務、費用や取り返しのつかない操作を含む業務では省略しない。

## タスクの必須項目

- `phase`：intake / proposal / assigned / in_progress / verification / done / blocked
- `owner`：担当、 `verifier`：検証者（担当と別人）
- `progress`：0〜100の進捗率
- `proposals`：各AIの提案（提案者、内容、所要見込み、リスク）
- `subtasks`：分担した小タスク（担当、状態）
- `reports`：過程報告（時刻、担当、内容）
- `verification`：検証結果（検証者、判定、根拠）

## 自動化の段階

- 第1段階：タスクボードと共有ログを正とし、各AIが読んで動く。画面はオフィス表示
- 第2段階：監督が定期的にボードを確認し、提案依頼・差し戻し・進捗報告を自動で回す
- 第3段階：GPUラボが常駐し、生成・文字起こし・監視を夜間も含めて自動実行する

利用枠（Claude / Geminiの上限）を浪費しないよう、提案は短く、指摘と修正の往復は最大2回までとする。

## 台帳への追記（T019-1）

`tasks/tasks.json` は全AIが共有する。直接編集すると同時書き込みで壊れることがあるため、追記は次のコマンドで行う。
UTF-8固定、ロック付き、追記以外の変更はしない（検証して違えば書かずに失敗する）。

```powershell
# 本文を UTF-8 のテキストに保存してから追記する（PowerShellの直接引数は文字化けしやすいので避ける）
python scripts\append-ledger.py --task T019 --agent claude --content-file work\t019-proposal.txt
# 書き込まずに検証だけ行う
python scripts\append-ledger.py --task T019 --agent claude --content-file work\t019-proposal.txt --dry-run
```

- `--field reports` で reports に追記できる。`--at "YYYY-MM-DD HH:MM"` で時刻を指定できる（省略時は現在時刻）
- 失敗（終了コード1）時は台帳を変更していない。直前の1世代を `tasks\tasks.json.bak` に残す
- テスト: `python scripts\test_append_ledger.py`（一時複製に対して実行。同時8件の書き込みも確認）
- 限界: 手で `tasks.json` を開いて保存する操作はロックの対象外。追記は必ずこのコマンドを使う

## 起動前の認証チェック（T019-2）

クララ・ジェーンを起動する前に、認証が切れていないかと残量を確認する。認証ファイルの中身は読まず、パスワードやAPIキーも扱わない。
CLIが公開する状態確認の結果だけを分類して表示する。

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File scripts\preflight-auth.ps1 -Agent claude
powershell -NoProfile -ExecutionPolicy Bypass -File scripts\preflight-auth.ps1 -Agent agy
```

- 終了コード: 0=すべてOK（起動してよい） / 1=認証切れ（起動しない・森田さんに再ログインを依頼） / 2=不明（確認できず。正常扱いせず報告してから判断）
- 残量は CLI が数値を返した場合のみ表示する。返さなければ `quota: unknown`（不明）
- 起動スクリプトの先頭に組み込む例: `& scripts\preflight-auth.ps1 -Agent claude; if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }`

**ジェーンによる検証手順（未実施のものを含む）**
1. 認証が有効な状態で `-Agent agy` を実行し、`auth: OK` と `quota: NN%` が出ることを確認
2. `claude auth status` が本PCで存在するか確認（`claude --help` で auth の有無を見る）。存在しなければ `claude` は必ず `UNKNOWN` になることを確認する
3. 認証切れを再現しにくい場合は、スクリプトの `NgPattern` に一致する文字列を実出力から確認し、判定が `EXPIRED` になるかを確認
4. 結果（終了コード・表示行）を報告に残す。出力に含まれるアカウント名は報告に貼らない

## Yes/No意見交換テンプレート（T019-3）

監督が「Yes/No」で意見を求めるときは、各AIが次の形で回答する。既存の手順書・台帳に同じ形式はなかったため、ここに記録する。

```
1. [業務ID 業務名]（立場：提案者／実装者／回答者／未関与）: Yes / No / Yes（条件付き）
   理由: 50字以内
   懸念: 1つ（なければ「なし」）
```

- 1件ごとに判定を1行で書き、理由と懸念は各1つに絞る
- 「未関与」の立場でも意見は書いてよいが、その旨を明記する
- 回答は台帳の該当業務の `proposals` に要点を入れ、詳細は `work\` に置く（`scripts\append-ledger.py` を使う）

## 指示の前提欄（T021・ふわ目安箱）

監督が各AIへ指示を出すときは、本文の先頭に次の「前提」欄を付ける。実行できない操作が後から判明して止まる（T017・T019・T021で発生）のを防ぐ。

```
【前提】
- 実行モード: 対話（承認できる） / 非対話（-p、承認不可＝許可リスト内の操作のみ）
- 許可済みの操作: 例) pip導入可・ダウンロード可（0円ツールのみ）・Python実行可
- 動作確認: 可（python・サーバー起動・ffmpeg等） / 不可（「未確認」と明記して提出）  ← T033追加
- Web閲覧: 可 / 不可（不可なら推測で埋めず「要確認」）  ← T033追加
- 意見の独立性: 他部署の意見は読まない / 読んでよい  ← T033追加
- 禁止: 削除・購入・外部送信・公開・ログイン 等
- 使う既存資産: 例) scripts\append-ledger.py, tools\ffmpeg
- 成果物の置き場所 / 台帳への書き方: work\<担当>\ ・ append-ledger.py
- 締め切り・節約モード: 例) 節約モードON・台帳300字
```

- 「非対話」のときは、`.claude\settings.json` の許可リストにない操作（任意のpython実行、パッケージ導入、設定ファイル書き込み）はできない前提で指示する
- 必要な導入・計測は、森田さんが一度だけ実行するスクリプト（例: `scripts\setup-free-tools.ps1`）にまとめて渡す

## 完了通知（T021・準備済み／送信は未設定）

- `scripts\notify-done.ps1 -Task T021 -DoneFile runs\T021-dev.done` を起動スクリプトの末尾に置く
- `config\webhook-url.txt` が無い間は `runs\notify.log` に記録するだけで、外部へは何も送らない
- 森田さんがWebhook URL（Discord・Slack・ntfyのいずれか）を発行して `config\webhook-url.txt` に1行で保存すると送信が有効になる（gitには入らない）

## バックアップ（T021・準備済み）

- `scripts\backup-workspace.ps1`（既定: `backups\` にzip。`-Dest E:\...` で外付けHDDへ。`-DryRun` で対象数とサイズの確認だけ）
- 削除はしない。30世代を超えると警告だけ出す。zip内の `tasks.json` が読めるかを毎回検証し、`backup-index.txt` にSHA256を記録する
- 定期実行（タスクスケジューラ登録）と外付けHDDの接続は森田さんの作業

## 目安箱から決めた運用ルール（T033・2026-12-13）

### 指示の出し方
- 指示は `scripts\templates\instruction-template.md` をコピーして書く（前提欄・見出し構成・件数・独立性・報告方法の欄がある）
- 見出し構成と使う数値を指示に入れる。軽量調査は実例数（3〜4件など）を最初に書く
- 各AIの独立意見が欲しいときは「他部署の意見は読まない」と書く
- 命名・候補出しは `scripts\templates\comparison-table.md` の1つの表に各AIが追記する
- 非対話起動は `scripts\templates\run-agent-template.ps1` を使う（許可リスト改変チェック→認証チェック→実行→消費時間記録→完了通知）

### 台帳（全AI共通・手編集禁止）
- 追記は全AIが `scripts\append-ledger.py` を使う。ファイルを開いて手で保存しない。使えない環境のAIは監督に本文を渡し、監督が追記する
- 項目のキーは `at`（時刻）・`agent`（AI名: claude / gemini / fuwa 等）・`content`（本文）の3つだけ。コマンドが自動で付ける
- `content` は「結論＋成果物パス＋目安箱」を300字以内。報告書からの要約は1コマンド:
  `python scripts\append-ledger.py --task T0XX --agent claude --summary-from work\t0xx-claude.md`
  （「結論」の節→無ければタイトル直後の本文、「目安箱」の節を80字まで、`詳細: パス` を付ける）
- 消費量は `usage` 欄へ: `--field usage --content "時間40分 / 利用枠 約30%"`（起動テンプレートは時間を自動記録）。月1回、監督が高コスト業務の型を見直す

### 調査メモの出典
- 数値・価格・仕様には**一次情報URL＋確認日**を必ず付ける（例: `https://... （2026-12-13確認）`）
- 検索結果のリダイレクトURL（google.com/url?、bing.com/ck/、vertexaisearch...）は貼らない。`python -I scripts\expand-url.py <URL>`（通信なし）で展開する。展開できないものは `--follow`（転送先を確認するだけの通信）か手動で確認

### お金と認証情報
- 有料サービスは、導入を提案する前に**公式サイトの価格ページ**で価格を確認し、URLと確認日を書く。推測の価格は「推測」と明記。契約・購入は森田さん
- APIキー・ログイン等の認証情報が要る導入は、着手前に担当の境界を決める: 発行・入力・保管は森田さん本人／AIはキーを読まない・書かない・表示しない／設定ファイルの置き場所（例: `config\`、gitに入れない）と、AIが触れないことを許可設定の deny で保証する

### 未テストで提出したとき・差し戻し
- 動作確認できなかった成果物は、報告の先頭に「未テスト（理由）」と書き、確認手順（コマンドと期待する結果）を添える
- 検証担当（`instructions\reviewer.md`）が実行し、不具合は「どこ／何が違う／再現手順」で担当へ差し戻す。担当は修正して再提出（往復は最大2回）
- 2回で直らなければ監督が森田さんに報告し、森田さん実行スクリプト方式に切り替える

### 許可リストの守り方（承認回避の対策）
- 許可リスト入りのスクリプトをAIが書き換えると、承認なしで何でもできてしまう。起動前に `python -I scripts\verify-allowlist.py` で、監督が確認した時点の中身から変わっていないかを確かめる（変わっていたら起動しない）
- スクリプトを変えたときは、監督が `git diff -- scripts .claude` で中身を見てから `python -I scripts\verify-allowlist.py --update`
- `.claude\settings.json` はAI（クララ）からは編集できない（T033で確認）。変更は監督・森田さんが行う。改善案は `work\claude\t033-settings-proposed.json`（許可リスト入りスクリプトのAI編集を「要承認」にする ask 規則と、AIによる `--update` 禁止を含む）
- 許可を足すのは読み取り専用・定型の安全な操作だけ。削除・外部送信・購入・公開・OS/BIOS変更は足さない

### PowerShellの許可が効かない件（T033で実測）
- 非対話（-p）で、`settings.json` の allow に書いた外部コマンド（python・ffmpeg・ollama・jq）は**PowerShell・Bashとも一致せず止まる**。deny は効く。読み取り系の標準コマンド（Get-ChildItem・Get-FileHash・git status 等）は単純な形なら通る
- `Get-ChildItem a,b` のような配列・`$()`・パイプを含む形は、許可済みでも「静的に検証できない」として止まる → **1行1コマンド・単純な引数**で書く
- `powershell -NoProfile ... -File scripts\xxx.ps1` は「入れ子のPowerShellは検証できない」として**許可リストに書いても必ず止まる**。`.\scripts\xxx.ps1` 直接呼びも止まった。決まったps1は森田さん・監督側（起動スクリプト内）で実行する
- `.claude\settings.json` の編集はAIからは拒否される（承認回避の防止として有効）
- 当面、非対話業務で python・ffmpeg の実行が要るものは「森田さん実行スクリプト方式」か対話起動にする。設定の直し方案は `work\claude\t033-settings-proposed.json`

## 利用枠のペースと消化タスク棚（T037・2026-12-13）

- 通常／余り／節約の判定（残り20%下限・リセット3日前まで温存）: `docs\quota-pace.md` 第1部
- 余りのときに回す棚: `docs\backlog.md`（森田さんが月1回まとめて承認）
- 棚からの自動起動は設計のみ（`docs\quota-pace.md` 第2部）。森田さんの承認と `config\backlog-auto-on.txt` が揃うまで動かさない
