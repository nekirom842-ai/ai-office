import json, pathlib, datetime
p = pathlib.Path(r"C:\Users\hazam\ai-workspace\tasks\tasks.json")
d = json.loads(p.read_text(encoding="utf-8-sig"))
ts = d if isinstance(d, list) else d.get("tasks", [])
for t in ts:
    if t.get("id") == "T029":
        t["phase"] = "done"; t["status"] = "done"; t["progress"] = 100
        t.setdefault("reports", []).append({"at": "2026-12-13 11:14", "agent": "fuwa", "text": "11:05クララ提出（exit=0）・監督検収完了。カジュアルなまとめ記事風に書き直し、話題ごと見出し＋画像7点（SVG1280x720、監督がPNG化し日本語表示確認）。人物表記はねきろむ、AI名＋サービス名明記。WordPress下書きpost 86を新本文・画像7点・アイキャッチで更新し下書き保存（公開なし）: https://nekilog.hiho.jp/wp-admin/post.php?post=86&action=edit 。成果物は deliverables/T029/ に保存。目安箱は画像配色テンプレート化を投函（SVG→PNG手順は既存目安箱と重複のため省略）。"})
        print("updated", t["id"])
p.write_text(json.dumps(d, ensure_ascii=False, indent=2), encoding="utf-8")
json.loads(p.read_text(encoding="utf-8"))
print("json ok")
