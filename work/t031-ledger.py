import json,io
p=r"C:\Users\hazam\ai-workspace\tasks\tasks.json"
d=json.load(io.open(p,encoding="utf-8"))
for t in d["tasks"]:
    if t.get("id")=="T031":
        t["status"]="done"; t["phase"]="done"; t["progress"]=100
        t.setdefault("reports",[]).append({"agent":"fuwa","summary":"11:58検収完了。ジェーン調査→クララ提案（避ける切り口7件、型6種、3案の出し方、12-15案A/B/C・推しA）、ふわ同意見。出典はドメインのみで個別記事未確認のため記事使用時は一次情報URLへ差し替え要。成果物 deliverables/T031/"})
json.dump(d,io.open(p,"w",encoding="utf-8"),ensure_ascii=False,indent=2)
print("ledger done")
