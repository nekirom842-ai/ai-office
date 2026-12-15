# T033 目安箱の無料項目を全て実装し対応記録を残す

## 結論
- 53件を全件仕分けた: **実装した29件／実装済みだった8件／判断待ち16件／有料見送り0件**
- 無料でできるものは全部実装（ルール化・指示書・スクリプト7本・テンプレート3本）。ID別一覧 → `work\t033-suggestions-result.md`
- **大事な発見（ID39）**: 非対話のクララは、許可リストに書いた python・ffmpeg・ps1 を**実際には実行できない**（拒否設定は効く）。設定案を作ったが、適用は監督・ねきろむさんの作業
- そのため、今回追加したテストは**未実行（未確認）**。監督側で `python -m pytest scripts` をお願いします

## やったこと（主なもの）
- 台帳コマンド: 報告書→300字要約→追記を1コマンド化（`--summary-from`）、消費量欄 `usage` を追加（ID13・20・24・32）
- 承認回避の対策: 許可リスト入りスクリプトの中身が変わったら起動しないチェック（`verify-allowlist.py`）。設定案でAIの編集を「要承認」に、AIの基準更新を禁止（ID22・23）
- 起動テンプレート: 改変チェック→認証チェック→実行→所要時間記録→完了通知（ID3・8・14・32）
- 動画: 長尺の依頼文を自動分割＋`merge`、縦型の切り出し位置 `crop_x`（ID33・34）
- 公開前: 機械チェック（APIキー・個人情報・ローカルパス・PR表記漏れ）と7項目チェック表（ID30）
- 調査: リダイレクトURLを一次情報URLへ展開（通信なしが基本）（ID12・41）
- 画像: SVG→PNG変換（Edge利用）と配色テンプレート（ID36・40・48）
- ルール: 前提欄の追加（動作確認・Web閲覧・独立性）、差し戻し手順、価格確認、認証情報の担当分け、全AIの台帳ルール、検証担当の指示書（ID7・9・15〜18・26・49〜51・53）
- メディア方針を1枚に集約（ID29）

## 判断・操作をお願いしたいこと
- ねきろむさんの判断: ID25・31・42〜47・52（名前の商標確認、回収目標、読者窓口、URL、表記、Web閲覧許可など）
- 本人の操作: Webhook URL（ID8）、外付けHDD/GitHub・定期実行（ID10）、Whisper導入と再計測（ID38）
- 監督の作業: 設定案の適用と確認（ID11・35・37・39）、基準ハッシュ作成 `python -I scripts\verify-allowlist.py --update`
- スマホ側（Museスペース）: 優先順位UI（ID19）、前提欄UI（ID9）はPC側では作れない。監督がカードに優先度・前提欄を定型文で書く運用で代替

## 動作確認
- 確認済み（このPCで実測）: 拒否設定は効く／許可した外部コマンドは止まる／`powershell -File` の入れ子は常に止まる／settings.json はAIから編集不可
- 未確認: 追加・変更した python（テスト含む）と ps1 すべて。ps1 は文字化け防止のためASCIIのみで記述

## 変更したファイル
- 変更: `scripts\append-ledger.py`, `scripts\test_append_ledger.py`, `scripts\video_pipeline.py`, `scripts\test_video_pipeline.py`, `scripts\templates\jane-video-request.md`, `docs\office-workflow.md`, `instructions\claude-code.md`, `instructions\gemini.md`, `instructions\chatgpt.md`, `instructions\fuwa.md`
- 新規: `scripts\verify-allowlist.py`, `scripts\expand-url.py`, `scripts\prepublish-scan.py`, `scripts\svg-to-png.ps1`, `scripts\test_t033_tools.py`, `scripts\templates\run-agent-template.ps1`, `scripts\templates\instruction-template.md`, `scripts\templates\comparison-table.md`, `instructions\reviewer.md`, `docs\media-policy.md`, `work\claude\t033-settings-proposed.json`, `work\t033-suggestions-result.md`, `work\t033-claude.md`
- 触っていない: `.claude\settings.json`（編集拒否）、T034の成果物

## 目安箱
- [指示の出し方] 非対話のクララにpython実行が要る業務を渡す前に、監督側で設定案を適用し `python -m pytest scripts` が通るか一度確認してほしい
- [効率化] 起動は `run-agent-template.ps1` に統一すると、認証・改変チェック・消費時間記録・通知が毎回自動で回る
