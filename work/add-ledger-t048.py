import json, datetime, shutil
p = r'C:\Users\hazam\ai-workspace\tasks\tasks.json'
with open(p, encoding='utf-8') as f:
    data = json.load(f)
tasks = data if isinstance(data, list) else data.get('tasks', [])
if any(t.get('id') == 'T048' for t in tasks):
    print('already exists')
else:
    now = datetime.datetime.now().astimezone().isoformat(timespec='seconds')
    tasks.append({
        'id': 'T048',
        'title': 'T047モーション修正の指示方法・意見交換',
        'body': '社長依頼（2026-12-13 23:31）。T047の腕欠け・画面ズレについて原因分析と、クララ／ジェーン／チャップの意見交換。正しい指示の送り方テンプレート付き。修正実装はまだしない。',
        'targets': ['claude'],
        'owner': 'fuwa',
        'verifier': 'fuwa',
        'phase': 'working',
        'status': 'working',
        'priority': 'normal',
        'progress': 5,
        'genre': '開発・実装',
        'power': '標準',
        'startedAt': now,
        'proposals': [],
        'subtasks': [],
        'reports': [],
    })
    shutil.copyfile(p, p + '.bak')
    with open(p, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=1)
    print('added T048, total', len(tasks))
