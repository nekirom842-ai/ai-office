#!/usr/bin/env python3
"""許可リスト入りスクリプトの改変チェック（T033 目安箱ID22・23）。

問題: .claude/settings.json で「承認なしで実行してよい」としたスクリプトを、AIが中身を書き換えてから
実行すると、承認を通さずに任意の操作ができてしまう（承認回避の抜け道）。
対策: 監督（または森田さん）が中身を確認した時点の SHA256 を scripts/allowlist-hashes.json に記録し、
起動スクリプトの先頭でこのチェックを通す。1つでも変わっていたら AI を起動しない。

使い方（PowerShell, 作業フォルダ C:\\Users\\hazam\\ai-workspace）:
  python -I scripts\\verify-allowlist.py            # 確認（起動前に毎回）
  python -I scripts\\verify-allowlist.py --update   # 監督が git diff で中身を確認した後にだけ実行（基準を更新）
対象: settings.json の allow に出てくる scripts\\*.ps1 / scripts\\*.py と、settings.json 自身、このファイル自身。
終了コード: 0=変更なし / 1=変更あり・基準なし（起動しない。git diff で確認 → 問題なければ --update）
限界: 基準ファイルとスクリプトを同時に書き換えられると検出できない。基準ファイル・settings.json は
      settings.json の ask 規則（AIが編集するときは承認が要る）と git の差分確認で守る。
"""
import argparse
import hashlib
import json
import os
import re
import sys

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
SETTINGS = os.path.join(ROOT, ".claude", "settings.json")
BASELINE = os.path.join(ROOT, "scripts", "allowlist-hashes.json")
SCRIPT_RE = re.compile(r"scripts[\\/]+([A-Za-z0-9_.\-]+\.(?:ps1|py))")


def targets(settings_path=SETTINGS, root=ROOT):
    with open(settings_path, "r", encoding="utf-8") as f:
        data = json.load(f)
    names = set()
    for rule in data.get("permissions", {}).get("allow", []):
        for m in SCRIPT_RE.finditer(rule):
            names.add("scripts/" + m.group(1))
    names.add(".claude/settings.json")
    names.add("scripts/verify-allowlist.py")
    return sorted(names)  # 存在しないものは current() で MISSING になる


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def current(root, names):
    out = {}
    for n in names:
        p = os.path.join(root, n)
        out[n] = sha256(p) if os.path.isfile(p) else "MISSING"
    return out


def compare(base, now):
    """戻り値: 変更点の説明リスト（空なら一致）"""
    diffs = []
    for n, h in sorted(now.items()):
        if n not in base:
            diffs.append("基準なし（新しく許可リストに入った）: " + n)
        elif base[n] != h:
            diffs.append("変更あり: " + n)
    for n in sorted(set(base) - set(now)):
        diffs.append("許可リストから外れた: " + n)
    return diffs


def main(argv=None):
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description="許可リスト入りスクリプトの改変チェック")
    ap.add_argument("--update", action="store_true", help="基準を現在の内容で更新（監督が中身を確認した後だけ）")
    ap.add_argument("--root", default=ROOT, help=argparse.SUPPRESS)
    a = ap.parse_args(argv)
    settings = os.path.join(a.root, ".claude", "settings.json")
    baseline = os.path.join(a.root, "scripts", "allowlist-hashes.json")
    now = current(a.root, targets(settings, a.root))
    if a.update:
        with open(baseline, "w", encoding="utf-8") as f:
            json.dump(now, f, ensure_ascii=False, indent=2)
            f.write("\n")
        print("基準を更新しました（%d件）: %s" % (len(now), os.path.relpath(baseline, a.root)))
        return 0
    if not os.path.isfile(baseline):
        print("NG: 基準ファイルがありません。監督が中身を確認してから --update で作成してください")
        return 1
    with open(baseline, "r", encoding="utf-8") as f:
        base = json.load(f)
    diffs = compare(base, now)
    if diffs:
        for d in diffs:
            print("NG: " + d)
        print("→ AIを起動しないでください。`git diff -- scripts .claude` で中身を確認し、問題なければ --update")
        return 1
    print("OK: 許可リスト入りスクリプト %d件は確認済みの内容のままです" % len(now))
    return 0


if __name__ == "__main__":
    sys.exit(main())
