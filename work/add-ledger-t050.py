import json, datetime, shutil
p = r'C:\Users\hazam\ai-workspace\tasks\tasks.json'
with open(p, encoding='utf-8') as f:
    data = json.load(f)
tasks = data if isinstance(data, list) else data.get('tasks', [])
if any(t.get('id') == 'T050' for t in tasks):
    print('already exists')
else:
    now = datetime.datetime.now().astimezone().isoformat(timespec='seconds')
    tasks.append({
        'id': 'T050',
        'title': 'ねきロボ モーション動画化（画像間補完）',
        'body': '社長依頼（2026-12-13 23:56）。顔の表情が変わる問題を直し、ポーズ画像間を補完してMP4動画にする。表情は全編固定、起動表示はGAMING MOOD。公開・外部送信・購入禁止。',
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
    print('added T050, total', len(tasks))
