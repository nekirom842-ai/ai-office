動画受け取りフォルダ（T025）

ここに森田さん自身のYouTube動画ファイル（YouTube Studio からダウンロードしたもの等）を置いてください。
対応拡張子: .mp4 .mov .mkv .webm .m4v .avi
置いたあと、作業フォルダで次を実行すると文字起こしとジェーン依頼文の作成が始まります:
  python -I scripts\video_pipeline.py scan
結果は work\video\<動画名>\ に出ます。手順の詳細は work\t025-claude.md。
元動画はこのフォルダに残り、変更・削除・上書きはされません。
