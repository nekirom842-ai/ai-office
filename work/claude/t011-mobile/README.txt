T011 スマホ用指示アプリ（スペース版）への反映用断片
==============================================
作成: 開発部（Claude Code） 2026-12-12
本体（対象PC側）: dashboard/index.html に同じコードを組み込み済み（<style id="t011-office-anim-css"> と <script id="t011-office-anim-js">）。

■ ファイル
- office-anim.css   … 状態連動アニメのCSS（dashboard/index.html の CSS ブロックと同一）
- office-anim.js    … OfficeAnim（SVGキャラ生成・状態判定・差分更新・一時停止）（同 JS ブロックと同一）
- office-anim-demo.html … 5状態の見た目確認用デモ（本番データ不使用。ブラウザでファイルを直接開けば動く）

■ スペース版アプリへの組み込み手順（監督向け）
1. office-anim.css の中身を既存 <style> の末尾に貼る（CSS変数 --accent --ok --warn --muted --line を使用。無ければ dashboard の :root を参照）。
2. office-anim.js の中身を、各AI状態を描いている既存 <script> より前に貼る。
3. 各AI状態カードを innerHTML で毎回作っている箇所を次の1行に置き換える:
     OfficeAnim.render(状態カードの親要素, {agents: 各AIの配列, tasks: 業務配列});
   agents の各要素は {id, name, department, status, message, role, status_code?} を想定。
   id が fuwa/claude/gemini/local/morita 以外でも department（監督室/開発部/調査部/GPUラボ/社長室）でキャラが決まる。
   親要素には .dept 以外の子要素を置かないこと（差分更新で順番を管理するため）。
4. 状態カードを含むページ（またはタブ）の要素に id="page-office" を付け、表示中は class "on" を付ける。
   タブ切替時に OfficeAnim.syncPause() を呼ぶ。タブが無い1画面構成なら id="page-office" class="on" を付けた要素で包むだけでよい
   （画面が裏に回った時の停止は visibilitychange で自動）。
5. カード内で使うクラス: .dept .name .who .bubble .desk .badge（既存スタイルをそのまま使う）。
   クレジット表示・指示フォーム・業務一覧には触れない。

■ 状態判定（status_code があれば優先）
  作業中/監督中/調査中/実装中/対応中 → working（作業中）
  完了 → done（完了） ※状態が変わった瞬間だけ両手上げ＋✓が1回
  要確認/確認待ち/承認待ち/エラー/失敗 → attention（要確認：？点滅＋黄色枠）
  停止/復旧待ち/休止/オフライン/「-」/空 → stopped（停止中：消灯グレー）
  それ以外 → idle（待機中：呼吸＋まばたきのみ）
  ※バッジには status の文字をそのまま表示（「-」や空の時だけ状態名）。

■ 注意
- 外部ライブラリ・画像・GIF・動画なし。ロゴは公式画像を使わず SVG 図形での近似。
- 再生成: dashboard/index.html を直したら work/claude/t011_build_snippet.py で再抽出可能
  （本セッションでは Python 実行の許可が無く、このフォルダの3ファイルは手作業で同期した。未実行）。
