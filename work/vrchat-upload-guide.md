# ねきロボ VRChatアップロード手順書

作成：2026-12-15（ふわ）
対象ファイル：T062成果物
- PC版：`nekirrobo_pc.fbx`（27,582三角形）
- Quest版：`nekirrobo_quest.fbx`（7,326三角形・マテリアル1つ、Good以上の見込み）
- VRM版（`nekirrobo_pc.vrm` / `nekirrobo_quest.vrm`、作者名「ねきろむ」）はVRChatには直接上げられません。VRChatはUnity＋SDK経由でFBXを使います。VRMは他のアプリ用です。

## 先に確認すること（ここで詰まる人が多い）

1. **VRChatアカウントのランク**：アップロードにはトラストランク「New User」以上が必要です。Visitorのままだと公開ボタンが押せません。SteamやMetaのアカウントで遊んでいる場合は、先にVRChat.comアカウントと連携してください。
2. **作業するPC**：Unityが動くWindows PCが必要です。AIオフィスの予備PC（GPUなし）でも作業自体は可能ですが、Unityの動作は重くなります。メインPCの方が無難です。
3. **公開範囲**：最初はPrivate推奨。Publicにすると他の人がアバターをコピーできます。

## 手順

### 1. Creator CompanionとUnityを入れる
- VRChat公式の「Creator Companion（VCC）」をインストール
- VCCの案内に従ってUnity Hubと、VRChat対応版Unity（2022.3.22f1系。VCCが自動で選びます）を入れる
- Unity Hubが新しいバージョンを勧めてきても、VCCが入れた版を使ってください。版が違うとSDKが動きません

### 2. アバタープロジェクトを作る
- VCCで「Create New Project」→「Avatars」を選択
- プロジェクト名は分かりやすく（例：nekirrobo）
- 「VRChat SDK - Avatars」が入っていることを確認して、Unityで開く

### 3. FBXを取り込む
- まずPC版から。`nekirrobo_pc.fbx` をUnityのAssetsフォルダにドラッグ
- FBXを選択し、Inspectorの「Rig」タブで Animation Type を **Humanoid** にして Apply
- 「Configure」で骨の対応が緑になっているか確認（骨52本入りです）
- FBXをHierarchyにドラッグしてシーンに置く。足が地面（Y=0）、正面を向いているか確認

### 4. アバター設定（VRC Avatar Descriptor）
- アバターのルートオブジェクトを選択し、「VRC Avatar Descriptor」コンポーネントを追加
- **View Position**（視点）を画面の中央あたり、目の高さに置く。ねきロボはCRT画面が顔なので、画面の少し手前が自然です
- Lip Sync（口パク）は、画面表示のキャラクターなので **Default** か無効でOK。表情8種はブレンドシェイプとして入っているので、後からハンドサイン等に割り当てられます（最初のアップロードでは未割り当てでも問題ありません）

### 5. テストしてから公開
- メニュー「VRChat SDK → Show Control Panel」でVRChatアカウントにログイン
- 「Builder」タブでエラー・警告とパフォーマンス評価を確認
- まず **Build & Test** で自分のVRChat内に仮表示して、見た目・視点・腕の動きを確認
- 問題なければ **Build & Publish for Windows**。名前（例：ねきロボ）、公開範囲Private、サムネイルを設定して公開

### 6. Quest版も同じアバターに上げる
- Unityのビルド対象を Android に切り替える（Android Build Supportモジュールが必要。Unity Hubから追加）
- Quest版FBX（`nekirrobo_quest.fbx`）で同じ設定を行い、**同じアバター**として Build & Publish する
- これでQuest単体でもねきロボが見えるようになります。評価がGood以上になっているか、Builderタブの表示で最終確認してください

## つまずいたら

- SDKパネルが空白・エラー → UnityとSDKの版ズレが定番。VCCでSDKを更新して開き直す
- 公開ボタンが押せない → ランクがVisitorの可能性。VRChat内で少し遊んでNew Userに上げる
- 表情が全部同時に出る／出ない → ブレンドシェイプの初期値確認。ここはクララに直させられます
- Quest版の表情がにじむ → 画像を倍サイズにすれば直ります（Good範囲内、数分の作業）

## ふわに任せられること
- FBXの修正（表情・骨・見た目）
- サムネイル画像の作成
- アップロード後のブログ・X告知文の下書き（公開は承認後）

## 森田さんにしかできないこと
- VRChatアカウントへのログイン（パスワード入力）
- Unityのインストールと最終の公開ボタン
