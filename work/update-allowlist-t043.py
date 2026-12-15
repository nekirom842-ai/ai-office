import json, shutil
p = r'C:\Users\hazam\ai-workspace\.claude\settings.json'
with open(p, encoding='utf-8') as f:
    s = json.load(f)
allow = s['permissions']['allow']
add = [
    'PowerShell(claude mcp list)',
    'PowerShell(claude mcp add playwright npx @playwright/mcp@latest)',
    'PowerShell(npx -y skills add remotion-dev/skills*)',
    'PowerShell(npx create-video@latest *)',
    'PowerShell(npx remotion render *)',
    'Bash(claude mcp list)',
    'Bash(claude mcp add playwright npx @playwright/mcp@latest)',
    'Bash(npx -y skills add remotion-dev/skills*)',
    'Bash(npx create-video@latest *)',
    'Bash(npx remotion render *)',
    'mcp__playwright__*',
]
new = [a for a in add if a not in allow]
if new:
    shutil.copyfile(p, p + '.bak-20261213-t043')
    allow.extend(new)
    with open(p, 'w', encoding='utf-8') as f:
        json.dump(s, f, ensure_ascii=False, indent=2)
    print('added', len(new))
else:
    print('nothing to add')
