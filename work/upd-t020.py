import json, io
p = r'C:\Users\hazam\ai-workspace\tasks\tasks.json'
with io.open(p, encoding='utf-8-sig') as f:
    data = json.load(f)
for t in data['tasks']:
    if t.get('id') == 'T020':
        t['phase'] = 'done'
        t['status'] = 'done'
        t['progress'] = 100
        print('T020 updated, proposals=', len(t.get('proposals', [])))
with io.open(p, 'w', encoding='utf-8', newline='\n') as f:
    json.dump(data, f, ensure_ascii=False, indent=2)
    f.write('\n')
print('written')
