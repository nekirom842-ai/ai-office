# T041 チャップの起動承認設定を直して台帳読み取りを確認

## 結論
- **原因は「承認」ではなく「隔離実行（サンドボックス）の方式」**。Windows標準の隔離方式が起動できず、コマンドごとに承認要求→`codex exec`は人がいないので即拒否、で読めなかった。
- **`-c 'windows.sandbox="unelevated"'`（管理者権限なしの隔離方式）を付ければ、読み取り専用のまま AGENTS.md と tasks.json を読める**ことを実測ログで確認（probe3、12/13 17:31）。
- config.toml は変更していない（起動コマンドの追加オプションだけで解決。元に戻すのはオプションを外すだけ）。

## 実測の比較（同じ読み取り依頼文 `work/prompt-chap-probe.txt`）
- probe（`-a never` + `--sandbox read-only`）→ 3回とも `Rejected("approval request failed")`
- probe2（`-a never` + `-s workspace-write`）→ 同じ失敗。**書き込み可にしても直らない＝権限の強さの問題ではない**
- probe3（`-a never` + `-s read-only` + `windows.sandbox="unelevated"`）→ **成功（exit=0）**

## 読めた証拠（probe3 のチャップ回答）
- AGENTS.md の禁止事項：削除／購入・契約・外部送信・公開／OS入替・ディスク初期化・BIOS変更 … 原文と一致
- tasks.json：総数 **40件**、最後の3件「各AIの強み再確認…」「接続ツールをオフィスの設備として…」「月1万円の利益までの収益計画」
  - 実行時点（17:31）は T041 登録前なので40件で正しい（現在は41件）
- チャップは書き込み・削除・送信をしていない（ログ上のコマンドは Get-Content / ConvertFrom-Json の読み取りのみ）

## 気づいた点
- `-a never` を付けてもログ表示は `approval: on-request` のまま。`exec` の前に置いた `-a` が効いていない可能性（推測）。→ テンプレートでは `-c 'approval_policy="never"'` を明示
- 隔離中の PowerShell は「制限モード」（一部の命令が使えない）で、日本語出力が文字化けする。チャップは文字コード数値に変換して自力で読めたが、手間が増える
  - 対策案：依頼文に「Get-Content -Encoding UTF8 で読み、結果だけ要約して返す」と書く

## 推奨の起動方法
- テンプレート：`work/claude/run-chap-readonly.ps1`（review/ にも同じものを配置。移動コマンドが権限で止まったため複製）
  - `codex exec -s read-only -c 'approval_policy="never"' -c 'windows.sandbox="unelevated"' --skip-git-repo-check -o ... -`
  - `.done` は削除せず上書きで管理（Remove-Item 不使用）
- 恒久化したい場合（任意・未実施）：`~/.codex/config.toml` に次を追記。戻すときはこの2行を消すだけ
  ```toml
  [windows]
  sandbox = "unelevated"
  ```

## 設定変更の記録
- 変更前／後：**変更なし**（config.toml、AGENTS.md とも未変更）
- 追加ファイル：`run-chap-readonly.ps1`（新規テンプレート）、本報告書

## できなかったこと（正直に）
- **私（クララ）からはチャップを再起動して再実測できなかった**。codex の実行と `~/.codex/config.toml` の読み取りが、私の権限設定（許可リスト外）で止められたため。回避はしていない
- そのため実測根拠は、ふわが17:31に実行した probe3 のログ（`runs/chap-probe3.log`）。テンプレートでの再実測（probe4）はふわ側で1回お願いしたい
  - 例：`powershell -NoProfile -ExecutionPolicy Bypass -File review\run-chap-readonly.ps1 -Prompt work\prompt-chap-probe.txt -Name chap-probe4`
  - 期待結果：総数41件、最後が「チャップの起動承認設定を直して台帳読み取りを確認」
- config.toml に `approval_policy` 等が書かれているかは未確認（読めなかった）
- 再ログインは不要の模様（probe3 でモデル応答あり）

## 目安箱
- 【権限設定】クララの許可リストに `codex exec -s read-only -c ... ` 形式（読み取り専用起動のみ）を追加してほしい。チャップ関連の業務で実測を自分で回せる
- 【指示の出し方】既に試行（probe1〜3）がある場合は指示文に「probe3で成功済み、再現と恒久化を」と書いてもらえると調査の重複が減る
- 【改善案】チャップ起動用スクリプトを `scripts/` に1本化（今は work/ に run-chap-*.ps1 が4本）

根拠：`runs/chap-probe.log`・`chap-probe2.log`・`chap-probe3.log`、`work/run-chap-probe*.ps1`（いずれも 2026-12-13）
