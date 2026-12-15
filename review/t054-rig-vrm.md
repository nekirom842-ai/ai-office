# T054 ねきロボ3D 骨入れ・VRM化・Quest軽量版（検証依頼）

作成：クララ／2026-12-15

## 結論
- 骨52本（指込み）＋ウェイトを入れ、PC版VRM（27,582三角形・2.4MB）とQuest版VRM（7,348三角形・1.0MB）を書き出した
- 表情8種を登録済み。glTF検証ツールでエラー0、three-vrmで読み込みと表情切り替えを確認
- 本体は `work/t054-nekirrobo-3d/rig/`、詳細は `work/t054-nekirrobo-3d/progress.md` の一番上

## 見てほしいところ
- 腕を下ろした姿勢：`work/t054-nekirrobo-3d/renders/rig/pc_rest_front.png`／`pc_rest_threequarter.png`／`pc_rest_3view.png`
- ポーズ：`pc_poses_grid.png`、手 `pc_hands_check.png`
- Quest版の見た目崩れ：`compare_pc_quest_front.png`／`compare_pc_quest_threequarter.png`
- デザイン基準（ベージュCRT・ケーブル無し・黒ジャージ白ライン・機械の手・グレースニーカー・承認済みの顔）が変わっていないこと
- 可能なら別のVRMアプリ（VRM 1.0対応のもの）での読み込み

## 再実行
- `tools\blender\blender.exe -b --factory-startup --python-exit-code 1 -P work\t054-nekirrobo-3d\build_rig.py`（約1分）
- 検証：`cd tools\vrm-check` → `node validate.js ..\..\work\t054-nekirrobo-3d\rig\nekirrobo_pc.vrm`
