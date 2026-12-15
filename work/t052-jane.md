# T052 今年のAIの進化の振り返りと活用され方（調査報告）

**結論：2026年のAIは「チャットで質問に答える道具」から「自律して作業を完結させるエージェント（作業代行AI）」へ大きく進化しました。**
主要3社（Anthropic・Google・OpenAI）が推論力と作業代行機能を大幅に引き上げた一方、仕事や制作の現場では「使う人・使わない人」と「人間による最終チェックの重要性」の差がはっきり出ています。（確認日：2026-12-14）

---

## 1. 主要モデルの進化（2026年の大きな変化）

2026年は各社とも年後半にかけて世代交代が急速に進み、「考える力（推論）」と「作業をやり切る力」を重視したモデル構成へ変わりました。

- **Claude（Anthropic）**：上半期の4.6/4.8世代から夏以降に **Claude 5 / 5.5世代**（Opus 5.5・Sonnet 5.5・Haiku 5.5）へ移行し、さらに上位の **Fable / Mythos 5.2**（2026年11月）も登場。全モデルで100万トークン（一度に読み込める膨大な文章量）に対応し、Opus 5.5は前世代比でコストを約40%削減。
  - 出典：[Anthropic Models](https://www.anthropic.com/news/models) / [Claude Opus 5.5](https://www.anthropic.com/claude-opus-5-5) / [Claude Sonnet 5.5](https://www.anthropic.com/claude-sonnet-5-5) / [Claude Haiku 5.5](https://www.anthropic.com/claude/haiku)
- **Gemini（Google）**：2025年11月のGemini 3に続き、2026年10月〜12月に **Gemini 4世代**へ移行。「Pro / Flash」から元素名（**Argon / Carbon / Hydrogen / Neon**）へ名称変更し、高速実行（Hydrogen）から深い推論・長時間の自律作業（Carbon）まで用途別に分化。12月には70言語以上対応のリアルタイム音声翻訳 **Gemini 4 Live** も発表。
  - 出典：[Gemini 3](https://blog.google/products-and-platforms/products/gemini/gemini-3/) / [Gemini 4 Argon](https://blog.google/intl/ja-jp/company-news/technology/gemini4argon/) / [Gemini 4 Hydrogen](https://blog.google/innovation-and-ai/models-and-research/gemini-models/introducing-gemini-4-hydrogen/) / [Gemini 4 Neon](https://blog.google/innovation-and-ai/models-and-research/gemini-models/introducing-gemini-4-neon/)
- **ChatGPT / GPT系（OpenAI）**：2026年前半に **GPT-5.3〜5.6** を連続投入したのち、後半に **GPT-6世代**へ移行。11月には専門業務・高推論向けの **GPT-6.2 Astra** と日常実務向けの **GPT-6.2 Sol** を発表し、12月には音声・動画理解を強化した **GPT-6.3 Astra** を公開。
  - 出典：[GPT-5.5](https://openai.com/index/introducing-gpt-5-5/) / [GPT-5.6](https://openai.com/ja-JP/index/gpt-5-6/) / [OpenAI Releases](https://openai.com/ja-JP/research/index/release/) / [GPT-6.2 Astra & Sol](https://learn.chatgpt.com/docs/whats-new/gpt-62-astra-sol)

---

## 2. エージェント化の流れ（コーディング／作業エージェント）

「コードを1行提案する」段階を終え、ターミナル（文字コマンド画面）や専用アプリ上で、複数ファイルの編集・テスト・実行まで自動で回す仕組みが主流になりました。

- **Claude Code（Anthropic）**：端末・IDE（開発ソフト）・デスクトップアプリ・スマホ遠隔操作まで連携。作業中の画面比較（`/diff`）やセッション再開（`/resume`）、安全な隔離環境（サンドボックス）での自動実行を強化。
  - 出典：[Claude Code](https://claude.com/product/claude-code)
- **Codex（OpenAI）**：CLI（コマンド操作版）に加えて専用デスクトップアプリをmacOS・Windows・Linuxへ展開。複数の作業エージェントを裏で同時並行させ、引き継ぎ書（`AGENTS.md`）や権限制御で長期タスクを管理。
  - 出典：[Codex App](https://openai.com/index/introducing-the-codex-app/) / [Codex CLI](https://developers.openai.com/codex/cli)
- **Antigravity（Google）**：2026年6月に従来のGemini CLIから **Antigravity CLI（`agy`）**・**Antigravity 2.0** へ移行。裏で複数エージェントを並行実行でき、VS Code・JetBrains・Eclipse等に対応。同じ基盤上でGeminiだけでなくClaudeモデルも選べるマルチモデル構成を採用。
  - 出典：[Antigravity CLI移行](https://developers.googleblog.com/an-important-update-transitioning-gemini-cli-to-antigravity-cli/) / [Eclipse対応](https://developers.googleblog.com/bringing-google-antigravity-to-your-eclipse-ide/)

---

## 3. 画像・動画生成の進化（Nano Banana、Veo等）

「一発で綺麗な絵や動画が出る」だけでなく、**狙った部分だけを直す精密編集**や**縦型ショート・音声同時生成**など実用性が大きく向上しました。

- **Nano Banana 3（Google・画像）**：Gemini 3世代の技術をもとに、会話しながらの連続編集・背景透過（切り抜き）・レイヤー分けなど、制作現場でそのまま使える精密な編集に対応。透かし技術（SynthID / C2PA）も標準搭載。
  - 出典：[Nano Banana 3](https://blog.google/innovation-and-ai/models-and-research/gemini-models/nano-banana-3/)
- **Veo 3.1（Google・動画）**：最大4K解像度や縦型動画（9:16、ショート動画向け）に標準対応し、セリフや効果音などの音声も同時生成。開始・終了フレームの指定や複数枚の参照画像による一貫性維持も可能に。
  - 出典：[Veo Docs](https://aistudio.google.com/docs/veo)
- **Images 2.6 & Sora終了（OpenAI）**：画像生成 **Images 2.6** は前世代比50%高速化し、速度重視のFlareと高精細のSunburstの2系統＋ループGIF生成に対応。一方、動画生成 **Sora** は単体アプリ・Web版が2026年4月26日、APIが9月24日に提供終了。
  - 出典：[Images 2.6](https://openai.com/index/introducing-images-2-6/) / [Sora終了案内](https://help.openai.com/en/articles/20001152-what-to-know-about-the-sora-discontinuation)

---

## 4. 活用され方（個人開発・ブログ・動画・仕事の実態）

2026年の各種調査では、制作・開発分野でAIが「当たり前のインフラ」になった一方、一般の仕事全体では導入の深さに差があります。

- **仕事全体（OECD 2026調査）**：先進国の成人の60〜75%が生成AIに触れている一方、毎日仕事で使う人は約6%、主要業務に組み込んでいる人は約20%にとどまり「広く普及したがまだ浅い」状態。日本の業種別・年代別の詳細数値は今回確認できず **不明**。
  - 出典：[OECD 2026](https://www.oecd.org/en/publications/ai-adoption-is-widespread-but-still-shallow_ab2795bf-en.html)
- **個人開発・エンジニア（Stack Overflow / JetBrains 2026調査）**：
  - Stack Overflow調査では開発者の **65.9%** がAIコーディングツールを利用（利用者の77%が毎日使用、73%が生産性向上を実感）。フリーランス・個人開発者の割合が前回比で2倍以上に急増し、「1人で複数のAIエージェントを束ねて開発する」働き方が拡大。ただし無条件に信用せず「検証できる範囲で信頼する」が48%。
  - JetBrains調査ではプロ開発者の **90%** が週1回以上、**68%** が毎日コーディングエージェントを利用。
  - 出典：[Stack Overflow 2026](https://stackoverflow.co/company/press/archive/stack-overflow-annual-developer-survey-ai-trust-conditional/) / [JetBrains 2026](https://blog.jetbrains.com/research/2026/08/ai-coding-agent-adoption-2026/)
- **ブログ・記事運営（Ahrefs調査）**：マーケターの **93%** がコンテンツ作成にAIを活用。一方で「AIの出力を無確認で信頼できる」と答えた人はわずか **2.7%** にとどまり、約89%が人間による事実確認と編集を重視。また検索結果のAI要約表示により、従来型の検索流入（クリック率）が低下し、AIに引用される工夫が新たな課題に。
  - 出典：[Ahrefs](https://ahrefs.com/blog/marketers-ai-content-creation/)
- **動画編集・クリエイター（Adobe / Wyzowl調査）**：Adobe 2026調査ではクリエイターの **75%** が制作にAIを日常利用し、**87%** が事業・視聴者拡大に役立ったと回答。同時に **85%** が「最終的な方向性やセンスは人間が決めるべき」と回答。Wyzowl調査でも動画マーケターの **63%** がAIで動画制作・編集を実施。
  - 出典：[Adobe 2026](https://news.adobe.com/news/2026/06/creators-toolkit-report-2026) / [Wyzowl](https://wyzowl.com/video-marketing-statistics/)

---

## 5. 価格・プランの変化

2026年は従来の「月額20ドル前後」一本足から、**数ドルの入門プラン**と**月額100〜200ドル以上のヘビーユーザー／エージェント向け上位プラン**へ上下に大きく広がりました。

- **ChatGPT（OpenAI）**：
  - 個人向け：Free（$0）／ **Go（$8/月）**／ Plus（$20/月）／ **Pro（$100 / $200 / $500の複数段階）** へ細分化。日本円の公式税込価格は未確認のため **不明**。
  - 法人向け：BusinessはStandard席が$25/月・人（年払$20）、Premium席が$125/月・人（年払$100）。APIは100万トークンあたりGPT-6.2 Solが入力$2.00・出力$10.00、GPT-6 Astra系が入力$10.00・出力$50.00など。
  - 出典：[OpenAI Business Pricing](https://openai.com/business/pricing/) / [OpenAI API Pricing](https://developers.openai.com/api/docs/pricing)
- **Claude（Anthropic）**：
  - 個人向け：Free（$0）／ Pro（$20/月、年払月$17）／ **Max（$100/月、Proの5倍枠＋月$100分APIクレジット）**／ **Ultra（$200/月、Proの週間10倍枠＋月$200分APIクレジット）**。
  - 法人・API：TeamはStandard席$25/月・人前後（年払$20）など。APIは従量課金制（Haiku/Sonnet/Opusの最新5.5系の正確な単価表は今回未取得のため **不明**）。
  - 出典：[Claude Pricing](https://claude.com/pricing) / [Claude API Pricing](https://platform.claude.com/docs/en/about-claude/pricing)
- **Google AI（Google One）**：
  - 個人向け：Free（$0・15GB）／ **Plus（$4.99/月・400GB）**／ **Pro（$19.99/月・5TB）**／ **Ultra 5x（$99.99/月・20TB）**／ **Ultra 20x（$199.99/月・30TB〜）**。AntigravityやYouTube Premium等の特典が段階別に付属。日本円価格やGemini 4 APIの詳細単価は今回未確認のため **不明**。
  - 出典：[Google AI Subscriptions](https://blog.google/products-and-platforms/products/google-one/google-ai-subscriptions/)

---

## 目安箱（調査部より提案：2件）

1. **記事の構成提案（「作る・調べる・直す」の3役割で語ると分かりやすい）**
   ブログ記事にする際は、単なるモデル名鑑ではなく「①エージェントが手を動かす ②動画・画像も部品単位で直せる ③ただし最後に確認するのは人間（Ahrefs調査の2.7%問題）」という流れにすると、読者が自分ごととして読みやすくなります。
2. **Sora終了とNano Banana 3／Veo 3.1の対比をフックに**
   2026年の動画・画像分野はOpenAIのSora提供終了とGoogleのVeo 3.1・Nano Banana 3の躍進という明暗が分かれた年です。この変化を1つの見出しにすると、外側の最新トレンド感が強く出せます。
