import json, datetime, shutil
p = r'C:\Users\hazam\ai-workspace\tasks\tasks.json'
with open(p, encoding='utf-8') as f:
    data = json.load(f)
tasks = data if isinstance(data, list) else data.get('tasks', [])
if any(t.get('id') == 'T043' for t in tasks):
    print('already exists')
else:
    now = datetime.datetime.now().astimezone().isoformat(timespec='seconds')
    tasks.append({
        'id': 'T043',
        'title': 'RemotionとPlaywrightの試用',
        'body': '社長承認済み（2026-12-13 20:15、提案どおり試して）。Playwright MCP（Microsoft公式）をクララに追加し、ねきログとダッシュボードの読み取り専用チェックで手順数・クレジット消費を測る。Remotion Skills（公式）を導入し、30秒縦型字幕付きサンプルをレンダリングして時間を実測する。本採用/見送りの推奨まで報告。公開・外部送信・購入・ログイン禁止。提案書: deliverables/remotion-playwright-proposal/proposal.md（ふわ作成）。',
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
    print('added T043, total', len(tasks))
