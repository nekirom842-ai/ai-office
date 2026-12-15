#!/usr/bin/env python3
"""検索結果などのリダイレクトURLを一次情報URLへ展開する（T033 目安箱ID12・41）。

既定はオフライン: URLの中に元URLが埋め込まれている形式（Google /url?q=、Bing ck/a?u=a1...、
DuckDuckGo uddg=、Yahoo RU=、Facebook l.php?u= など）だけを文字列処理で取り出す。通信しない。
--follow を付けたときだけ、展開できなかったURLへ HEAD 要求を送り、転送先(Location)をたどる
（本文は取得しない・何も送信しない。Gemini の grounding-api-redirect などはこれが必要）。

使い方（PowerShell, 作業フォルダ C:\\Users\\hazam\\ai-workspace）:
  python -I scripts\\expand-url.py "https://www.google.com/url?q=https://example.com/a&sa=U"
  python -I scripts\\expand-url.py --file work\\t026-research.md          # ファイル内のURLを一括展開して一覧表示
  python -I scripts\\expand-url.py --file work\\t026-research.md --follow # 通信して転送先もたどる
出力: 「元URL -> 一次情報URL」。確認日は調査メモ側に書くこと（docs/office-workflow.md「調査メモの出典」）。
終了コード: 0=全件展開済みか元々直リンク / 2=展開できなかったURLあり
"""
import argparse
import base64
import re
import sys
import urllib.error
import urllib.parse
import urllib.request

URL_RE = re.compile(r"https?://[^\s<>\"'）)\]]+")
# ホスト名の一部 → 元URLが入るクエリ名
PARAM_KEYS = (
    ("google.", ("q", "url")),
    ("duckduckgo.com", ("uddg",)),
    ("facebook.com", ("u",)),
    ("youtube.com", ("q",)),       # /redirect?q=
    ("linkedin.com", ("url",)),
    ("t.umblr.com", ("z",)),
    ("slack-redir.net", ("url",)),
    ("safelinks.protection.outlook.com", ("url",)),
)
FOLLOW_HOSTS = ("vertexaisearch.cloud.google.com", "t.co", "bit.ly", "lnkd.in", "goo.gl", "amzn.to", "ow.ly")


def _bing(qs):
    u = (qs.get("u") or [""])[0]
    if u.startswith("a1"):
        raw = u[2:]
        try:
            return base64.urlsafe_b64decode(raw + "=" * (-len(raw) % 4)).decode("utf-8")
        except (ValueError, UnicodeDecodeError):
            return None
    return None


def expand_offline(url):
    """埋め込まれた元URLを取り出す。取り出せなければ None、直リンクならそのまま返す。"""
    p = urllib.parse.urlsplit(url)
    host = p.netloc.lower()
    qs = urllib.parse.parse_qs(p.query)
    if "bing.com" in host and p.path.startswith("/ck/"):
        return _bing(qs)
    if "yahoo." in host and "RU=" in url:
        m = re.search(r"/RU=([^/]+)/", url)
        return urllib.parse.unquote(m.group(1)) if m else None
    for key, names in PARAM_KEYS:
        if key in host:
            for n in names:
                v = (qs.get(n) or [""])[0]
                if v.startswith(("http://", "https://")):
                    return v
            if key == "google." and p.path.startswith("/url"):
                return None
    if any(h == host or host.endswith("." + h) for h in FOLLOW_HOSTS):
        return None  # 転送用ドメイン: オフラインでは分からない
    return url


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *a, **k):
        return None


def follow(url, hops=5, timeout=10):
    opener = urllib.request.build_opener(_NoRedirect)
    for _ in range(hops):
        req = urllib.request.Request(url, method="HEAD", headers={"User-Agent": "expand-url/1.0"})
        try:
            with opener.open(req, timeout=timeout) as r:
                return r.geturl()
        except urllib.error.HTTPError as e:
            loc = e.headers.get("Location")
            if e.code in (301, 302, 303, 307, 308) and loc:
                url = urllib.parse.urljoin(url, loc)
                nxt = expand_offline(url)
                if nxt and nxt != url:
                    url = nxt
                continue
            return None
        except (urllib.error.URLError, OSError, ValueError):
            return None
    return url


def expand(url, allow_follow=False):
    for _ in range(3):  # 二重リダイレクト（google→bing 等）に対応
        nxt = expand_offline(url)
        if nxt is None:
            return follow(url) if allow_follow else None
        if nxt == url:
            return url
        url = nxt
    return url


def main(argv=None):
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description="リダイレクトURLを一次情報URLへ展開する")
    ap.add_argument("urls", nargs="*")
    ap.add_argument("--file", help="このファイル内のURLをすべて展開する（ファイルは書き換えない）")
    ap.add_argument("--follow", action="store_true", help="展開できないURLだけ HEAD 要求で転送先をたどる（通信あり）")
    a = ap.parse_args(argv)
    urls = list(a.urls)
    if a.file:
        with open(a.file, "r", encoding="utf-8-sig") as f:
            urls += URL_RE.findall(f.read())
    if not urls:
        ap.error("URL か --file を指定してください")
    ng = 0
    for u in dict.fromkeys(urls):
        r = expand(u, a.follow)
        if r is None:
            ng += 1
            print("%s -> （展開できず。--follow か手動で確認）" % u)
        elif r != u:
            print("%s -> %s" % (u, r))
        else:
            print("%s -> （直リンク）" % u)
    return 2 if ng else 0


if __name__ == "__main__":
    sys.exit(main())
