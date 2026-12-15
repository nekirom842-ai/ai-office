import json, sys
path, prop_path, at = sys.argv[1], sys.argv[2], sys.argv[3]
raw = open(path, encoding="utf-8", newline="").read()
data = json.loads(raw)
nl = "\r\n" if "\r\n" in raw else "\n"
def dump(d):
    s = json.dumps(d, ensure_ascii=False, indent=2)
    return s.replace("\n", nl) + (nl if raw.endswith(("\n",)) else "")
if dump(data) != raw:
    sys.exit("round-trip mismatch; aborting to avoid reformatting")
content = open(prop_path, encoding="utf-8").read().strip()
t = next(t for t in data["tasks"] if t["id"] == "T010")
if any(p.get("agent") == "claude" for p in t["proposals"]):
    sys.exit("claude proposal already present")
t["proposals"].append({"at": at, "agent": "claude", "content": content})
open(path, "w", encoding="utf-8", newline="").write(dump(data))
print("ok", len(t["proposals"]))
