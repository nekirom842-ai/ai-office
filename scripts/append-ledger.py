#!/usr/bin/env python3
"""tasks/tasks.json へ「追記だけ」を行う書き込みコマンド（T019-1）。

できること:
  - 指定業務の proposals（または reports）の末尾に1件追加する
できないこと（設計上）:
  - 既存の項目・業務・phase・他の値の変更や削除

安全策:
  - UTF-8固定、改行コード（LF/CRLF）は既存ファイルに合わせる
  - ロックファイル tasks/tasks.json.lock（O_EXCL）で同時書き込みを直列化。
    60秒より古いロックは放置されたものとみなして削除する
  - ロックを取った後に再読込し、読み直した内容に追記する（古い内容への上書きを防ぐ）
  - 書き込み前に「追加した1件を除くと元と完全一致する」ことを検証。
    1バイトでも他が変わると書かず失敗終了する
  - 一時ファイルに書いてから os.replace で差し替える（途中で止まっても本体は壊れない）
  - 書き込み前に tasks/tasks.json.bak へ退避コピーを作る（直前の1世代のみ）
  - 既存ファイルを再整形できない（round-trip不一致）場合は書かずに終了する

使い方（PowerShell, 作業フォルダ C:\\Users\\hazam\\ai-workspace）:
  python scripts\\append-ledger.py --task T019 --agent claude --content-file work\\t019-proposal.txt
  python scripts\\append-ledger.py --task T019 --agent claude --content-file work\\t019-proposal.txt --dry-run
  python scripts\\append-ledger.py --task T019 --agent claude --field reports --content "..."
  python scripts\\append-ledger.py --task T021 --agent claude --summary-from work\\t021-claude.md   # 報告書→300字要約→追記を1コマンドで
  python scripts\\append-ledger.py --task T021 --agent claude --field usage --content "時間40分 / 利用枠: 5時間枠の約30%"
オプション:
  --task      業務ID（必須）
  --agent     提案者の agent 名（必須）
  --content-file  本文のUTF-8テキストファイル / --content 直接指定 / --summary-from 報告書.md のどれか1つ
  --field     proposals（既定）/ reports / usage（消費量の記録）
  --at        時刻 "YYYY-MM-DD HH:MM"（省略時は現在時刻）
  --ledger    台帳パス（省略時は本ワークスペースの tasks\\tasks.json。テスト用）
  --dry-run   検証のみ行い書き込まない
終了コード: 0=追記成功（dry-runを含む） / 1=失敗（台帳は変更されていない）
"""
import argparse
import copy
import datetime
import json
import os
import random
import re
import shutil
import sys
import time
import uuid

DEFAULT_LEDGER = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tasks", "tasks.json"))
LOCK_TIMEOUT = 15.0   # 取得を待つ最大秒数
STALE_AFTER = 60.0    # これより古いロックは放置とみなす
LENGTH_WARN = 300     # 要点の目安文字数（超えても書き込みは行い、警告のみ）
FIELDS = ("proposals", "reports", "usage")  # usage: 業務ごとの消費量（T033 目安箱ID32）


def _section(lines, keyword):
    """見出しに keyword を含む節の本文行を返す（次の見出しまで）。"""
    out, inside = [], False
    for ln in lines:
        if ln.lstrip().startswith("#"):
            if inside:
                break
            inside = keyword in ln
            continue
        if inside:
            out.append(ln)
    return out


def _flatten(lines):
    parts = []
    for ln in lines:
        s = ln.strip()
        if not s or s.startswith(("|", "```", ">")):
            continue
        s = re.sub(r"^(?:[-*・]|\d+[.)])\s*", "", s).replace("**", "").replace("`", "")
        if s:
            parts.append(s)
    return " / ".join(parts)


def summarize_markdown(text, path, limit=LENGTH_WARN):
    """報告書(.md)から「結論＋パス＋目安箱」の最小形式（T033 目安箱ID13・20・24）を作る。

    結論: 見出しに「結論」を含む節。無ければタイトル直後の本文
    目安箱: 見出しに「目安箱」を含む節（あれば80字まで）
    """
    lines = text.splitlines()
    concl = _flatten(_section(lines, "結論"))
    if not concl:
        body = []
        for ln in lines:
            if ln.lstrip().startswith("#"):
                if any(b.strip() for b in body):
                    break
                continue
            body.append(ln)
        concl = _flatten(body)
    box = _flatten(_section(lines, "目安箱"))
    tail = " 詳細: " + path.replace("/", "\\")
    if box:
        box = " 目安箱: " + (box if len(box) <= 80 else box[:79] + "…")
    room = limit - len(tail) - len(box)
    if room < 20:
        box, room = "", limit - len(tail)
    if len(concl) > room:
        concl = concl[:max(room - 1, 0)] + "…"
    return (concl + tail + box).strip()


class LedgerError(Exception):
    pass


def dump_ledger(data, raw):
    """既存ファイルの改行コードと末尾改行に合わせて整形する。"""
    newline = "\r\n" if "\r\n" in raw else "\n"
    text = json.dumps(data, ensure_ascii=False, indent=2)
    return text.replace("\n", newline) + (newline if raw.endswith("\n") else "")


class FileLock:
    def __init__(self, target, timeout=LOCK_TIMEOUT):
        self.path = target + ".lock"
        self.timeout = timeout
        self.fd = None

    def __enter__(self):
        deadline = time.monotonic() + self.timeout
        while True:
            try:
                self.fd = os.open(self.path, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
                os.write(self.fd, ("%d %s" % (os.getpid(), time.strftime("%Y-%m-%d %H:%M:%S"))).encode("ascii"))
                return self
            except FileExistsError:
                try:
                    age = time.time() - os.path.getmtime(self.path)
                    if age > STALE_AFTER:
                        os.remove(self.path)
                        continue
                except FileNotFoundError:
                    continue
                except PermissionError:
                    pass
                if time.monotonic() > deadline:
                    raise LedgerError("ロックを取得できませんでした（他の書き込みが続いている可能性）: " + self.path)
                time.sleep(0.05 + random.random() * 0.05)

    def __exit__(self, exc_type, exc, tb):
        if self.fd is not None:
            os.close(self.fd)
            self.fd = None
        try:
            os.remove(self.path)
        except FileNotFoundError:
            pass
        return False


def _replace_with_retry(src, dst, tries=10):
    for i in range(tries):
        try:
            os.replace(src, dst)
            return
        except PermissionError:
            if i == tries - 1:
                raise
            time.sleep(0.1)


def append_entry(ledger, task_id, agent, content, at=None, field="proposals",
                 dry_run=False, lock_timeout=LOCK_TIMEOUT):
    """台帳に1件追記する。成功時は追記後の件数を返す。失敗時は LedgerError を送出し、台帳は変更しない。"""
    if field not in FIELDS:
        raise LedgerError("field は %s のみ" % " / ".join(FIELDS))
    content = (content or "").strip()
    if not content:
        raise LedgerError("本文が空です")
    if not agent:
        raise LedgerError("agent が空です")
    at = at or datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
    item = {"at": at, "agent": agent, "content": content}

    with FileLock(ledger, timeout=lock_timeout):
        # ロック取得後に読み直す
        with open(ledger, "r", encoding="utf-8", newline="") as f:
            raw = f.read()
        try:
            original = json.loads(raw)
        except json.JSONDecodeError as e:
            raise LedgerError("台帳のJSONが不正です（書き込みせず終了）: %s" % e)
        if dump_ledger(original, raw) != raw:
            raise LedgerError("台帳の整形がround-tripで一致しません。手で整形が崩れている可能性があるため書き込みを中止しました")

        matches = [t for t in original.get("tasks", []) if t.get("id") == task_id]
        if len(matches) != 1:
            raise LedgerError("業務ID %s が見つからない、または重複しています（%d件）" % (task_id, len(matches)))

        updated = copy.deepcopy(original)
        task = next(t for t in updated["tasks"] if t.get("id") == task_id)
        created = field not in task  # usage 欄は初回追記時に作る
        items = task.setdefault(field, [])
        if not isinstance(items, list):
            raise LedgerError("%s.%s がリストではありません" % (task_id, field))
        items.append(item)

        # 検証: 追加した1件を除けば元と完全一致すること
        check = copy.deepcopy(updated)
        ct = next(t for t in check["tasks"] if t.get("id") == task_id)
        if created:
            del ct[field]
        else:
            ct[field].pop()
        if check != original:
            raise LedgerError("内部検証に失敗（追加以外の変更を検出）。書き込みを中止しました")

        new_raw = dump_ledger(updated, raw)
        if json.loads(new_raw) != updated:
            raise LedgerError("書き出し内容の再読込検証に失敗。書き込みを中止しました")

        if dry_run:
            return len(items)

        shutil.copy2(ledger, ledger + ".bak")
        tmp = "%s.tmp-%d-%s" % (ledger, os.getpid(), uuid.uuid4().hex[:8])
        try:
            with open(tmp, "w", encoding="utf-8", newline="") as f:
                f.write(new_raw)
                f.flush()
                os.fsync(f.fileno())
            _replace_with_retry(tmp, ledger)
        finally:
            if os.path.exists(tmp):
                os.remove(tmp)
        return len(items)


def main(argv=None):
    p = argparse.ArgumentParser(description="tasks.json へ追記だけを行う（T019）")
    p.add_argument("--task", required=True)
    p.add_argument("--agent", required=True)
    g = p.add_mutually_exclusive_group(required=True)
    g.add_argument("--content-file")
    g.add_argument("--content")
    g.add_argument("--summary-from", help="報告書.md から「結論＋パス＋目安箱」の300字要約を作って追記する")
    p.add_argument("--field", default="proposals", choices=FIELDS)
    p.add_argument("--at")
    p.add_argument("--ledger", default=DEFAULT_LEDGER)
    p.add_argument("--dry-run", action="store_true")
    args = p.parse_args(argv)

    try:
        if args.content_file:
            with open(args.content_file, "r", encoding="utf-8") as f:
                content = f.read()
        elif args.summary_from:
            with open(args.summary_from, "r", encoding="utf-8-sig") as f:
                content = summarize_markdown(f.read(), args.summary_from)
            print("要約(%d字): %s" % (len(content), content))
        else:
            content = args.content
        if len(content.strip()) > LENGTH_WARN:
            print("警告: 本文が%d字です（目安 %d字）。書き込みは行います" % (len(content.strip()), LENGTH_WARN), file=sys.stderr)
        n = append_entry(args.ledger, args.task, args.agent, content, at=args.at,
                         field=args.field, dry_run=args.dry_run)
    except (LedgerError, OSError) as e:
        print("失敗: %s（台帳は変更していません）" % e, file=sys.stderr)
        return 1
    mode = "検証のみ（書き込みなし）" if args.dry_run else "追記しました"
    print("ok: %s %s.%s（現在%d件）" % (mode, args.task, args.field, n))
    return 0


if __name__ == "__main__":
    sys.exit(main())
