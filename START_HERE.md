# 森田さんの作業手順（各AIへの指示出し）

画面に全部出す必要はありません。指示の全文はファイルに置き、各AIには「このフォルダを読んで」と短く伝えるのが正解です。
ダッシュボード画面は、部署の状態と業務の進捗を見るための掲示板です。

## 手順

1. このZIPを対象PCで展開し、`ai-workspace` フォルダを分かりやすい場所に置く（例: デスクトップ）
2. **ふわ（監督）**：何もしなくてよい。既にコンセプトを共有済み
3. **Claude Code（開発部）**：インストールしてログインし、`ai-workspace` フォルダで起動。最初のメッセージに `instructions/claude-code.md` の「貼り付け用プロンプト」を貼る
   - Windows PowerShellでのインストール: `irm https://claude.ai/install.ps1 | iex`
   - Git for Windowsが必要な場合がある
4. **Gemini系（調査部）**：Antigravity CLIをインストールしてログインし、同じフォルダで起動。`instructions/gemini.md` のプロンプトを貼る
   - Windows PowerShellでのインストール: `irm https://antigravity.google/cli/install.ps1 | iex`
   - CLIが使えない場合は、Geminiのチャットに `AGENTS.md` と `docs/office-workflow.md` を添付して同じプロンプトを貼る
5. **ChatGPT（任意）**：入れる場合だけ `instructions/chatgpt.md` を使う
6. 各AIの最初の返答（理解した役割と最初の提案）をふわに共有する。ふわが分担を確定してタスクボードを更新する
7. 日常の指示は指示アプリから出す：`scripts/start-dashboard.bat` を実行し、ブラウザの「指示を出す」タブで登録する。各AIはAPIで一斉閲覧し、提案・報告・検証を書き戻す（詳細は `docs/app.md`）

## 注意

- OS対策（T002）が決まる前に、常時稼働や外部公開の設定はしない
- ログイン操作とパスワード入力は森田さん本人が行う。AIにパスワードを渡さない
- インストールで警告が出たら、無理に進めず画面をふわに見せる
