# T026 調査メモ：余りPCをAIオフィスにした話（一次情報まとめ）

- **調査担当**: 調査部ジェーン（Gemini系 / Antigravity）
- **確認日**: 2026-12-13
- **対象タスク**: T026「ブログ下書き：余りPCをAIオフィスにした話（実測つき）」（ねきログ向け）
- **方針**: 一次情報ページの直接URLのみ記載（検索リダイレクトURL不使用）。確認できない事実は記載しない。過去記事T015（2026年のAIの進化・各社フロンティアモデル解説）とは内容を重複させない。

---

## 1. Claude Code（Anthropic公式）

- **事実**: Anthropic公式の「エージェンティック・コーディング（agentic coding）ツール」であり、ターミナル（CLI）、IDE拡張（VS Code / JetBrains）、デスクトップアプリ、Web/ブラウザ、CI/CDなどから利用できる。コードベース全体を読み取り、複数ファイルの編集、ターミナルコマンド実行、テスト実行まで自律的に進められ、`CLAUDE.md`・スキル・サブエージェント・MCP連携にも対応する。
- **一次情報URL**:
  - https://code.claude.com/docs/en/overview
  - https://claude.com/product/claude-code
- **確認日**: 2026-12-13

---

## 2. Google Antigravity / Gemini系・Nano Banana系画像生成（Google公式）

- **事実（Google Antigravity）**: Google公式の「agent-first（エージェント主導）」開発プラットフォームおよびスタンドアロン・デスクトップアプリ（Geminiと協調最適化）。複数の自律型バックグラウンドエージェントの並列実行、サブエージェントのワークフロー統括、定期実行のスケジュール、コード差分のレビューなどを行う開発拠点（mission control）として位置づけられている。
- **事実（Nano Banana系画像生成）**: Google DeepMind / Geminiを基盤とする公式の画像生成・編集モデル群（Nano Banana 3など）。Google AI StudioやGoogle Cloudを通じて提供され、ネイティブのアルファ透過、マルチターンの一貫性維持、マスク編集、オブジェクト分割、高解像度出力などに対応する。
- **一次情報URL**:
  - https://antigravity.google/product/
  - https://codelabs.developers.google.com/getting-started-google-antigravity
  - https://blog.google/innovation-and-ai/models-and-research/gemini-models/nano-banana-3/
  - https://cloud.google.com/blog/products/ai-machine-learning/announcing-nano-banana-3
- **確認日**: 2026-12-13

---

## 3. FFmpeg（公式）と Intel Quick Sync Video（Intel公式）

- **事実（FFmpeg）**: 動画・音声のデコード、エンコード、トランスコード、多重化（mux/demux）、ストリーミング、フィルタリング、再生を扱うクロスプラットフォームのマルチメディアフレームワーク。開発者向けライブラリ群（`libavcodec`, `libavformat` 等）と、エンドユーザー向けCLIツール（`ffmpeg`, `ffplay`, `ffprobe`）で構成される。
- **事実（Intel Quick Sync Video）**: インテル製プロセッサー内蔵グラフィックスに搭載された、動画のデコードおよびエンコード専用のハードウェア処理機能。CPUコアのみで処理する場合と比べて高速かつ省電力で動画変換を行え、高負荷なメディア処理を専用エンジンにオフロードしてシステム全体の応答性を保つ（FFmpegからもハードウェアアクセラレーションとして利用可能）。
- **一次情報URL**:
  - https://www.ffmpeg.org/about.html
  - https://www.intel.co.jp/content/www/jp/ja/support/articles/000091307/graphics/intel-iris-plus-graphics.html
  - https://www.intel.com/content/dam/www/public/us/en/documents/white-papers/cloud-computing-quicksync-video-ffmpeg-white-paper.pdf
- **確認日**: 2026-12-13

---

## 4. その他・記事裏付け用一次情報（Intel Core i7-6700 仕様）

- **事実**: 「余りPC」に搭載されている Intel Core i7-6700（第6世代 Intel Core / Skylake）は、内蔵グラフィックス「Intel HD Graphics 530」および「Intel Quick Sync Video」を公式仕様として搭載している（外部GPUが未認識でも、CPU内蔵側のハードウェア支援機能が仕様上存在する裏付けとなる）。
- **一次情報URL**:
  - https://www.intel.com/content/www/us/en/products/sku/88196/intel-core-i76700-processor-8m-cache-up-to-4-00-ghz/specifications.html
- **確認日**: 2026-12-13

---

## アイキャッチ画像について

- **画像生成不可（理由）**: Nano Banana系画像生成サブエージェント（`image-generator` / `generate_image` ツール）を起動して `work/t026-eyecatch.png`（1280×720目安）の生成を試みたが、バックエンド側で `HTTP 500: Internal error encountered` が発生し、3回試行後も生成に失敗したため。代替画像の用意は開発部クララ側へ引き継ぐ。
