import json, datetime, shutil
p = r'C:\Users\hazam\ai-workspace\tasks\tasks.json'
with open(p, encoding='utf-8') as f:
    data = json.load(f)
tasks = data if isinstance(data, list) else data.get('tasks', [])
if any(t.get('id') == 'T045' for t in tasks):
    print('already exists')
else:
    now = datetime.datetime.now().astimezone().isoformat(timespec='seconds')
    tasks.append({
        'id': 'T045',
        'title': 'ねきロボ パーツ分解モーション試用',
        'body': '社長承認済み（2026-12-13 22:44）。正面リファレンスをパーツ分解し、待機モーション（呼吸・首かしげ・画面ノイズ切替）のHTMLループを作る。正典: 黒画面・黄色い細線の顔・黒ジャージ。公開・外部送信・購入禁止。提案書: deliverables/nekirrobo-motion-proposal/proposal.md',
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
    print('added T045, total', len(tasks))
