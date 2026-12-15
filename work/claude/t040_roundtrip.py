import json, sys
raw = open(sys.argv[1], encoding="utf-8", newline="").read()
nl = "\r\n" if "\r\n" in raw else "\n"
data = json.loads(raw)
for ind in (1, 2):
    for asc in (False, True):
        t = json.dumps(data, ensure_ascii=asc, indent=ind).replace("\n", nl)
        print(ind, asc, t == raw, t + nl == raw)
