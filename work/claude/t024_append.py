import json
p = 'C:/Users/hazam/ai-workspace/tasks/tasks.json'
with open(p, encoding='utf-8') as f:
    d = json.load(f)
tasks = d['tasks'] if isinstance(d, dict) else d
t = next(x for x in tasks if x.get('id') == 'T024')
if any(x.get('agent') == 'claude' for x in t['proposals']):
    raise SystemExit('already appended')
c = ("【上位案】①運用費削減（節約徹底・単純作業をローカルモデルへ、消費量計測はクララ実装可。確実性最高）"
     "②ねきログAI記事枠で実測技術記事＋PR表記付きアフィリ（Whisperベンチ等、初期0円、月0〜3千円推測）"
     "③AIオフィス運営記を記事/配信で連載し④運用テンプレ販売・⑤小ツールGitHub公開へ送客（各月0〜5千円推測）。"
     "収益数値は全て未検証、ジェーン裏取り要。詳細: work/t024-claude.md "
     "【目安箱】[要望]PV・登録者数・目標額を共有希望 [改善]業務ごとの消費量記録欄を台帳に追加したい "
     "[懸念]公開前の個人情報・秘密情報チェックを必須化")
print(len(c))
t['proposals'].append({"at": "2026-12-13 03:20", "agent": "claude", "content": c})
with open(p, 'w', encoding='utf-8') as f:
    json.dump(d, f, ensure_ascii=False, indent=2)
    f.write('\n')
print([x['agent'] for x in t['proposals']], t['phase'], t['status'])
