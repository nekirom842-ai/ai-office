import json, io
p=r'C:\Users\hazam\ai-workspace\tasks\tasks.json'
d=json.load(io.open(p,encoding='utf-8'))
for t in d['tasks']:
    if t['id']=='T023':
        t['phase']='done'; t['status']='done'; t['progress']=100
    if t['id']=='T024':
        if not any(x.get('agent')=='fuwa' for x in t.get('proposals',[])):
            t.setdefault('proposals',[]).append({'at':'2026-12-13 03:12','agent':'fuwa','content':'【ふわ意見】両部署とも「ねきログAI記事枠の実測記事＋AIオフィス運営記を入口に、テンプレ/小ツール販売とYouTube送客へつなぐ」線で一致。最初の一手は運用費削減の計測（クララ案1）と実測記事1本（Whisperベンチ）で、収益見込みは初期ほぼ0・中期月数千円が現実的。ジェーンのYPP基準倍増（2027/2/1）は一次確認が取れるまで前提にしない。実行は森田さん承認後、PR表記と公開前チェック必須。詳細: work/t024-claude.md, work/t024-gemini.md'})
        t['phase']='done'; t['status']='done'; t['progress']=100
d['updated']='2026-12-13 03:12'
io.open(p,'w',encoding='utf-8').write(json.dumps(d,ensure_ascii=False,indent=1))
print('ok')
