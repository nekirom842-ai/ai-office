# T054 ねきロボ3D 造形細密化 v2（検証依頼）

作成：クララ／2026-12-15

## 結論
- 全身を作り直し、**2,086 → 27,582三角形**（PC向けの目安3万以内）。表情8種の切り替えは維持
- 本体は `work/t054-nekirrobo-3d/`（前の版と同じ場所に置いた。v1は残してある）

## 見てほしいところ
- 確認画像：`work/t054-nekirrobo-3d/renders/avatar_v2/`（全身・斜め・上半身・頭・手・靴・4面並び・表情一覧）
- 4面図（`work/BA89BC9C-...jpg`）と比べた比率：頭の大きさ、首の長さ、手の大きさ
- デザイン基準：ベージュのCRT、首の後ろケーブル無し、承認済みの顔、黒ジャージと白の2本線、機械の手、グレーのスニーカー
- 変更点の詳細：`work/t054-nekirrobo-3d/progress.md` の一番上

## 再実行
`tools\blender\blender.exe -b --factory-startup --python-exit-code 1 -P work\t054-nekirrobo-3d\build_avatar_v2.py`（約1分）
