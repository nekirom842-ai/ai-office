# T011: dashboard/index.html の office-anim ブロック（CSS/JS）を抜き出して
# work/claude/t011-mobile/office-anim.css / office-anim.js を作り直す（デモHTMLはこの2つを読み込む）。
# 使い方: python work/claude/t011_build_snippet.py
import pathlib, re

ROOT = pathlib.Path(__file__).resolve().parents[2]
src = (ROOT / "dashboard" / "index.html").read_text(encoding="utf-8")
out = ROOT / "work" / "claude" / "t011-mobile"
out.mkdir(exist_ok=True)

css = re.search(r"/\* ==T011 office-anim CSS begin==.*?/\* ==T011 office-anim CSS end== \*/", src, re.S).group(0)
js = re.search(r"/\* ==T011 office-anim JS begin==.*?/\* ==T011 office-anim JS end== \*/", src, re.S).group(0)

(out / "office-anim.css").write_text(css + "\n", encoding="utf-8")
(out / "office-anim.js").write_text(js + "\n", encoding="utf-8")
print("ok", out)
