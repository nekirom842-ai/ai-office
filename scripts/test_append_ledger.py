"""append-ledger.py のテスト（標準ライブラリのみ）。

実行: python scripts\\test_append_ledger.py
本物の tasks\\tasks.json には触れず、一時フォルダの複製に対して行う。
"""
import importlib.util
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
SPEC = importlib.util.spec_from_file_location("append_ledger", os.path.join(HERE, "append-ledger.py"))
al = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(al)


def sample_ledger(newline="\n"):
    data = {
        "agents": [{"id": "claude", "name": "Claude Code"}],
        "tasks": [
            {"id": "T001", "title": "既存業務", "phase": "blocked",
             "proposals": [{"at": "2026-12-12 18:04", "agent": "claude", "content": "既存の提案（日本語）"}],
             "reports": []},
            {"id": "T019", "title": "目安箱", "phase": "intake", "proposals": [], "reports": []},
        ],
    }
    text = json.dumps(data, ensure_ascii=False, indent=2)
    return (text + "\n").replace("\n", newline)


class AppendLedgerTest(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.mkdtemp()
        self.ledger = os.path.join(self.dir, "tasks.json")
        with open(self.ledger, "w", encoding="utf-8", newline="") as f:
            f.write(sample_ledger())

    def tearDown(self):
        shutil.rmtree(self.dir, ignore_errors=True)

    def read(self):
        with open(self.ledger, "r", encoding="utf-8", newline="") as f:
            return f.read()

    def test_append_keeps_everything_else(self):
        before = json.loads(self.read())
        n = al.append_entry(self.ledger, "T019", "claude", "テスト本文（日本語）", at="2026-12-13 02:30")
        self.assertEqual(n, 1)
        after = json.loads(self.read())
        expected = json.loads(json.dumps(before))
        expected["tasks"][1]["proposals"].append(
            {"at": "2026-12-13 02:30", "agent": "claude", "content": "テスト本文（日本語）"})
        self.assertEqual(after, expected)
        self.assertTrue(os.path.exists(self.ledger + ".bak"))
        self.assertFalse(os.path.exists(self.ledger + ".lock"))

    def test_crlf_is_preserved(self):
        with open(self.ledger, "w", encoding="utf-8", newline="") as f:
            f.write(sample_ledger("\r\n"))
        al.append_entry(self.ledger, "T019", "claude", "CRLF確認", at="2026-12-13 02:31")
        self.assertIn("\r\n", self.read())
        self.assertNotRegex(self.read(), r"[^\r]\n")

    def test_unknown_task_does_not_write(self):
        before = self.read()
        with self.assertRaises(al.LedgerError):
            al.append_entry(self.ledger, "T999", "claude", "x")
        self.assertEqual(self.read(), before)

    def test_round_trip_mismatch_aborts(self):
        odd = sample_ledger().replace('"id": "T001"', '"id":"T001"')  # 整形が崩れた台帳
        with open(self.ledger, "w", encoding="utf-8", newline="") as f:
            f.write(odd)
        with self.assertRaises(al.LedgerError):
            al.append_entry(self.ledger, "T019", "claude", "x")
        self.assertEqual(self.read(), odd)

    def test_usage_field_created_once(self):  # T033 ID32
        al.append_entry(self.ledger, "T019", "claude", "時間40分", at="2026-12-13 10:00", field="usage")
        al.append_entry(self.ledger, "T019", "claude", "時間5分", at="2026-12-13 11:00", field="usage")
        task = json.loads(self.read())["tasks"][1]
        self.assertEqual([u["content"] for u in task["usage"]], ["時間40分", "時間5分"])
        self.assertEqual(json.loads(self.read())["tasks"][0].get("usage"), None)

    def test_summary_from_markdown(self):  # T033 ID13/20/24
        md = ("# T099 テスト\n\n## 結論\n- **全部できた**\n- 残りは1件\n\n## 詳細\n" + "長文" * 500 +
              "\n\n## 目安箱\n- [効率化] 前提欄を毎回付けてほしい\n")
        s = al.summarize_markdown(md, "work/t099-claude.md")
        self.assertTrue(s.startswith("全部できた / 残りは1件 詳細: work\\t099-claude.md"))
        self.assertIn("目安箱: [効率化] 前提欄", s)
        self.assertLessEqual(len(s), 300)
        long_md = "# T099\n\n" + "あ" * 1000 + "\n"
        s = al.summarize_markdown(long_md, "work/x.md")
        self.assertLessEqual(len(s), 300)
        self.assertTrue(s.endswith("詳細: work\\x.md"))
        path = os.path.join(self.dir, "r.md")
        with open(path, "w", encoding="utf-8") as f:
            f.write(md)
        self.assertEqual(al.main(["--task", "T019", "--agent", "claude", "--summary-from", path,
                                  "--ledger", self.ledger, "--at", "2026-12-13 12:00"]), 0)
        self.assertIn("全部できた", json.loads(self.read())["tasks"][1]["proposals"][-1]["content"])

    def test_dry_run_does_not_write(self):
        before = self.read()
        al.append_entry(self.ledger, "T019", "claude", "x", dry_run=True)
        self.assertEqual(self.read(), before)
        self.assertFalse(os.path.exists(self.ledger + ".bak"))

    def test_stale_lock_is_removed(self):
        lock = self.ledger + ".lock"
        with open(lock, "w") as f:
            f.write("999 old")
        old = time.time() - al.STALE_AFTER - 10
        os.utime(lock, (old, old))
        al.append_entry(self.ledger, "T019", "claude", "stale後の追記", at="2026-12-13 02:32")
        self.assertIn("stale後の追記", self.read())

    def test_fresh_lock_times_out_without_writing(self):
        lock = self.ledger + ".lock"
        with open(lock, "w") as f:
            f.write("999 fresh")
        before = self.read()
        with self.assertRaises(al.LedgerError):
            al.append_entry(self.ledger, "T019", "claude", "x", lock_timeout=0.3)
        self.assertEqual(self.read(), before)
        os.remove(lock)

    def test_concurrent_cli_writers_lose_nothing(self):
        """8つの別プロセスが同時に追記しても、全件残り、JSONが壊れないこと。"""
        script = os.path.join(HERE, "append-ledger.py")
        n = 8
        procs = []
        for i in range(n):
            procs.append(subprocess.Popen(
                [sys.executable, script, "--task", "T019", "--agent", "agent%d" % i,
                 "--content", "並行書き込み %d" % i, "--at", "2026-12-13 03:%02d" % i,
                 "--ledger", self.ledger],
                stdout=subprocess.PIPE, stderr=subprocess.PIPE))
        results = [p.communicate(timeout=120) for p in procs]
        codes = [p.returncode for p in procs]
        self.assertEqual(codes, [0] * n, msg=[r[1].decode("utf-8", "replace") for r in results])
        data = json.loads(self.read())  # 壊れていないこと
        t019 = next(t for t in data["tasks"] if t["id"] == "T019")
        contents = sorted(p["content"] for p in t019["proposals"])
        self.assertEqual(contents, sorted("並行書き込み %d" % i for i in range(n)))
        t001 = next(t for t in data["tasks"] if t["id"] == "T001")
        self.assertEqual(len(t001["proposals"]), 1)  # 他業務は不変
        self.assertFalse(os.path.exists(self.ledger + ".lock"))


if __name__ == "__main__":
    unittest.main(verbosity=2)
