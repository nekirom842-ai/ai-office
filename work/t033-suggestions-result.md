# T033 目安箱53件 対応一覧（ID別）

- 集計: 実装した 29件／実装済みだった 8件／判断待ち 16件／有料見送り 0件（計53件）
- 日付はすべて 2026-12-13。「未確認」= このPCの非対話実行ではpython・ps1を実行できず動作確認できていないもの（ID39参照）
- 監督向け: 各行の「対応内容」をそのまま decisionNote に使える長さにしてある

| ID | 仕分け | 対応内容 | 日付 | 根拠ファイル |
|----|--------|----------|------|--------------|
| 1 | 実装済みだった | Yes/No意見交換テンプレート（1件1行・理由50字・懸念1つ）をT019で手順書化済み。T033で指示テンプレートからも参照 | 2026-12-13 | docs/office-workflow.md「Yes/No意見交換テンプレート」 |
| 2 | 実装済みだった | UTF-8固定・ロック付き追記専用コマンドをT019で実装済み（テスト付き）。T033で要約追記・消費量欄を追加 | 2026-12-13 | scripts/append-ledger.py, scripts/test_append_ledger.py |
| 3 | 実装済みだった | 起動前認証チェックをT019で実装、ExitCode null不具合はT021で修正済み。T033で起動テンプレートに組み込み | 2026-12-13 | scripts/preflight-auth.ps1, scripts/templates/run-agent-template.ps1 |
| 4 | 実装済みだった | CPU実測（x264≒3倍速・QSV≒6倍速）はT021で実施済み。Whisper分の実測はID38で判断待ち | 2026-12-13 | work/t021-claude.md, scripts/bench-t021.ps1 |
| 5 | 実装済みだった | ffmpeg portable版を tools/ffmpeg/bin に常備済み（T021）。動画パイプラインもこれを優先使用 | 2026-12-13 | tools/ffmpeg/bin/ffmpeg.exe, scripts/video_pipeline.py |
| 6 | 実装済みだった | 前提欄「許可済みの操作（pip導入可等）」をT021で手順書化済み。T033で指示テンプレートの必須欄に | 2026-12-13 | docs/office-workflow.md「指示の前提欄」, scripts/templates/instruction-template.md |
| 7 | 実装した | 検証専任の指示書を作成（一次情報・実測値の突合、判定の書式、差し戻し）。0円の範囲（ジェーン・ローカルモデル・無料枠）で運用。有料プラン契約はしない | 2026-12-13 | instructions/reviewer.md |
| 8 | 判断待ち | 通知スクリプトは準備済み（T021）、T033で起動テンプレートの最後に組み込み。Webhook URL発行と config/webhook-url.txt への保存はねきろむさんの作業 | 2026-12-13 | scripts/notify-done.ps1, scripts/templates/run-agent-template.ps1 |
| 9 | 実装した | PC側: 前提欄を指示テンプレート化（実行モード・導入・動作確認・Web閲覧・独立性）、ふわの指示書に明記。アプリ内の前提欄UIはPC側では作れない→監督がMuseスペース側でテンプレート文を定型入力にする | 2026-12-13 | scripts/templates/instruction-template.md, instructions/fuwa.md |
| 10 | 判断待ち | バックアップスクリプトは準備済み（T021、zip＋SHA256検証、削除なし）。外付けHDD接続かGitHubプライベート作成、タスクスケジューラ登録はねきろむさんの作業 | 2026-12-13 | scripts/backup-workspace.ps1, docs/office-workflow.md「バックアップ」 |
| 11 | 実装済みだった | 許可リスト（読み取り系許可・削除/外部送信は拒否）はT021で設定済み。ただし外部コマンドの許可が効かない問題あり（ID39）。改善案を作成 | 2026-12-13 | .claude/settings.json, work/claude/t033-settings-proposed.json |
| 12 | 実装した | 調査メモの数値・価格に「一次情報URL＋確認日」を必須化。リダイレクトURL展開スクリプトを用意 | 2026-12-13 | docs/office-workflow.md「調査メモの出典」, scripts/expand-url.py |
| 13 | 実装した | 台帳contentは「結論＋パス＋目安箱」300字以内に統一。報告書から自動でこの形にする --summary-from を追加（テスト追加、未確認） | 2026-12-13 | docs/office-workflow.md「台帳」, scripts/append-ledger.py |
| 14 | 実装した | 修正版（T021）を起動テンプレートの先頭に組み込み（認証切れ・不明なら起動しない）。再テストはAI側から実行不可のため未確認 | 2026-12-13 | scripts/templates/run-agent-template.ps1, scripts/preflight-auth.ps1 |
| 15 | 実装した | 全AIの指示書（クララ・ジェーン・第2作業員・検証担当）に「台帳は append-ledger.py で追記、手編集禁止」を明記。使えない環境は監督に要約を渡す | 2026-12-13 | instructions/claude-code.md, instructions/gemini.md, instructions/chatgpt.md, instructions/reviewer.md, docs/office-workflow.md |
| 16 | 実装した | 未テスト提出時は先頭に「未テスト（理由）」＋確認手順を書く→検証担当が実行→不具合は差し戻し（最大2回）→だめなら森田さん実行方式、の手順を明文化 | 2026-12-13 | docs/office-workflow.md「未テストで提出したとき」 |
| 17 | 実装した | 有料サービスは提案前に公式価格ページでURL＋確認日を確認するルールを明記 | 2026-12-13 | docs/office-workflow.md「お金と認証情報」 |
| 18 | 実装した | 認証情報の担当境界（発行・入力・保管は本人、AIは読まない・書かない、置き場所とdeny設定）を明記 | 2026-12-13 | docs/office-workflow.md「お金と認証情報」 |
| 19 | 判断待ち | アプリ内の優先順位UIはスマホ側（Museスペース）の機能でPC側では実装不可。監督側でやること: 指示カードに「優先度: 高/中/低」を先頭に書く運用か、アプリ側の並べ替え機能の有無を確認 | 2026-12-13 | （PC側ファイルなし） |
| 20 | 実装した | 報告書→300字要約→台帳追記を1コマンド化（append-ledger.py --summary-from）。テスト追加（未確認）。非対話での実行はID39の解決が前提 | 2026-12-13 | scripts/append-ledger.py, scripts/test_append_ledger.py |
| 21 | 実装済みだった | 前提欄で「非対話なら許可リスト外は不可→森田さん実行スクリプト方式」をT021で手順化済み | 2026-12-13 | docs/office-workflow.md「指示の前提欄」, scripts/setup-free-tools.ps1 |
| 22 | 実装した | 許可リスト入りスクリプトのSHA256を監督確認時点で記録し、起動前に照合するチェックを作成（変わっていたら起動しない、AIの --update は禁止案）。AIによる settings.json 編集は拒否されることを確認。編集を要承認にする ask 規則案も作成（適用は監督） | 2026-12-13 | scripts/verify-allowlist.py, scripts/templates/run-agent-template.ps1, work/claude/t033-settings-proposed.json |
| 23 | 実装した | ID22と重複のため同じ対応（ハッシュ照合＋git diff確認→--update の手順） | 2026-12-13 | scripts/verify-allowlist.py, docs/office-workflow.md「許可リストの守り方」 |
| 24 | 実装した | ID20と重複のため同じ対応（--summary-from） | 2026-12-13 | scripts/append-ledger.py |
| 25 | 判断待ち | 商標・同名確認をするか・担当（外部検索が要る）はねきろむさん判断。比較表に「同名・商標: 未確認」欄を用意 | 2026-12-13 | docs/media-policy.md「判断待ち」, scripts/templates/comparison-table.md |
| 26 | 実装した | 台帳項目のキーは at/agent/content の3つ（コマンドが自動付与）、書き込みはスクリプトのみ、を手順書と指示テンプレートに明記 | 2026-12-13 | docs/office-workflow.md「台帳」, scripts/templates/instruction-template.md |
| 27 | 実装した | 命名・候補出し用の共通比較表テンプレートを作成（各AIが自分の行だけ追記） | 2026-12-13 | scripts/templates/comparison-table.md |
| 28 | 実装した | 公開前チェックと比較表に「森田さんの記事・サイト全体とのトーン確認」を追加。確認そのものは最終決定時に森田さん | 2026-12-13 | docs/media-policy.md「公開前チェック」, scripts/templates/comparison-table.md |
| 29 | 実装した | T022〜T029の決定事項・公開前チェック・配色・判断待ちを1枚に集約 | 2026-12-13 | docs/media-policy.md |
| 30 | 実装した | 公開前チェックを必須化（7項目）。機械チェック（APIキー・メール・ローカルパス・実名・PR表記漏れ・未確定表記・リダイレクトURL）スクリプトを作成（テスト追加、未確認） | 2026-12-13 | docs/media-policy.md, scripts/prepublish-scan.py, scripts/test_t033_tools.py |
| 31 | 判断待ち | 回収目標額・週の時間上限・PV/登録者数はねきろむさんに共有をお願いする | 2026-12-13 | docs/media-policy.md「判断待ち」 |
| 32 | 実装した | 台帳に usage（消費量）欄を追加（--field usage）。起動テンプレートが所要時間を自動記録。月1回監督が見直すルールを明記 | 2026-12-13 | scripts/append-ledger.py, scripts/templates/run-agent-template.ps1, instructions/fuwa.md |
| 33 | 実装した | 文字起こしが約1.2万字を超えるとジェーン依頼文を自動分割（part1..N＋目次）。返答を plan.json にまとめる merge コマンドを追加（上書きしない）。テスト追加（未確認） | 2026-12-13 | scripts/video_pipeline.py, scripts/test_video_pipeline.py |
| 34 | 実装した | plan.json の clips に crop_x（0.0左〜1.0右、既定0.5中央）を追加。依頼文テンプレートにも説明を追記。テスト追加（未確認） | 2026-12-13 | scripts/video_pipeline.py, scripts/templates/jane-video-request.md |
| 35 | 判断待ち | PNG化はスクリプト化（ID36）。ただし ps1 の入れ子実行は許可リストでも必ず止まるため、実行は監督側か対話起動で。公開ページ閲覧（Web閲覧）の許可は外部アクセスを広げるためねきろむさん判断 | 2026-12-13 | scripts/svg-to-png.ps1, docs/office-workflow.md「PowerShellの許可が効かない件」 |
| 36 | 実装した | 画像生成失敗時はSVGで描く→Edgeのヘッドレス機能でPNG化（失敗時ffmpeg、上書きしない）の手順とスクリプトを作成。動作は未確認 | 2026-12-13 | scripts/svg-to-png.ps1, docs/media-policy.md「記事画像の配色テンプレート」 |
| 37 | 判断待ち | 原因はID39と同じ。ffmpeg等のパス表記ゆれを足した設定案を作成。適用はクララから不可（settings.json編集は拒否）→監督・ねきろむさんが適用して確認 | 2026-12-13 | work/claude/t033-settings-proposed.json |
| 38 | 判断待ち | 原因: AIからのpip導入は拒否設定のため faster-whisper/Ollama が未導入のまま計測した（T021報告で「未完了」）。ねきろむさんが setup-free-tools.ps1 → bench-t021.ps1 を実行すれば再計測できる | 2026-12-13 | work/t021-claude.md, scripts/setup-free-tools.ps1, scripts/bench-t021.ps1 |
| 39 | 判断待ち | T033で実測: deny（拒否）は効くが、allowに書いた外部コマンド（python・ffmpeg・ollama・jq）はPowerShell/Bashとも一致せず停止。入れ子のpowershell -File は常に停止、配列・$()付きも停止。手順書に記録し、設定案（:*形式併記・パス表記ゆれ）を作成。適用と再確認は監督・ねきろむさん | 2026-12-13 | docs/office-workflow.md「PowerShellの許可が効かない件」, work/claude/t033-settings-proposed.json |
| 40 | 実装した | ID36と重複のため同じ対応（SVG→PNG手順とスクリプト） | 2026-12-13 | scripts/svg-to-png.ps1, docs/media-policy.md |
| 41 | 実装した | リダイレクトURL展開スクリプトを作成（Google・Bing・DuckDuckGo等は通信なしで展開、--follow時のみ転送先を確認）。テスト追加（未確認） | 2026-12-13 | scripts/expand-url.py, scripts/test_t033_tools.py |
| 42 | 判断待ち | 読者の意見の受付窓口（コメント欄・フォーム・X等）はねきろむさん判断 | 2026-12-13 | docs/media-policy.md「判断待ち」 |
| 43 | 判断待ち | 「ねきログ」の由来の書き方はねきろむさん判断 | 2026-12-13 | docs/media-policy.md「判断待ち」 |
| 44 | 判断待ち | 実名表記をハンドル名へ変えるかはねきろむさん判断。公開前スキャンの --name で実名の写り込みを検出できるようにした | 2026-12-13 | docs/media-policy.md「判断待ち」, scripts/prepublish-scan.py |
| 45 | 判断待ち | YouTube・XのURLと紹介文はねきろむさんに確定をお願いする | 2026-12-13 | docs/media-policy.md「判断待ち」 |
| 46 | 判断待ち | 共作記事の振り分け基準（仮基準: 大部分を書いた側／最後に書き直した側）はねきろむさん判断 | 2026-12-13 | docs/media-policy.md「判断待ち」 |
| 47 | 判断待ち | Webアクセス権限の付与は外部アクセスを広げる変更のため、ねきろむさんの判断。許可する場合は読み取り（閲覧）のみ・対象サイト限定を推奨 | 2026-12-13 | docs/media-policy.md, work/claude/t033-settings-proposed.json（未追加） |
| 48 | 実装した | T029の見出し画像の色・文字・サイズを配色テンプレートとして手順書化 | 2026-12-13 | docs/media-policy.md「記事画像の配色テンプレート」 |
| 49 | 実装した | 指示テンプレートの前提欄に「意見の独立性: 他部署の意見は読まない」を追加、手順書に明記 | 2026-12-13 | scripts/templates/instruction-template.md, docs/office-workflow.md「指示の出し方」 |
| 50 | 実装した | 指示に見出し構成と使う数値を入れる欄をテンプレートに追加、手順書に明記 | 2026-12-13 | scripts/templates/instruction-template.md, docs/office-workflow.md「指示の出し方」 |
| 51 | 実装した | 軽量調査は実例数（3〜4件）を最初に書く欄をテンプレートに追加、手順書に明記 | 2026-12-13 | scripts/templates/instruction-template.md, docs/office-workflow.md「指示の出し方」 |
| 52 | 判断待ち | テーマ選定基準（読者層・時間・安全性の優先順位）はねきろむさん判断 | 2026-12-13 | docs/media-policy.md「判断待ち」 |
| 53 | 実装した | 前提欄に「動作確認: 可/不可（不可なら未確認と明記）」を追加 | 2026-12-13 | docs/office-workflow.md「指示の前提欄」, scripts/templates/instruction-template.md |

## スマホ側（Museスペース）でしかできないこと（PC側では未実装）
- ID19: 指示カードの優先順位UI → 監督がカード先頭に「優先度」を書く運用、またはアプリ機能の確認
- ID9: アプリ内の前提欄UI → 監督が `scripts/templates/instruction-template.md` の【前提】欄を定型文として貼る

## 監督・ねきろむさんにお願いしたい操作（準備は済み）
- 設定の適用: `work/claude/t033-settings-proposed.json` を確認して `.claude/settings.json` へ（クララからは編集不可）→ 非対話で `python --version` 以外の python が通るか確認（ID11・37・39）
- 基準ハッシュの作成: 中身確認後に `python -I scripts\verify-allowlist.py --update`（ID22・23）
- テスト実行: `python -m pytest scripts`（今回追加・変更分は未実行）
- Webhook URL（ID8）、外付けHDD/GitHub・定期実行（ID10）、Whisper/Ollama導入と再計測（ID38）
