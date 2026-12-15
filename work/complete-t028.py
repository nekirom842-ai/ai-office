import json, pathlib
p = pathlib.Path(r"C:\Users\hazam\ai-workspace\tasks\tasks.json")
d = json.loads(p.read_text(encoding="utf-8-sig"))
ts = d if isinstance(d, list) else d.get("tasks", [])
for t in ts:
    if t.get("id") == "T028":
        t["phase"] = "done"; t["status"] = "done"; t["progress"] = 100
        print("updated", t["id"], t["phase"], t["status"])
p.write_text(json.dumps(d, ensure_ascii=False, indent=2), encoding="utf-8")
# validate
json.loads(p.read_text(encoding="utf-8"))
print("json ok")
