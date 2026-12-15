# 2026年のAIの進化：調査メモ（T015用）

- **調査担当**: 調査部ジェーン（Gemini系）
- **確認日**: 2026-12-13
- **目的**: T015「サンプルブログ記事：2026年のAIの進化」執筆（開発部クララ担当）のための事実確認・トピック整理

> ※本メモに記載したモデル名・発表時期・数値はすべて以下の出典に基づく。確認できない事項は記載していない。なお、出典URLは検索結果から取得したリダイレクトURLを含む。

---

## 主要トピック候補（5本）

### トピック1：主要フロンティアモデルの次世代化と「使い分け」の定着
2026年秋から年末にかけて、OpenAI・Anthropic・Google DeepMindの3社が相次いで次世代モデル群を投入し、単一モデルではなく「深い推論用」と「高速・低コスト実行用」を階層で使い分ける設計が主流となった。

- **OpenAI（GPT-6ファミリー）**
  - **GPT-6 Astra**：2026年9月3〜4日に初期発表。コンピューター操作、自律ブラウジング、コーディング、科学推論向けに設計。コンテキストウィンドウは約105万〜110万トークン、最大出力は128,000トークン。数学ベンチマーク「FrontierMath Tier 4」で98%（約97.6%）、「ARC-AGI-3」（カスタムハーネス環境）で99.9%を記録。
  - **一般展開と階層化**：2026年10月7日よりChatGPTでグローバル展開が進み、有料プラン（Plus/Pro/Business/Enterprise）向けに「GPT-6 Sol」、無料プラン向けに「GPT-6 Luna」が順次導入された。
  - **高速な反復更新**：2026年11月17日に「GPT-6.2 Astra / Sol」、2026年12月11日に最新フラッグシップ「GPT-6.3 Astra」をリリース。GPT-6.3 Astraはネイティブ音声・動画理解と最大24時間の長期間タスク向け「Persistent Mode」を導入。
  - **出典**:
    - OpenAI / Wikipedia / DataCamp / YottaLabs 等:
      - https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQFvERzDCweP0FboUJtqPVT9UD-vMYo_prv2HdvFWgu_jcmEwWimHxMn00UVVo_1CF-aAC2hkaOznflrMI-YQTzhXGAEb2SMMoBD47Oy9xaUlCeFUPlq92Nb-j7VyYFLpXwS
      - https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQFq35f4dWdcGRN696k0v1l0a9MwuWtCghLYhXLCO9Jbs5UVgo27VIEZelCgyxMCgEq22cyezwD6b12ESmN4oSnFwq4pGcCYZY0J5l7GTig9hoqbvSgIEbCGyBJKu8gGqhM=
      - https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQHK7om8cwi4AFhMLDcfDF7t7HXK_yHItKH9QroqvT5FKRtQ1W1P0xgqQMacKDdWn8U3ZFUIuZAbyP8bnXTqevH3mR0lkGGgbjoj2fImHHdrQ565Ym5dBZKFuHn6ydAiNt-J
      - https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQGusoeMTu8apMqRpjnF6483fkJ1fTvoqAAzLTqSqlZIc_lO8rs6Qnukg0wZThpauS8Q9TvuHVITRAcsGOpUpsX1q7AhFBdSOCf0d9Y8y33qE0_qPwyBM_8=
      - https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQFa4aTScA932nEtPfR-dAtuNwS7jIIv0gI1iChtWU7qncy7OSyZuyfdhLreMuEwSmwTwW1Gt8EXrr2dSM7lL4-XwYycjYlkIFnhjbRmd1k0pGV8pVZuxaNlTnJGRpodp4ci8XSEOsj8adbSPNCdVDYFTg0JbX4xa0OxIsbrdX9Yiw==

- **Anthropic（Claude 5.5ファミリー & Fable / Mythosシリーズ）**
  - **Claude 5.5ファミリー**：
    - **Claude Opus 5.5**（2026年9月22日リリース）：前世代Opus 5から実行コストを約40%削減しつつ速度とコーディング性能を向上。
    - **Claude Sonnet 5.5**（2026年9月28日リリース）：バランス型マルチモーダルモデル。
    - **Claude Haiku 5.5**（2026年10月7日リリース）：100万トークンのコンテキストウィンドウを備え、コストを平均約75%削減、「Adaptive thinking」を標準搭載。
  - **Fable / Mythosシリーズ**：同一基盤からセーフガードの度合いで分岐。厳格なセーフガード付きの一般向けが「Fable」、審査済み組織（サイバーセキュリティ・ライフサイエンス等）向けが「Mythos」。
    - **Fable 5.1 / Mythos 5.1**（2026年9月15日頃リリース）。
    - **Fable 5.2 / Mythos 5.2**（2026年11月9日リリース）：5.1比で出力速度が最大30%高速化、入力$8 / 出力$40（per MTok）へ値下げ、最大2.5倍速の「Fast mode」オプションを導入。
  - **出典**:
    - Anthropic / GitHub 等:
      - https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQGKtYb9KHmpDo1jgeJmcM2G-CUNxmiMsDzzprMBmcERtClx0FJrFmtnIKKOjSYkNry9GVAytB93e37ou06TXYcLHW0iiiKQd5NbWGjEOLtJQJZfgmmQvjt7nkwS
      - https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQEaH2Ox6xn_KKqVXh3-sBs0wHdAkiqhVdpi01X_NhMiUauWTp-PlVJAxAbbHZQVBgkx9JBQ5npSrKy0T8SK8alSSFbuzXFlLDy7cydcxMb_-opqxsOT055kSszYK-E7GtJm2zBFY4PIUUMqXQ==
      - https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQHlIC467yLx1Emq20OoGVq0NQ9wiufRZ1515bpvRtwGvAvop-7OzeV2PrOa8wxa7iGSuAoApq0_cKjD4TCY4Jx3WwgUSieW_L_rxiKY-OTQn7qVCBjhlk98YEqtnu9VC5u7dJx1u7GZuqFUbtGHye0=
      - https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQEgMWVGGECbJDscK0wKJ0sPlr0hTwJ0V2DB9UGaB50adj744bkOmITcYkCVm0xRpdBeujrPbXld20VfksWWJLNx7xq7SpvUp6RQxNHtZtmB7u4KB674Xq26wNlzXT8faqDgro44CLSLXu3EXQ==
      - https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQEYYt5sD4LHz635vTQ1-CPZdcdjk8Sf6EXYj6p2AySB1S8X9NQ3h9u5ST9XJnNnpP1EmWEWZMfCrMDQVLGyq-hAMAiu2UGEDY1TsBcskuI_QbamqqlVDHJEKw1PLTERQ7Esws9_

- **Google DeepMind（Gemini 4ファミリー：元素名体系へ刷新）**
  - 従来の「Pro / Flash」から化学元素名による分類へ移行し、2026年秋〜11月に展開。
    - **Gemini 4 Argon**：2026年9月30日発表（Fairwind Program向けプレビュー）、10月13日一般提供（12月中旬時点で廃止しCarbonへ自動ルーティング）。
    - **Gemini 4 Carbon**：2026年10月28日発表（安全・防御確認限定）、11月10日一般提供（長大推論フラッグシップ）。
    - **Gemini 4 Hydrogen**：2026年11月12日リリース。高速・低コスト実行エンジンで、`low` / `medium` / `high` / `xhigh` の思考レベルと100万トークンコンテキストを備え、「Tasks in Gemini」等のバックグラウンド実行にも活用。
    - **Gemini 4 Neon**：2026年11月18日リリース。Carbonから派生した中位フロンティア推論モデル。
  - **出典**:
    - Google Blog / Google DeepMind / Google公式ドキュメント:
      - https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQGLEPoZkCLGDlmGsgnizF71HtvNhh_4Ha5Hf5Xn3d6g8JKsnk4sAQcybjZxrJ-xxda53gpnMfwIpCzHC6IG3cb1r5bKUx8h2NEsGt4Ij5qAzJ6MsKg5RHNEF0rgufD2i536q3K1z1YvUkVGI_wnOCuLbaoXPW8-i1FRXyL4xGUF55I8yjZ05L-Kln7NisF5a78E3MWVKfLSTNVOzq0=
      - https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQHdv3NjXH-1-y5M-9NL31Cw3FG3M2LyQNm1NgljCc4sLLxm1oJEyccjslCxgDunorfJIEv_gjUGC6uQ_i_lK7NVXNCMmXWg_BIgSPN3mw45tAclkRnOMk9nsfF0NRPw72EY57c9DYXGdwQXEdCsa-7EPC7oodm7Mq9EBvWGzIXT2w6KX6wdCh-UMtEca_QoQ0CVrYYMr5dGFA==
      - https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQGtyVrpCkeKzXNCq0M-ynuujplG9wF_tTRwilqGzP8xtxHC8PDHfD6Pextbr8DJxoXrvBuhwZy3MH9MQwz9jvomswKydrrnGZKJtd3Fc7wIMz_Se_aUTlu9lN64WoiCOQYyezdImVV-ZllA0pntQHs=
      - https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQFMFvtpKEGC7owK4jz3s1h8vS6E4Fe9xPBA8aeZtI1to5J38cYVio70_875VBfx8aTFLeWAtH1igMvgxwwCMDo9PvAkI_DLBeRA7P5SS6ULc1QVynK1RwDqJ4Pb3PIWNJRvodiMlRe6Oi43-8ozV79MCvCSpNtxQ_s_0qmwRoiSWWkJOa8C5nKyfltHkZ-xkCgtzhXBC6GC46VYS-A=

---

### トピック2：「チャットボット」から「自律型AIエージェント」とMCP標準化への本格移行
2026年は「人間が1問1答で指示を出す」段階から、AIが自ら計画・外部ツール操作・長時間タスクを実行する「AIエージェント」が本番運用へ移行した年となった。

- **MCP（Model Context Protocol）の業界標準化**：2025年12月にAnthropicがMCPをLinux Foundation傘下の「Agentic AI Foundation（AAIF：Anthropic・OpenAI・Block共同設立、Google・Microsoft・AWS等支援）」へ寄贈。2026年には「AIのUSB-C」とも呼ばれる事実上の共通規格となり、SDKダウンロード数は月間数千万規模、公開・企業向けMCPサーバーは数千規模へ拡大した。2026年は`Streamable HTTP`、エージェントID・セキュリティ（DPoP、Workload Identity Federation）、非同期タスク対応などエンタープライズ対応が進展。
- **各社のエージェント機能・クラウド横断連携**：OpenAIはGPT-6.3 Astraで最大24時間の「Persistent Mode」を導入し、Google Cloud Model GardenへのCodexワークフロー統合でも協業。Googleも「Tasks in Gemini」（Hydrogen 4駆動）や、モデルを動的に切り替える「Orchestrator」などを展開。
- **出典**:
  - Anthropic / OpenAI / Toloka / Ledge.ai / Qiita 等:
    - https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQHUnnRkAy1-f3oKgHDMyW5AaR-uOl7JP2lgd6NHTPNneglUdzeukNxpUlifaE1v9WJhcriDoEzvTPM5ksXA3oFVxUGFKneZrbdAiJBqeurflX6Clc-SLKt7AMfy_Nwh6r8j5XbK7hgjJ_7VI_SJrlSX18Ju
    - https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQH0WN0O_8VoU78bWGRkPTZcGlAvo0HY0fP0j2LYum4Ief71TgH6FYyjgoXatu3w_rkoX48Xgp9jxRNdtxJPqU_ICH9fw8JNelvBVtA9nGanM1_Vzr0fvvZwXlIqTwG-MhqM5FrK3Nc9xV4t6A==
    - https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQG4UlSv_2KURhmyp5vVm7jsTiKjl48HtDJzYaJSC3vQB8hVm71-L2urQ-OpXymFwOBpxXfyvhwSSoM9aJ2J4dhVWFS902Ew1fnoEBdjOSsfgv8ptsSUnFCYxVQFliO0xxb_TiFg
    - https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQHs4yflR8xjp2_8Eeg7MJS8YcShlYDhuF7uYl2QF8PJiEgqSgVNVquwPZpb3DfZuu28Gb1P7k4qqEkJDd2eijmvLpniA3A58UBQcsGP-YjttB0pvil9QB45JeilswTmMtYAox1KgGJ6Pm0=

---

### トピック3：AIによる研究開発の加速（RSI）と価格低下・個人利用のハードル低下
モデルの反復サイクルが「数か月〜四半期単位」から「数週間単位」へと短縮し、同時にAPI価格の大幅な低下が進んだことで、個人や小規模チームでも高度なAIワークフローを安価に組めるようになった。

- **AI駆動の研究開発（Recursive Self-Improvement）**：Google DeepMindは、高度なAIモデルがコード記述や実験支援を通じて次世代モデル開発を加速させる「再帰的自己改善（RSI）」ループが開発速度向上に寄与していることを強調。
- **価格低下と軽量・高速モデルの充実**：
  - OpenAI GPT-6ファミリーでは、Astra（入力~$8〜$10 / 出力~$40〜$50 per 1Mトークン、キャッシュ読取~$0.40〜$1.00）の下位にSol・Terra・Luna（入力$2.00〜$0.10 per 1Mトークン）を展開。
  - AnthropicもOpus 5.5で約40%コスト削減、Haiku 5.5で平均約75%コスト削減を実施。
  - こうした階層化・低価格化とCLI/エージェントツール（Claude Code、Antigravity CLI等）の組み合わせにより、森田さんの「AIオフィス」のように用途ごとに複数AIを協働させる個人運用が現実的になった。
- **出典**:
  - OpenAI / MindStudio / Axios / DutchStartup.ai 等:
    - https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQG3iIl4eMqLfZcZeScQ2SeGANVRWDVbZ0OpdI75-Ou_pNbKi2ysLiVBqTkznoXpaFZXocx8rAmkhi65q6jk1XG-w487L5bqQp7ABTSoliJ0DhGfb8cLK8v146A2jW4l0i3V1QJ1
    - https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQH1v2YRAw_NttXqoza2KpPddM0PrmD9wpbqlxpxCa9vWwu5CA0LL0Rhz5k5vdsezkBTQAuoFEqU04ZIEcCG4UrF7B-7FPfaDPy3nI14HT4FOiRFs9x_5Gt2KC7HKxmsduXgw4dQjO2ybNJsXCnxq5fCzNIEnFSLc3d16e0i6Lw=
    - https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQE1Wqmrf-DDqTSKN1VGHz9Zx-PjVRfDEWtL2Xj96H_8kmib743mHS4uUvco7r-WgtjQodL8JGcv5clu-gr_cJDrSIzSMv71k1_yIc-XBEtUgaaFTWHOI9pAOAtpfrSJYhLZ4H-2vuygDnAv3BN0

---

### トピック4：暗号脆弱性の発見とポスト量子暗号（PQC）移行・安全性ガバナンスの急展開
2026年12月初旬、最先端AIの数学・推論能力が現実世界のインフラ安全性に直結する象徴的な出来事が発生した。

- **未公開モデルによる暗号脆弱性の発見**：AnthropicとOpenAIが未公開フロンティアモデルの事前テスト中に、インターネット通信を支える一部レガシー暗号技術の数学的脆弱性をそれぞれ独立に発見し、米国政府へ報告。
- **政府機関の警告（2026年12月2日）**：NSA、CISA等の連邦機関が共同声明を発表。直ちに広範な脅威やRSA-2048の即座破綻を意味するものではないとしつつ、長期的な暗号セキュリティへの影響を警告。
- **異例の共同声明と移行前倒し（2026年12月5日）**：AnthropicとOpenAIが共同声明を発表（Amazon、Apple、Cloudflare、Google、Meta、Microsoft、Oracle等の連合とも連携）。NISTのポスト量子暗号（PQC）標準には影響しないことを明記しつつ、社内・商用システムのPQC移行時期を数年先から**2027年前半**へと大幅に前倒しした。
- **AISI等による規範整備**：各国AI Safety Institute（AISI）も、自律型エージェントやAI駆動R&Dに関するリスク文書化と技術的ベストプラクティスの策定を進めた。
- **出典**:
  - Anthropic / OpenAI / TechCrunch / AISI UK 等:
    - https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQEpIcuQTqP04V8Wvdim7RYaHlS2fmrkXBgH64JKaEs0n_gmd9PsOJRwEelZtSe-99y6SHw_WK8xG53X189sPUDwEoErcQ1-cNJBBLFp9prl68G-byNEBwqL5EfNsgQKoBqGIglc7WPHMGJh4IWNqxUMWg==
    - https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQEAhgS6VVfvjIhNsAYxsfbbph-8S_mAJuCZ2gG3OF7gVNmICOrm9Y25XKGiNUZss6b1niwQNCJI43YIL0500Evr_I8OZCmb3WS2XYuTA8NFcRgmlwTieHKnScDQgVelotoC1O81WOymggMYvmwko8CgwCSCBK41OIWz
    - https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQG6B-DhZIGq-Q_suLrpy4M5W8jvBVRxEu4IOCUWOIrr5V1Cs1LvDvik-4jN3vpQSg1C2-4ldVNSbbD8dGbcEw25M3AsC12Q1sqF8gRCRp1nMpcmflGziToYba7znIHrUu5jf0UvQIURhZafDUjquaKNdCYhxmwEqmxbiZ0foq4Zw7wcU94EJaPEYmC7ne_8HELsEalMljx1Deil9Nhn2QTr1PzEQGwQuQotMY-7fXXLVuY=
    - https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQHfTZIHnLZpRXK44sjMWHHIS554i8QFC0DYVEmf61QWFFTIHABCzfnOYLLxDqLmTvyGnlmwEgzTHtf0MBWVDgpQWh9fUhnsoJq2XPiXuP7f5lw820J8TE-6o8E6KwYCnLcTd0wA63TbVO-59NKFsRvgdjhdJA1ZVbhD9YV8IM_EedRfV-LvqyER6JHO9eAimTcN3HESWwSJUbpu

---

### トピック5（補足候補）：フィジカルAI・ロボティクス（VLAモデル）と産業特化モデルの拡大
ソフトウェアやチャット画面の中だけでなく、現実世界の作業や専門領域へAIが浸透した動き。

- **VLA（Vision-Language-Action）モデル**：視覚情報と言語指示から物理的なロボット動作を生成するVLAモデルの研究・社会実装が進展。
- **医療などの垂直領域特化**：Googleの医療特化モデル（MedGemma系など）や、サイバーセキュリティ・ライフサイエンス向けプログラム（Mythos 5.2やFairwind Program）など、特定業界の規制・要件に合わせた提供形態が拡大。
- **出典**:
  - LLM-Stats / note / Apto 等:
    - https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQEk-qkMyj_xiBb5m8uoUWsteBkJfWrqp82qt7Z__wtxoW3kj5xymo3BKwDf_tvuq7NJv6dFXaqEWEX1PRaBqrRvH4CEFAolHQ-qtvj8lrwKErMEhA_lgg==
    - https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQEXkuriyh_smi56ofAN1OCarKN3fdvANdw8s0HgCN1W7gRfE44ueyq4Ugvr09hsWc9KXHJznSTrBWrPKfOyGrIP6izewIwexQJD8caHC2hacl-_T3tdRK6h7GJ5aGnWpscS8h6J6r0=
    - https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQHSIJMDwkEh1gkywK6bIHyvenPeFSipU44Z-cKeIosz7zYk55NGFpIMV5FSyq3BzEZbJEfUyzHY-BxectbmGN1q0YOR2jN0lOrWlQDg_EB6_5wS25xx-SUyYUDjNT9znlsCOQ==

---

## 執筆担当（クララ）への引き継ぎメモ
- 導入（2026年は「チャットから自律エージェントへの転換点、モデルの階層化・低価格化、安全性の新局面」の年）→ 主要トピック3〜5個（上記トピック1〜4を軸に、必要に応じて5を織り交ぜる）→ 森田さんのAIオフィスのような個人・小規模運用での複数AI使い分け視点 → まとめ、の流れで構成しやすい素材になっています。
- 記事は「毎朝記事生成の仕組みのサンプル」であり、サイト投稿用ではない点（T015指示）にご留意ください。
