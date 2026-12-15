# muse Office拡張 Phase 1 環境調査（T065）

作成：クララ（Claude Code）／調査日：2026-12-16（実測と公式ページで確認）

## 結論
- **このPCのままで拡張は始められる。** node・python・git・バックグラウンド実行・外部APIへの接続は、どれも使える状態だった
- **すぐ使えて登録も要らない無料AIは Ollama（ローカル）だけ。** 導入済みで、qwen2.5 7B のモデルも入っている。ただしGPUがないので遅い（CPUだけで動かす）
- **Gemini CLI の無料枠は 2026-06-18 に終わった。** 無料で使える分は Antigravity CLI（ジェーンが使っている `agy`）に移った。新しく入れる意味はない
- **登録すれば無料で使えそうなもの：** Groq、OpenRouter（`:free` モデルは1日50回まで）、Gemini API（無料の分は入力がGoogleの改善に使われる）、Cloudflare Workers AI（1日10,000 Neurons まで）。登録は森田さんの作業
- **注意点1：台帳が止まっている。** `tasks/tasks.json` の最終更新は 12/14 00:49 で、T051 までしか載っていない。T052〜T065 は実行されたのに、台帳にもアプリにも出てこない
- **注意点2：Gitに保存されていない。** コミットは初期の3件だけ。未コミットのファイルが約425件あり、リモート（外部の保存先）もない

## 1. PCの状態（実測）
- OS：Windows 10 Home 22H2（ビルド19045、64ビット）
- CPU：Core i7-6700（4コア8スレッド）
- メモリ：15.7GB（調査時点の空きは10.1GB）
- ストレージ：Cドライブ 222GB のうち空き155GB
- GPU：内蔵の Intel HD 530 だけ。ローカルAIはCPUで動かすことになる
- 権限：管理者権限はない。そのため、許可画面（UAC）が必要なインストールは森田さんの操作が要る（T063 の Unity と同じ問題）

## 2. ネットワーク・外部API
- 次の7か所にはどれもつながった（名前の解決とポート443への接続で確認。中身のやり取りまではしていない）
  - Anthropic、Google（Gemini API）、Groq、OpenRouter、Cloudflare、ollama.com、OpenAI
- HTTPで中身を取りに行く試験は、こちらの実行許可が下りずにできなかった。公式ページは別の取得手段で問題なく読めた
- 指示アプリのサーバーは 127.0.0.1:8765 で動いている（外には公開されていない）

## 3. コマンドラインの道具（実測）
| 道具 | 状態 |
|---|---|
| node / npm | v26.15.0 / 11.21.3 |
| python / pip | 3.12.10 / 25.0.1 |
| git | 2.56.1 |
| claude（クララ） | 2.1.346 |
| codex（チャップ） | 0.177.4。ChatGPTアカウントでログイン済み |
| agy（ジェーン） | 1.5.31 |
| ollama | 0.40.22。普段は止まっていて、使うときに起動する |
| winget | 1.30 |
| gh・gemini・docker・uv | 入っていない |

- 新しい道具は npm・pip・winget で入れられる。ただし管理者の許可が要るものは森田さんの操作が必要

## 4. バックグラウンド実行
- できる。隠しウィンドウでのプロセス起動も、PowerShellのジョブも正常に終わった
- タスクスケジューラ：登録の読み取りはできた。「AI Office Server」と「ai-office-t065-dev」（この作業）は実行中
- `ai-office-*` の登録が約75件たまっている。使い終わった T011〜T064 の分もそのまま残っている

## 5. Gitの状態
- ブランチは `master`、コミットは3件（最新は「T008 GPU proposals…」）
- 変更済みが12件、まだGitに登録していない新しいファイルが約413件
- リモートなし。このPCが壊れると履歴ごと失う（バックアップは `scripts/backup-workspace.ps1` があるが、今回は動かしていない）
- `.pytest_cache` が読めないという警告が出る（目安箱B01で既に挙がっている）

## 6. いまのAI体制と利用枠（確認できた範囲だけ）
| AI | 中身 | ログイン | 利用枠の残り |
|---|---|---|---|
| ふわ（Muse） | 監督 | — | このPCからは確認できない |
| クララ | Claude Code | OK | 不明。自動では取れない（`preflight-auth.ps1` の結果も unknown） |
| ジェーン | Antigravity CLI（agy） | 確認できず（今回の確認は exit 1。期限切れか一時的な失敗かは分からない） | 不明 |
| チャップ | Codex CLI | ChatGPTでログイン済み | 不明。残りを表示する手段は今回見つからなかった |
| ローカル | Ollama + qwen2.5 7B | 不要 | 上限なし（PCの性能だけが制限） |

- ペース判定の決まりは `docs/quota-pace.md` にあるが、記録先の `runs/quota-log.csv` はまだ作られていない

## 7. 無料AI候補（公式ページで確認）
| 候補 | 無料で使える分 | 認証のしかた | 気をつける点 |
|---|---|---|---|
| Gemini CLI | **個人の無料枠は終了**（2026-06-18 に Antigravity CLI へ移った） | — | 入れなくてよい |
| Antigravity CLI（参考） | 無料プランあり。1週間ごとに枠が戻る。上限の数字は公開されていない | Googleアカウント（導入済み） | 使えるモデルは Gemini 4 Hydrogen のみ |
| Gemini API | 無料枠あり（Flash系の一部モデル）。文章生成モデルの1分・1日あたりの上限は、ログイン後の画面でしか見られない | AI StudioでAPIキーを発行 | 無料分は入力がGoogleの改善に使われ、人が読むこともある。18歳以上が条件。規約上は仕事・開発向け |
| Groq | 無料プランあり。無料プランの数字は確認できず（公開表は有料の Developer プランの値で、gpt-oss-20b なら1分10回・1日100回） | コンソールでAPIキーを発行 | 入力を学習に使わないと規約に書いてある。有料に上げるときだけカード登録が要る |
| OpenRouter | `:free` モデルが1分20回・1日50回まで（累計$10以上購入すると1日1,000回） | APIキー（Bearer） | 失敗した呼び出しも回数に数える。モデルによっては入力を保存・学習に使う |
| Cloudflare Workers AI | 1日10,000 Neurons まで（毎日 0:00 UTC に戻る）。超えるとエラーになり、勝手に課金はされない | アカウントID ＋ APIトークン（Workers AI の Read/Edit 権限） | カードが要るかどうかは公式ページに書かれていない |
| Ollama（ローカル） | 自分のPCで動かす分は無制限。アカウント不要 | 不要（localhost:11434。OpenAI互換の窓口あり） | CPUだけなので遅い。クラウド版は従量課金なので使わない |

- 共通：APIキーは `.env` などGitに載らない場所に置く。報告書やコードには書かない

## 8. 既存のタスク管理との重なり
- 指示アプリ（`dashboard/`）と台帳（`tasks/tasks.json`）は同じものの表と裏。正しい記録は台帳1つだけ
- **拡張で新しい台帳やアプリを作ると二重管理になる。** 今の台帳を広げる形がよい
- 台帳とは別に動いている仕組みがある
  - 棚（`docs/backlog.md`）
  - 利用枠のペース判定（`docs/quota-pace.md`）
  - タスクスケジューラの起動用スクリプト（`work/run-*.ps1`）
- **台帳の遅れ**：T052〜T065 は「起動スクリプト → ログ」だけで回っていて、台帳に登録されていない。だから `append-ledger.py` で T065 を書き込めない（手で編集するのは禁止）
- 棚の **B04（利用枠メモ）** は、今回の6章・7章とほぼ同じ内容。B04 はこの報告で済んだ扱いにできる

## 9. 森田さんにお願いしたい操作
1. **台帳に T052〜T065 を登録する**（ふわに依頼）
   - 指示アプリの「指示を出す」で登録するか、ふわが `append-ledger.py` の運用で追記する
2. **ジェーンのログイン確認**
   - PowerShellで `agy` を起動し、ログインを求められたら画面の案内どおりGoogleでログインする
   - 終わったら `scripts\preflight-auth.ps1 -Agent agy` を実行し、`auth: OK` と出るか確認する
3. **利用枠の手入力**（クララとチャップの分）
   - Claude：claude.ai の 設定 → 使用状況（Usage）で残りの%を見る
   - ChatGPT／Codex：ChatGPT の設定画面で、Codexの使用状況を見る
   - 見た数字をふわに伝える（`docs/quota-pace.md` の手入力の手順）
4. **無料APIを使う場合だけ**（任意。1つずつ承認してから進める）
   - Groq：https://console.groq.com にログイン → API Keys → Create API Key
   - OpenRouter：https://openrouter.ai でアカウント作成 → Keys → Create Key（クレジットは買わない）
   - Gemini API：https://aistudio.google.com/apikey → APIキーを作成（無料分は入力がGoogleに使われることを了承したうえで）
   - Cloudflare：https://dash.cloudflare.com で無料アカウント作成 → My Profile → API Tokens → 「Workers AI」テンプレートで作成。アカウントIDも控える
   - 発行したキーは、チャットや報告書には貼らない。ワークスペースの外の `.env` か Windows の環境変数に、森田さん自身が入れる
5. **Gitのバックアップ方針を決める**：今の状態をコミットするか、どこにリモートを置くか（GitHubの非公開リポジトリなど）
6. **使い終わったスケジューラ登録の整理を許可するか**（約70件。消すのではなく、無効にするだけでもよい）

## 出典（確認日 2026-12-16）
- Gemini CLI：https://github.com/google-gemini/gemini-cli ／ https://geminicli.com/docs/resources/quota-and-pricing
- Antigravity：https://antigravity.google/pricing/ ／ https://antigravity.google/docs/plans/
- Gemini API：https://aistudio.google.com/docs/pricing ／ https://aistudio.google.com/docs/rate-limits ／ https://aistudio.google.com/docs/terms
- Groq：https://console.groq.com/docs/rate-limits ／ https://console.groq.com/docs/billing-faqs ／ https://console.groq.com/docs/legal/services-agreement ／ https://console.groq.com/docs/openai
- OpenRouter：https://openrouter.ai/docs/api-reference/limits ／ https://openrouter.ai/pricing ／ https://openrouter.ai/docs/faq ／ https://openrouter.ai/terms
- Cloudflare：https://developers.cloudflare.com/workers-ai/platform/pricing/ ／ https://developers.cloudflare.com/workers-ai/platform/limits/ ／ https://developers.cloudflare.com/workers-ai/get-started/rest-api/
- Ollama：https://docs.ollama.com/api ／ https://docs.ollama.com/faq ／ https://ollama.com/pricing
