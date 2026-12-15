"""T033 で追加した道具のテスト（通信なし・一時フォルダのみ使用）。
実行: python -m pytest scripts\\test_t033_tools.py   または  python -I scripts\\test_t033_tools.py
"""
import importlib.util
import json
import os
import shutil
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))


def load(name, file):
    spec = importlib.util.spec_from_file_location(name, os.path.join(HERE, file))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


eu = load("expand_url", "expand-url.py")
ps = load("prepublish_scan", "prepublish-scan.py")
va = load("verify_allowlist", "verify-allowlist.py")


class ExpandUrl(unittest.TestCase):
    def test_offline_forms(self):
        self.assertEqual(eu.expand("https://www.google.com/url?q=https://example.com/a%3Fb%3D1&sa=U"),
                         "https://example.com/a?b=1")
        self.assertEqual(eu.expand("https://duckduckgo.com/l/?uddg=https%3A%2F%2Fexample.org%2Fx"),
                         "https://example.org/x")
        # Bing: u=a1 + base64url("https://example.net/p")
        self.assertEqual(eu.expand("https://www.bing.com/ck/a?!&&p=x&u=a1aHR0cHM6Ly9leGFtcGxlLm5ldC9w&ntb=1"),
                         "https://example.net/p")
        self.assertEqual(eu.expand("https://example.com/direct"), "https://example.com/direct")

    def test_needs_follow_is_not_guessed(self):
        self.assertIsNone(eu.expand("https://vertexaisearch.cloud.google.com/grounding-api-redirect/AbC"))
        self.assertIsNone(eu.expand("https://t.co/abc"))


class PrepublishScan(unittest.TestCase):
    def cats(self, text, names=()):
        return sorted({h[0] for h in ps.scan_text(text, names)})

    def test_detects(self):
        self.assertEqual(self.cats("key sk-ant-" + "a" * 30), ["秘密"])
        self.assertEqual(self.cats("保存先 C:\\Users\\someone\\Desktop"), ["個人"])
        self.assertEqual(self.cats("連絡 test@example.com"), ["個人"])
        self.assertEqual(self.cats("森田です", ["森田"]), ["個人"])
        self.assertEqual(self.cats("価格は要確認"), ["要確認"])
        self.assertEqual(self.cats("おすすめ https://amzn.to/xyz"), ["PR"])
        self.assertEqual(self.cats("【PR】この記事は広告を含みます\nおすすめ https://amzn.to/xyz"), [])
        self.assertEqual(self.cats("普通の文章です。"), [])

    def test_main_exit_codes(self):
        d = tempfile.mkdtemp()
        try:
            ok = os.path.join(d, "ok.md")
            ng = os.path.join(d, "ng.md")
            open(ok, "w", encoding="utf-8").write("普通の記事です。\n")
            open(ng, "w", encoding="utf-8").write("C:\\Users\\someone\\x\n")
            self.assertEqual(ps.main([ok]), 0)
            self.assertEqual(ps.main([ng]), 1)
        finally:
            shutil.rmtree(d, ignore_errors=True)


class VerifyAllowlist(unittest.TestCase):
    def setUp(self):
        self.root = tempfile.mkdtemp()
        os.makedirs(os.path.join(self.root, ".claude"))
        os.makedirs(os.path.join(self.root, "scripts"))
        json.dump({"permissions": {"allow": [
            "PowerShell(python scripts\\\\a.py *)", "Bash(python scripts/a.py *)",
            "PowerShell(powershell -File scripts\\\\b.ps1)"]}},
            open(os.path.join(self.root, ".claude", "settings.json"), "w", encoding="utf-8"))
        for n in ("a.py", "b.ps1", "verify-allowlist.py"):
            open(os.path.join(self.root, "scripts", n), "w", encoding="utf-8").write("# " + n)

    def tearDown(self):
        shutil.rmtree(self.root, ignore_errors=True)

    def test_flow(self):
        r = ["--root", self.root]
        self.assertEqual(va.main(r), 1)                     # 基準なし
        self.assertEqual(va.main(r + ["--update"]), 0)
        self.assertEqual(va.main(r), 0)                     # 一致
        open(os.path.join(self.root, "scripts", "a.py"), "a", encoding="utf-8").write("\nimport os")
        self.assertEqual(va.main(r), 1)                     # AIが書き換えた想定 → 起動しない
        names = va.targets(os.path.join(self.root, ".claude", "settings.json"), self.root)
        self.assertEqual(names, [".claude/settings.json", "scripts/a.py", "scripts/b.ps1", "scripts/verify-allowlist.py"])


if __name__ == "__main__":
    unittest.main()
