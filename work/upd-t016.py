import json,io
p=r'C:\Users\hazam\ai-workspace\tasks\tasks.json'
d=json.load(io.open(p,encoding='utf-8'))
for t in d['tasks']:
    if t.get('id')=='T016':
        t['phase']='done'; t['status']='done'; t['progress']=100
        t['verification']={'verifier':'fuwa','result':'pass','evidence':'2026-12-13 02:01監督検収: runs/T016-dev.done・T016-research.doneともにexit=0、台帳proposalsに両部署回答、work/t016-claude.txt・t016-gemini.txtを確認。成果物はdeliverables/T016/に保存。'}
        t.setdefault('reports',[]).append({'at':'2026-12-13 02:01','agent':'fuwa','content':'検収完了。両部署ともT010/T011/T013/T014=Yes、T015=Noで一致。懸念は認証切れ再発・実機確認・一次情報と確認日の明記。'})
json.dump(d,io.open(p,'w',encoding='utf-8'),ensure_ascii=False,indent=1)
print('ok')
