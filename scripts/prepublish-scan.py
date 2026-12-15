#!/usr/bin/env python3
"""公開前の機械チェック（T033 目安箱ID30）。記事・画像説明・配布物を公開する前に実行する。

調べること（見つけたら行番号つきで表示。ファイルは書き換えない・どこにも送らない）:
  [秘密]   APIキー・トークンらしき文字列、パスワード表記
  [個人]   メールアドレス、電話番号、ローカルパス（C:\\Users\\<名前>）、PC名・ユーザー名（--name で追加指定）
  [PR]     アフィリエイト・広告リンクがあるのに「PR」「広告」表記が無い（ステマ規制）
  [要確認] 「要確認」「TODO」「（仮）」などの未確定表記、リダイレクトURL（一次情報URLか）
人の確認が要るもの（一次情報の裏取り・実測値の正しさ・AI量産になっていないか）は最後に一覧で出す。

使い方（PowerShell, 作業フォルダ C:\\Users\\hazam\\ai-workspace）:
  python -I scripts\\prepublish-scan.py work\\t029-article.txt work\\t029-images
  python -I scripts\\prepublish-scan.py work\\t029-article.txt --name 森田
終了コード: 0=機械チェックで問題なし / 1=[秘密][個人][PR] あり（公開しない） / 2=[要確認]のみ
"""
import argparse
import os
import re
import sys

TEXT_EXT = {".md", ".txt", ".html", ".htm", ".svg", ".json", ".csv", ".srt", ".vtt", ".xml", ".yml", ".yaml"}
SECRET = [
    (r"sk-(?:ant-)?[A-Za-z0-9_\-]{20,}", "APIキー(sk-)"),
    (r"AIza[0-9A-Za-z_\-]{35}", "Google APIキー"),
    (r"gh[pousr]_[A-Za-z0-9]{30,}", "GitHubトークン"),
    (r"xox[abposr]-[A-Za-z0-9\-]{10,}", "Slackトークン"),
    (r"AKIA[0-9A-Z]{16}", "AWSアクセスキー"),
    (r"https://(?:discord(?:app)?\.com/api/webhooks|hooks\.slack\.com)/\S+", "Webhook URL"),
    (r"(?i)(?:password|passwd|パスワード)\s*[:：=]\s*\S+", "パスワード表記"),
    (r"-----BEGIN [A-Z ]*PRIVATE KEY-----", "秘密鍵"),
]
PERSONAL = [
    (r"[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}", "メールアドレス"),
    (r"(?<!\d)0\d{1,4}-\d{1,4}-\d{3,4}(?!\d)", "電話番号らしき数字"),
    (r"(?i)[A-Z]:\\Users\\[^\\\s\"'<>]+", "ローカルパス(ユーザー名入り)"),
    (r"(?i)/(?:Users|home)/[A-Za-z0-9._\-]+/", "ローカルパス(ユーザー名入り)"),
]
AD_LINK = r"(?i)amzn\.to|amazon\.co\.jp/[^\s]*tag=|a8\.net|moshimo\.com|valuecommerce|rakuten\.co\.jp/[^\s]*(?:scid|affiliate)|accesstrade|afi-b\.com|px\.a8"
PR_MARK = r"PR|広告|アフィリエイト|プロモーション"
TODO = [
    (r"要確認|未確認|TODO|TBD|FIXME|（仮）|\(仮\)|XXX", "未確定表記"),
    (r"(?i)vertexaisearch\.cloud\.google\.com|google\.[a-z.]+/url\?|bing\.com/ck/", "リダイレクトURL（一次情報URLへ: scripts\\expand-url.py）"),
]
MANUAL = [
    "数値・仕様・価格は一次情報URLと確認日があるか（docs/office-workflow.md「調査メモの出典」）",
    "実測値は実測ログ（runs\\ や work\\）と一致するか",
    "AIの文章を大量・無確認で出していないか（1本ずつ人が読んだか）",
    "実名・ハンドル名の表記方針どおりか（docs/media-policy.md）",
    "画像に個人情報・画面の写り込み（ユーザー名・通知・タブ名）が無いか（画像は目視）",
]


def iter_files(paths):
    for p in paths:
        if os.path.isdir(p):
            for root, _, files in os.walk(p):
                for f in sorted(files):
                    yield os.path.join(root, f)
        else:
            yield p


def scan_text(text, extra_names=()):
    """戻り値: [(区分, 行番号, 説明, 該当文字列)]"""
    hits = []
    lines = text.splitlines()
    rules = [("秘密", SECRET), ("個人", PERSONAL), ("要確認", TODO)]
    names = [(re.escape(n), "指定した名前") for n in extra_names if n]
    for no, ln in enumerate(lines, 1):
        for cat, pats in rules + [("個人", names)]:
            for pat, label in pats:
                for m in re.finditer(pat, ln):
                    hits.append((cat, no, label, m.group(0)[:60]))
    if re.search(AD_LINK, text) and not re.search(PR_MARK, "\n".join(lines[:15])):
        hits.append(("PR", 1, "広告・アフィリエイトリンクがあるが冒頭15行に「PR/広告」表記が無い", ""))
    return hits


def main(argv=None):
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description="公開前の機械チェック")
    ap.add_argument("paths", nargs="+")
    ap.add_argument("--name", action="append", default=[], help="写り込みを探す名前（実名・PC名など。何度でも指定可）")
    a = ap.parse_args(argv)
    worst = 0
    for path in iter_files(a.paths):
        ext = os.path.splitext(path)[1].lower()
        if ext not in TEXT_EXT:
            print("[画像等] %s … 機械チェック対象外。目視で確認" % path)
            continue
        with open(path, "r", encoding="utf-8-sig", errors="replace") as f:
            hits = scan_text(f.read(), a.name)
        for cat, no, label, s in hits:
            print("[%s] %s:%d %s %s" % (cat, path, no, label, ("「%s」" % s) if s else ""))
            worst = max(worst, 2 if cat == "要確認" else 3)
    print("\n人の確認が要る項目:")
    for m in MANUAL:
        print("  - " + m)
    if worst == 3:
        print("結果: NG（[秘密][個人][PR] を直すまで公開しない）")
        return 1
    if worst == 2:
        print("結果: 要確認あり（森田さんの判断が要る箇所を確認）")
        return 2
    print("結果: 機械チェックOK（上の人の確認は別途必要）")
    return 0


if __name__ == "__main__":
    sys.exit(main())
