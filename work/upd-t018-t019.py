import json, pathlib
p=pathlib.Path(r"C:\Users\hazam\ai-workspace\tasks\tasks.json")
data=json.loads(p.read_text(encoding="utf-8"))
for t in data["tasks"]:
    if t["id"]=="T018":
        t["phase"]="done"; t["status"]="done"; t["progress"]=100
    if t["id"]=="T019":
        t["phase"]="verification"; t["status"]="needs_check"; t["progress"]=70
data["updated"]="2026-12-13 02:19"
tmp=p.with_suffix(".json.tmp")
tmp.write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding="utf-8")
tmp.replace(p)
print("ok")
