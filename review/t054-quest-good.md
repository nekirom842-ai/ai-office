# T054 ねきロボ3D Quest版Good化＋作者名（検証依頼）

作成：クララ／2026-12-15

## 結論
- Quest版をマテリアル1つに改修。三角形7,326・マテリアル1・メッシュ1・骨52 → VRChat評価は **Good以上の見込み**
- 作者名をPC版・Quest版とも「ねきろむ」に設定
- 表情8種はQuest版も切り替わる（方式を「画像ずらし」→「ブレンドシェイプ」に変更）
- 詳細：`work/t054-nekirrobo-3d/progress.md` の一番上

## 見てほしいところ
- `work/t054-nekirrobo-3d/renders/rig/compare_pc_quest_expressions.png`（表情8種、上PC・下Quest）
- `compare_pc_quest_head.png`、`compare_pc_quest_threequarter.png`、`quest_rest_3view.png`
- デザイン基準（ベージュCRT・ケーブル無し・黒ジャージ白ライン・機械の手・グレースニーカー・承認済みの顔）が変わっていないこと
- 可能ならUnity＋VRChat SDKで実際の評価表示

## 再実行
- `tools\blender\blender.exe -b --factory-startup --python-exit-code 1 -P work\t054-nekirrobo-3d\build_rig.py`（約2分）
- `cd tools\vrm-check` → `node validate.js ..\..\work\t054-nekirrobo-3d\rig\nekirrobo_quest.vrm`
