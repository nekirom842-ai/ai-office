import json, shutil, datetime
p=r"C:\Users\hazam\ai-workspace\tasks\tasks.json"
shutil.copy(p, p+".bak-20261213-1349")
d=json.load(open(p,encoding="utf-8-sig"))
tasks=d["tasks"] if isinstance(d,dict) and "tasks" in d else d
for t in tasks:
    if t.get("id")=="T035":
        t["status"]="done"; t["phase"]="done"; t["progress"]=100
        t.setdefault("reports",[]).append({"at":"2026-12-13 13:49","agent":"fuwa","content":"監督検収・WordPress実施完了。テーマCocoon Child 1.1.3。書き手タグ writer-nekilog/writer-ai 作成、既存17件タグ付け（AI3件・ねきろむ14件）、タブメニューT035タブ（ねきログ/AI/YouTube/X）をヘッダーに割当、追加CSS（Cocoon用バッジ補正含む）公開、お知らせをインデックスリストトップに掲載、改築記事は下書きID110（renovation-notice）保存・未公開。公開件数8件で不変、トップ・タグ一覧でタブ/バッジ/お知らせ表示確認。サイト紹介タブは記事公開時に追加。成果物 deliverables/T035/。目安箱2件は既存ID54・47と重複のため未投函。"})
        print("updated", t["status"])
json.dump(d, open(p,"w",encoding="utf-8"), ensure_ascii=False, indent=1)
print("json ok")
