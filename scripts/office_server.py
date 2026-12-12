#!/usr/bin/env python3
"""AIオフィス指示アプリ用ローカルサーバー（標準ライブラリのみ）。

使い方: python office_server.py [port]
画面: http://localhost:8765/dashboard/
API:
  GET  /api/state
  POST /api/instructions                 {title, body, priority, targets[]}
  POST /api/tasks/<id>/proposal          {agent, content}
  POST /api/tasks/<id>/assign            {owner, verifier, subtasks[]}
  POST /api/tasks/<id>/report            {agent, progress, content}
  POST /api/tasks/<id>/verification      {agent, result(pass|fail), evidence}
  POST /api/agents/<id>/heartbeat        {status, message}
注意: ローカル/Tailscale内での利用を想定。インターネットに直接公開しないこと。
"""
import json
import re
import sys
import threading
from datetime import datetime
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TASKS = ROOT / "tasks" / "tasks.json"
LOCK = threading.Lock()


def now():
    return datetime.now().strftime("%Y-%m-%d %H:%M")


def load():
    return json.loads(TASKS.read_text(encoding="utf-8"))


def save(data):
    data["updated"] = datetime.now().strftime("%Y-%m-%d")
    tmp = TASKS.with_suffix(".tmp")
    tmp.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    tmp.replace(TASKS)


def log(text):
    p = ROOT / "logs" / (datetime.now().strftime("%Y-%m-%d") + ".md")
    p.parent.mkdir(exist_ok=True)
    if not p.exists():
        p.write_text(f"# {p.stem} 共有ログ\n\n", encoding="utf-8")
    with p.open("a", encoding="utf-8") as f:
        f.write(f"- {now()[11:]} {text}\n")


def find_task(data, tid):
    for t in data["tasks"]:
        if t["id"] == tid:
            return t
    return None


class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *a, **kw):
        super().__init__(*a, directory=str(ROOT), **kw)

    def log_message(self, *a):
        pass

    def send_json(self, obj, code=200):
        body = json.dumps(obj, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path == "/api/state":
            with LOCK:
                self.send_json(load())
            return
        if self.path == "/":
            self.path = "/dashboard/"
        super().do_GET()

    def do_POST(self):
        try:
            length = int(self.headers.get("Content-Length", 0))
            payload = json.loads(self.rfile.read(length) or b"{}")
        except Exception:
            self.send_json({"error": "invalid json"}, 400)
            return
        with LOCK:
            data = load()
            path = self.path

            if path == "/api/instructions":
                title = str(payload.get("title", "")).strip()
                if not title:
                    self.send_json({"error": "title required"}, 400)
                    return
                nums = [int(t["id"][1:]) for t in data["tasks"] if re.fullmatch(r"T\d+", t["id"])]
                tid = f"T{max(nums, default=0) + 1:03d}"
                task = {
                    "id": tid,
                    "title": title,
                    "body": str(payload.get("body", "")),
                    "targets": payload.get("targets", []),
                    "owner": "fuwa",
                    "verifier": "",
                    "phase": "proposal",
                    "priority": payload.get("priority", "medium"),
                    "progress": 0,
                    "proposals": [],
                    "subtasks": [],
                    "reports": [{"at": now(), "agent": "morita", "content": "指示を受け付けました"}],
                    "verification": {"verifier": "", "result": "pending", "evidence": ""},
                    "notes": "",
                    "created": now(),
                }
                data["tasks"].append(task)
                save(data)
                log(f"森田さん：新規指示 {tid}「{title}」→ 各AIへ提案依頼")
                self.send_json({"ok": True, "task": task}, 201)
                return

            m = re.fullmatch(r"/api/tasks/(T\d+)/(proposal|assign|report|verification)", path)
            if m:
                task = find_task(data, m.group(1))
                if not task:
                    self.send_json({"error": "task not found"}, 404)
                    return
                action = m.group(2)
                if action == "proposal":
                    task.setdefault("proposals", []).append(
                        {"at": now(), "agent": payload.get("agent", ""), "content": payload.get("content", "")}
                    )
                    task["phase"] = "proposal"
                    log(f"{payload.get('agent','')}：{task['id']} に提案を提出")
                elif action == "assign":
                    task["owner"] = payload.get("owner", task["owner"])
                    task["verifier"] = payload.get("verifier", "")
                    task["subtasks"] = payload.get("subtasks", [])
                    task["verification"] = {"verifier": task["verifier"], "result": "pending", "evidence": ""}
                    task["phase"] = "assigned"
                    log(f"監督：{task['id']} の分担を決定（担当 {task['owner']} / 検証 {task['verifier']}）")
                elif action == "report":
                    task.setdefault("reports", []).append(
                        {"at": now(), "agent": payload.get("agent", ""), "content": payload.get("content", "")}
                    )
                    if payload.get("progress") is not None:
                        task["progress"] = max(0, min(100, int(payload["progress"])))
                    task["phase"] = "verification" if task["progress"] >= 100 else "in_progress"
                    log(f"{payload.get('agent','')}：{task['id']} 進捗 {task['progress']}% {payload.get('content','')}")
                elif action == "verification":
                    result = payload.get("result", "pending")
                    task["verification"] = {
                        "verifier": payload.get("agent", ""),
                        "result": result,
                        "evidence": payload.get("evidence", ""),
                    }
                    task["phase"] = "done" if result == "pass" else "in_progress"
                    if result == "pass":
                        task["progress"] = 100
                    log(f"{payload.get('agent','')}：{task['id']} 検証 {result} {payload.get('evidence','')}")
                save(data)
                self.send_json({"ok": True, "task": task})
                return

            m = re.fullmatch(r"/api/agents/([\w-]+)/heartbeat", path)
            if m:
                for a in data["agents"]:
                    if a["id"] == m.group(1):
                        if payload.get("status"):
                            a["status"] = payload["status"]
                        if payload.get("message"):
                            a["message"] = payload["message"]
                        a["last_seen"] = now()
                        save(data)
                        self.send_json({"ok": True, "agent": a})
                        return
                self.send_json({"error": "agent not found"}, 404)
                return

            self.send_json({"error": "not found"}, 404)


if __name__ == "__main__":
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8765
    print(f"AIオフィス: http://localhost:{port}/dashboard/")
    ThreadingHTTPServer(("127.0.0.1", port), Handler).serve_forever()
