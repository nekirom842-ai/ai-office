import json
p = 'tasks/tasks.json'
raw = open(p, encoding='utf-8').read()
d = json.loads(raw)
tasks = d['tasks'] if isinstance(d, dict) else d
t = [x for x in tasks if x.get('id') == 'T022'][0]
c = ("候補: ①Night Shift(推し/AIは夜勤チーム) ②Backroom(裏方) ③Second Draft(もう一つの稿) "
     "④Byte Desk(データの編集机) ⑤Echo(森田さんへの返事)。確定は森田さん。詳細: work/t022-claude.md "
     "目安箱:【効率化】各AIの候補を1つの比較表に追記する方式に【懸念】商標・同名重複の外部チェックは未実施、要否の指示を")
print(len(c), 'existing proposals:', len(t['proposals']))
t['proposals'].append({"at": "2026-12-13 03:20", "agent": "claude", "content": c})
s = json.dumps(d, ensure_ascii=False, indent=2)
if raw.endswith('\n'):
    s += '\n'
open(p, 'w', encoding='utf-8', newline='').write(s)
