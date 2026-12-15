#!/usr/bin/env python3
"""T025 YouTube自アカウント動画の編集補助パイプライン。

対象は森田さん自身のYouTube動画のみ。取得は YouTube Studio のダウンロード等の公式手段で
森田さんが行い、ファイルを inbox-video\\ に置く。本スクリプトはネット接続・ログイン・
アップロードを一切しない（faster-whisper のモデル初回ダウンロードを除く）。

流れ:
  1. scan   : inbox-video の新しい動画を見つけ、Whisper文字起こし → ジェーン依頼文を作る
  2. (ジェーン) : jane-request.md を読み、カット候補・切り抜き候補を plan.json 形式で返す
  3. build  : plan.json を検証し、ffmpeg 編集スクリプト edit.ps1 と字幕を作る（--run で書き出し）
  4. (森田さん) : out\\ の書き出し結果を最終確認

使い方（PowerShell, 作業フォルダ C:\\Users\\hazam\\ai-workspace）:
  python -I scripts\\video_pipeline.py scan                      # 1回だけ処理
  python -I scripts\\video_pipeline.py scan --watch --interval 60  # 前面で監視（Ctrl+Cで停止）
  python -I scripts\\video_pipeline.py status
  python -I scripts\\video_pipeline.py check work\\video\\<job>\\plan.json
  python -I scripts\\video_pipeline.py build work\\video\\<job>\\plan.json          # edit.ps1 生成のみ
  python -I scripts\\video_pipeline.py build work\\video\\<job>\\plan.json --run    # 書き出しまで
詳細は work\\t025-claude.md。
"""
import argparse
import datetime
import json
import os
import re
import shutil
import subprocess
import sys
import time

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
INBOX = os.path.join(ROOT, "inbox-video")
JOBS = os.path.join(ROOT, "work", "video")
TEMPLATE = os.path.join(ROOT, "scripts", "templates", "jane-video-request.md")
VIDEO_EXT = {".mp4", ".mov", ".mkv", ".webm", ".m4v", ".avi"}
LOCK_STALE_SEC = 6 * 3600
JANE_MAX_CHARS = 12000  # T033: 依頼文1つあたりの文字起こし上限（約1時間超で分割）

ENCODERS = {
    # T021 実測(i7-6700): x264 medium ≒3x実時間 / h264_qsv ≒6x実時間
    "x264": ["-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p"],
    "qsv": ["-c:v", "h264_qsv", "-preset", "medium", "-global_quality", "22"],
}
AUDIO = ["-c:a", "aac", "-b:a", "192k"]


class PlanError(Exception):
    pass


# ---------------------------------------------------------------- 共通

def log(msg):
    line = "%s %s" % (datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"), msg)
    print(line, flush=True)
    os.makedirs(JOBS, exist_ok=True)
    with open(os.path.join(JOBS, "pipeline.log"), "a", encoding="utf-8") as f:
        f.write(line + "\n")


def find_tool(name):
    local = os.path.join(ROOT, "tools", "ffmpeg", "bin", name + ".exe")
    if os.path.isfile(local):
        return local
    return shutil.which(name)


def read_json(path):
    with open(path, "r", encoding="utf-8-sig") as f:
        return json.load(f)


def write_json(path, data):
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
        f.write("\n")
    os.replace(tmp, path)


def read_plan(path):
    """ジェーンの返答を貼ったままでも読めるよう、```json の囲みや前後の文章を除いてJSON部分だけ読む。"""
    with open(path, "r", encoding="utf-8-sig") as f:
        text = f.read()
    a, b = text.find("{"), text.rfind("}")
    if a < 0 or b < a:
        raise PlanError("JSONオブジェクトが見つかりません")
    return json.loads(text[a:b + 1])


def parse_time(v):
    """秒(数値/文字列), "mm:ss(.f)", "hh:mm:ss(.f)" を秒(float)へ。"""
    if isinstance(v, bool):
        raise PlanError("時刻が不正: %r" % (v,))
    if isinstance(v, (int, float)):
        t = float(v)
    elif isinstance(v, str) and re.fullmatch(r"\s*\d+(\.\d+)?\s*", v):
        t = float(v)
    elif isinstance(v, str) and re.fullmatch(r"\s*\d+(:\d{1,2}){1,2}(\.\d+)?\s*", v):
        t = 0.0
        for p in v.strip().split(":"):
            t = t * 60 + float(p)
        parts = v.strip().split(":")
        if any(float(p) >= 60 for p in parts[1:]):
            raise PlanError("時刻の分/秒が60以上: %r" % v)
    else:
        raise PlanError("時刻が不正: %r（秒 または mm:ss / hh:mm:ss）" % (v,))
    if t < 0:
        raise PlanError("時刻が負: %r" % (v,))
    return t


def fmt_hms(t, sep="."):
    ms = int(round(t * 1000))
    h, ms = divmod(ms, 3600000)
    m, ms = divmod(ms, 60000)
    s, ms = divmod(ms, 1000)
    return "%02d:%02d:%02d%s%03d" % (h, m, s, sep, ms)


def fmt_short(t):
    s = int(t)
    return "%02d:%02d:%02d" % (s // 3600, s % 3600 // 60, s % 60) if s >= 3600 else "%02d:%02d" % (s // 60, s % 60)


def safe_name(stem):
    s = re.sub(r'[<>:"/\\|?*\x00-\x1f]', "_", stem).strip(" .")
    s = re.sub(r"\s+", "_", s)
    return (s or "video")[:60]


def ps_quote(s):
    return "'" + str(s).replace("'", "''") + "'"


# ---------------------------------------------------------------- 字幕

def write_srt(path, segments):
    with open(path, "w", encoding="utf-8") as f:
        for i, s in enumerate(segments, 1):
            f.write("%d\n%s --> %s\n%s\n\n" % (i, fmt_hms(s["start"], ","), fmt_hms(s["end"], ","), s["text"].strip()))


def remap_segments(segments, keep):
    """keep区間(元動画の時刻)をつないだ新しい時間軸へ字幕を写す。区間外の部分は落とす。"""
    out, offset = [], 0.0
    for ks, ke in keep:
        for s in segments:
            a, b = max(s["start"], ks), min(s["end"], ke)
            if b - a >= 0.05:
                out.append({"start": offset + a - ks, "end": offset + b - ks, "text": s["text"]})
        offset += ke - ks
    return out


# ---------------------------------------------------------------- scan（文字起こし）

def is_stable(path, min_age):
    try:
        st = os.stat(path)
    except OSError:
        return False
    return st.st_size > 0 and (time.time() - st.st_mtime) >= min_age


def job_dir_for(src):
    """同名でも別ファイル(サイズ違い)なら別ジョブにする。"""
    base = safe_name(os.path.splitext(os.path.basename(src))[0])
    size = os.path.getsize(src)
    for n in range(0, 100):
        name = base if n == 0 else "%s-%d" % (base, n + 1)
        d = os.path.join(JOBS, name)
        sp = os.path.join(d, "state.json")
        if not os.path.exists(sp):
            return d
        st = read_json(sp)
        if st.get("source_name") == os.path.basename(src) and st.get("source_size") == size:
            return d
    raise RuntimeError("ジョブ名が衝突しすぎています: " + base)


def transcribe(src, model_name, compute, beam, vad, lang):
    from faster_whisper import WhisperModel  # 未導入なら ImportError → 呼び出し側で案内
    model = WhisperModel(model_name, device="cpu", compute_type=compute)
    seg_iter, info = model.transcribe(src, language=lang or None, beam_size=beam, vad_filter=vad)
    segs, last = [], time.monotonic()
    for s in seg_iter:  # generator: ここで実際にデコードが進む
        segs.append({"start": round(s.start, 2), "end": round(s.end, 2), "text": s.text.strip()})
        if time.monotonic() - last > 30:
            log("  ... %s / %s" % (fmt_short(s.end), fmt_short(info.duration)))
            last = time.monotonic()
    return {"duration": round(info.duration, 2), "language": info.language, "segments": segs}


def build_jane_request(job, tr):
    with open(TEMPLATE, "r", encoding="utf-8") as f:
        tpl = f.read()
    lines = ["[%s-%s] %s" % (fmt_short(s["start"]), fmt_short(s["end"]), s["text"]) for s in tr["segments"]]
    return (tpl.replace("{{JOB}}", os.path.basename(job))
               .replace("{{SOURCE}}", tr["source"])
               .replace("{{DURATION}}", fmt_short(tr["duration"]))
               .replace("{{TRANSCRIPT}}", "\n".join(lines) or "（発話が検出されませんでした）"))


def split_segments(segments, max_chars):
    """文字起こしを1パートあたり約 max_chars 字に分ける（区間の途中では切らない）。T033 目安箱ID33"""
    parts, cur, size = [], [], 0
    for s in segments:
        n = len(s["text"]) + 20  # 時刻表記ぶんの概算
        if cur and size + n > max_chars:
            parts.append(cur)
            cur, size = [], 0
        cur.append(s)
        size += n
    if cur or not parts:
        parts.append(cur)
    return parts


def build_jane_requests(job, tr, max_chars=JANE_MAX_CHARS):
    """長尺動画はジェーンの入力上限を超えないよう依頼文を分割する。戻り値: [(ファイル名, 本文)]"""
    parts = split_segments(tr["segments"], max_chars)
    if len(parts) == 1:
        return [("jane-request.md", build_jane_request(job, tr))]
    out, n = [], len(parts)
    for i, segs in enumerate(parts, 1):
        body = build_jane_request(job, dict(tr, segments=segs))
        head = ("> **分割依頼 パート%d/%d（%s〜%s）**。このパートの範囲だけを見てJSONを返してください。"
                "clips の id は p%d- で始めてください。返答は plan-part%d.json として保存し、"
                "全パートがそろったら `python -I scripts\\video_pipeline.py merge <ジョブフォルダ>` で plan.json にまとめます。\n\n"
                % (i, n, fmt_short(segs[0]["start"]), fmt_short(segs[-1]["end"]), i, i))
        out.append(("jane-request-part%d.md" % i, head + body))
    index = ["# ジェーン依頼文（分割版・%dパート）" % n, "",
             "長尺のため依頼文を分割しました。このファイルは目次です。ジェーンには part ファイルを1つずつ渡してください。", ""]
    index += ["- %s" % name for name, _ in out]
    out.append(("jane-request.md", "\n".join(index) + "\n"))
    return out


def process_one(src, args):
    job = job_dir_for(src)
    os.makedirs(job, exist_ok=True)
    sp = os.path.join(job, "state.json")
    state = read_json(sp) if os.path.exists(sp) else {}
    if state.get("status") == "transcribed":
        return False
    if state.get("status") == "error" and not args.retry:
        return False
    try:
        rel = os.path.relpath(src, ROOT)
    except ValueError:  # 別ドライブ
        rel = os.path.abspath(src)
    state.update(source_name=os.path.basename(src), source_path=rel,
                 source_size=os.path.getsize(src), status="running",
                 started=datetime.datetime.now().isoformat(timespec="seconds"))
    write_json(sp, state)
    log("start: %s -> %s (model=%s)" % (state["source_name"], os.path.relpath(job, ROOT), args.model))
    try:
        t0 = time.monotonic()
        tr = transcribe(src, args.model, args.compute, args.beam, not args.no_vad, args.lang)
        tr.update(source=state["source_path"], model=args.model)
        write_json(os.path.join(job, "transcript.json"), tr)
        write_srt(os.path.join(job, "transcript.srt"), tr["segments"])
        for name, body in build_jane_requests(job, tr):
            with open(os.path.join(job, name), "w", encoding="utf-8") as f:
                f.write(body)
        el = time.monotonic() - t0
        state.update(status="transcribed", transcribe_sec=round(el, 1), duration=tr["duration"],
                     segments=len(tr["segments"]), finished=datetime.datetime.now().isoformat(timespec="seconds"))
        write_json(sp, state)
        log("done : %s 長さ%s 処理%.0f秒 区間%d → %s" % (state["source_name"], fmt_short(tr["duration"]), el,
                                                  len(tr["segments"]), os.path.relpath(os.path.join(job, "jane-request.md"), ROOT)))
        return True
    except ImportError:
        state.update(status="pending", error="faster-whisper 未導入")
        write_json(sp, state)
        log("中断: faster-whisper が未導入です。scripts\\setup-free-tools.ps1 を実行してから再度 scan してください")
        raise SystemExit(2)
    except Exception as e:
        state.update(status="error", error=repr(e)[:300])
        write_json(sp, state)
        log("error: %s %r（--retry で再試行）" % (state["source_name"], e))
        return False


class ScanLock:
    def __init__(self):
        self.path = os.path.join(JOBS, ".scan.lock")

    def __enter__(self):
        os.makedirs(JOBS, exist_ok=True)
        try:
            if time.time() - os.path.getmtime(self.path) > LOCK_STALE_SEC:
                os.remove(self.path)
        except FileNotFoundError:
            pass
        try:
            self.fd = os.open(self.path, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
        except FileExistsError:
            raise SystemExit("別の scan が実行中です（%s）。止まっているのが確実なら、このファイルを archive\\ へ移してください" % self.path)
        os.write(self.fd, ("%d %s" % (os.getpid(), time.strftime("%Y-%m-%d %H:%M:%S"))).encode())
        return self

    def __exit__(self, *a):
        os.close(self.fd)
        try:
            os.remove(self.path)  # 自分が作ったロックのみ
        except FileNotFoundError:
            pass
        return False


def scan_once(args):
    os.makedirs(INBOX, exist_ok=True)
    found = 0
    for name in sorted(os.listdir(INBOX)):
        p = os.path.join(INBOX, name)
        if not os.path.isfile(p) or os.path.splitext(name)[1].lower() not in VIDEO_EXT:
            continue  # .crdownload 等のダウンロード途中ファイルは拡張子で除外
        if not is_stable(p, args.min_age):
            log("skip(書き込み中の可能性): " + name)
            continue
        if process_one(p, args):
            found += 1
    return found


def cmd_scan(args):
    with ScanLock():
        if not args.watch:
            n = scan_once(args)
            log("scan完了: 新規処理 %d 件" % n)
            return 0
        log("監視開始: %s を %d 秒ごとに確認（Ctrl+C で停止）" % (INBOX, args.interval))
        try:
            while True:
                scan_once(args)
                time.sleep(args.interval)
        except KeyboardInterrupt:
            log("監視停止")
        return 0


def cmd_status(args):
    if not os.path.isdir(JOBS):
        print("ジョブなし")
        return 0
    for d in sorted(os.listdir(JOBS)):
        sp = os.path.join(JOBS, d, "state.json")
        if os.path.isfile(sp):
            st = read_json(sp)
            print("%-30s %-12s %s %s" % (d, st.get("status"), st.get("source_name"), st.get("error", "")))
    return 0


# ---------------------------------------------------------------- plan 検証・ffmpeg 生成

def merge_ranges(rs):
    out = []
    for a, b in sorted(rs):
        if out and a <= out[-1][1]:
            out[-1][1] = max(out[-1][1], b)
        else:
            out.append([a, b])
    return [tuple(x) for x in out]


def complement(cuts, duration, min_keep=0.3):
    keep, pos = [], 0.0
    for a, b in cuts:
        if a - pos >= min_keep:
            keep.append((pos, a))
        pos = max(pos, b)
    if duration - pos >= min_keep:
        keep.append((pos, duration))
    return keep


def load_plan(plan_path, duration=None):
    """plan.json を読み検証する。戻り値: (plan, cuts[(s,e)], clips[dict], warnings)"""
    plan = read_plan(plan_path)
    if not isinstance(plan, dict):
        raise PlanError("plan.json の最上位はオブジェクト")
    warns, cuts, clips = [], [], []
    for i, c in enumerate(plan.get("cuts") or []):
        if c.get("adopt", True) is False:
            continue
        s, e = parse_time(c.get("start")), parse_time(c.get("end"))
        if e <= s:
            raise PlanError("cuts[%d]: end <= start" % i)
        if duration and s >= duration:
            raise PlanError("cuts[%d]: 開始 %s が動画の長さ %s を超えています" % (i, fmt_short(s), fmt_short(duration)))
        if duration and e > duration:
            warns.append("cuts[%d]: 終了を動画末尾に丸めました" % i)
            e = duration
        cuts.append((s, e))
    merged = merge_ranges(cuts)
    if len(merged) != len(cuts):
        warns.append("重なったカット区間を結合しました（%d→%d）" % (len(cuts), len(merged)))
    seen = set()
    for i, c in enumerate(plan.get("clips") or []):
        if c.get("adopt", True) is False:
            continue
        s, e = parse_time(c.get("start")), parse_time(c.get("end"))
        if e <= s:
            raise PlanError("clips[%d]: end <= start" % i)
        if duration and e > duration:
            raise PlanError("clips[%d]: 終了 %s が動画の長さ %s を超えています" % (i, fmt_short(e), fmt_short(duration)))
        cid = safe_name(str(c.get("id") or "clip%d" % (i + 1)))
        if cid in seen:
            raise PlanError("clips[%d]: id 重複 %s" % (i, cid))
        seen.add(cid)
        if c.get("vertical") and e - s > 180:
            warns.append("clips[%d]: 縦型で%d秒（YouTubeショートの上限3分を超過）" % (i, e - s))
        crop_x = c.get("crop_x", 0.5)  # T033 ID34: 縦型の切り出し位置 0.0=左端 0.5=中央 1.0=右端
        if isinstance(crop_x, bool) or not isinstance(crop_x, (int, float)) or not 0.0 <= crop_x <= 1.0:
            raise PlanError("clips[%d]: crop_x は 0.0（左端）〜1.0（右端）の数値" % i)
        clips.append({"id": cid, "start": s, "end": e, "vertical": bool(c.get("vertical")), "title": c.get("title", ""),
                      "crop_x": float(crop_x)})
    return plan, merged, clips, warns


def ffprobe_info(src):
    fp = find_tool("ffprobe")
    if not fp:
        return None
    r = subprocess.run([fp, "-v", "error", "-show_entries", "format=duration:stream=codec_type", "-of", "json", src],
                       capture_output=True, text=True, encoding="utf-8")
    if r.returncode != 0:
        raise PlanError("ffprobe 失敗: " + r.stderr.strip()[:200])
    j = json.loads(r.stdout)
    return {"duration": float(j["format"]["duration"]),
            "has_audio": any(s.get("codec_type") == "audio" for s in j.get("streams", []))}


def cut_command(src, out, keep, has_audio, enc):
    parts, labels = [], []
    for i, (a, b) in enumerate(keep):
        parts.append("[0:v]trim=start=%.3f:end=%.3f,setpts=PTS-STARTPTS[v%d]" % (a, b, i))
        labels.append("[v%d]" % i)
        if has_audio:
            parts.append("[0:a]atrim=start=%.3f:end=%.3f,asetpts=PTS-STARTPTS[a%d]" % (a, b, i))
            labels.append("[a%d]" % i)
    parts.append("%sconcat=n=%d:v=1:a=%d[outv]%s" % ("".join(labels), len(keep), 1 if has_audio else 0,
                                                    "[outa]" if has_audio else ""))
    cmd = ["-hide_banner", "-n", "-i", src, "-filter_complex", ";".join(parts), "-map", "[outv]"]
    if has_audio:
        cmd += ["-map", "[outa]"] + AUDIO
    return cmd + ENCODERS[enc] + ["-movflags", "+faststart", out]


def clip_command(src, out, clip, has_audio, enc):
    cmd = ["-hide_banner", "-n", "-ss", "%.3f" % clip["start"], "-i", src, "-t", "%.3f" % (clip["end"] - clip["start"])]
    if clip["vertical"]:
        cx = clip.get("crop_x", 0.5)
        if cx == 0.5:
            cmd += ["-vf", "crop=trunc(ih*9/16/2)*2:ih,scale=1080:1920,setsar=1"]  # 中央切り出しの9:16
        else:  # T033 ID34: 被写体が端にいるとき plan.json の crop_x で位置を指定
            cmd += ["-vf", "crop=trunc(ih*9/16/2)*2:ih:trunc((iw-ow)*%.3f/2)*2:0,scale=1080:1920,setsar=1" % cx]
    cmd += ENCODERS[enc] + (AUDIO if has_audio else ["-an"])
    return cmd + ["-movflags", "+faststart", out]


def cmd_check(args):
    return cmd_build(args, check_only=True)


def cmd_build(args, check_only=False):
    plan_path = os.path.abspath(args.plan)
    job = os.path.dirname(plan_path)
    st_path = os.path.join(job, "state.json")
    state = read_json(st_path) if os.path.isfile(st_path) else {}
    src = os.path.join(ROOT, state["source_path"]) if state.get("source_path") else None
    try:
        raw_plan = read_plan(plan_path)
    except (OSError, ValueError, PlanError) as e:
        print("plan.json を読めません: %s" % e, file=sys.stderr)
        return 1
    plan_src = raw_plan.get("source") if isinstance(raw_plan, dict) else None
    if plan_src:
        src = plan_src if os.path.isabs(plan_src) else os.path.join(ROOT, plan_src)
    if not src or not os.path.isfile(src):
        print("失敗: 元動画が見つかりません（state.json の source_path か plan.json の source を確認）: %s" % src, file=sys.stderr)
        return 1
    info = None
    try:
        info = ffprobe_info(src)
    except PlanError as e:
        print("警告: %s" % e, file=sys.stderr)
    tr_path = os.path.join(job, "transcript.json")
    tr = read_json(tr_path) if os.path.isfile(tr_path) else None
    duration = (info or {}).get("duration") or (tr or {}).get("duration") or state.get("duration")
    has_audio = (info or {}).get("has_audio", True)
    try:
        plan, cuts, clips, warns = load_plan(plan_path, duration)
    except (PlanError, ValueError, KeyError) as e:
        print("plan.json エラー: %s" % e, file=sys.stderr)
        return 1
    for w in warns:
        print("警告: " + w)
    keep = complement(cuts, duration) if cuts and duration else []
    if cuts and not duration:
        print("失敗: 動画の長さが不明のためカット版を作れません（ffprobe か transcript.json が必要）", file=sys.stderr)
        return 1
    removed = sum(b - a for a, b in cuts)
    print("元動画: %s 長さ%s / カット%d箇所(計%.1f秒) → 残り%d区間 / 切り抜き%d本"
          % (os.path.relpath(src, ROOT), fmt_short(duration or 0), len(cuts), removed, len(keep), len(clips)))
    if check_only:
        print("ok: plan.json は有効です")
        return 0

    out_dir = os.path.join(job, "out")
    os.makedirs(out_dir, exist_ok=True)
    jobs = []
    if keep:
        jobs.append(("edited.mp4", cut_command(src, os.path.join(out_dir, "edited.mp4"), keep, has_audio, args.encoder)))
        if tr:
            write_srt(os.path.join(out_dir, "edited.srt"), remap_segments(tr["segments"], keep))
    for c in clips:
        name = "clip-%s.mp4" % c["id"]
        jobs.append((name, clip_command(src, os.path.join(out_dir, name), c, has_audio, args.encoder)))
        if tr:
            write_srt(os.path.join(out_dir, "clip-%s.srt" % c["id"]), remap_segments(tr["segments"], [(c["start"], c["end"])]))
    if not jobs:
        print("採用されたカット/切り抜きがありません")
        return 0

    ff = find_tool("ffmpeg") or "ffmpeg"
    ps = os.path.join(job, "edit.ps1")
    with open(ps, "w", encoding="utf-8-sig") as f:  # BOM付き: Windows PowerShell 5.1 で日本語パスを正しく読むため
        f.write("# T025 自動生成: %s から作成 %s\n# 出力先は out\\。既存ファイルは上書きしない(-n)。\n"
                % (os.path.basename(plan_path), datetime.datetime.now().strftime("%Y-%m-%d %H:%M")))
        f.write("$ErrorActionPreference = 'Stop'\n$ff = %s\n" % ps_quote(ff))
        for name, cmd in jobs:
            f.write("\nWrite-Host %s\n& $ff %s\n" % (ps_quote("書き出し: " + name), " ".join(ps_quote(x) for x in cmd)))
            f.write("if ($LASTEXITCODE -ne 0) { throw %s }\n" % ps_quote("ffmpeg 失敗: " + name))
    print("生成: %s（%d本）" % (os.path.relpath(ps, ROOT), len(jobs)))
    if not args.run:
        print("書き出すには: powershell -NoProfile -ExecutionPolicy Bypass -File %s  または  build --run" % os.path.relpath(ps, ROOT))
        return 0
    if not find_tool("ffmpeg"):
        print("失敗: ffmpeg が見つかりません", file=sys.stderr)
        return 1
    for name, cmd in jobs:
        if os.path.exists(os.path.join(out_dir, name)):
            log("skip(既に存在): " + name)
            continue
        log("書き出し開始: %s" % name)
        t0 = time.monotonic()
        r = subprocess.run([ff] + cmd)
        if r.returncode != 0:
            log("失敗: %s (exit %d)" % (name, r.returncode))
            return 1
        log("書き出し完了: %s %.0f秒" % (name, time.monotonic() - t0))
    log("全書き出し完了 → %s を森田さんが確認" % os.path.relpath(out_dir, ROOT))
    return 0


def merge_plan_parts(job):
    """plan-part1.json, plan-part2.json ... を1つの plan dict にまとめる（T033 ID33）"""
    found = []
    for name in os.listdir(job):
        m = re.fullmatch(r"plan-part(\d+)\.json", name)
        if m:
            found.append((int(m.group(1)), name))
    if not found:
        raise PlanError("plan-partN.json が見つかりません: " + job)
    merged = {"job": os.path.basename(job), "cuts": [], "clips": [], "notes": ""}
    notes = []
    for no, name in sorted(found):
        part = read_plan(os.path.join(job, name))
        if not isinstance(part, dict):
            raise PlanError("%s の最上位はオブジェクト" % name)
        merged["cuts"] += list(part.get("cuts") or [])
        for c in part.get("clips") or []:
            c = dict(c)
            cid = str(c.get("id") or "clip%d" % (len(merged["clips"]) + 1))
            c["id"] = cid if cid.startswith("p%d-" % no) else "p%d-%s" % (no, cid)
            merged["clips"].append(c)
        if part.get("notes"):
            notes.append("[part%d] %s" % (no, part["notes"]))
    merged["notes"] = "\n".join(notes)
    return merged, [n for _, n in sorted(found)]


def cmd_merge(args):
    job = os.path.abspath(args.job)
    out = os.path.join(job, "plan.json")
    if os.path.exists(out):
        print("失敗: plan.json が既にあります（上書きしません）。不要なら archive\\ へ移してから再実行: %s" % out, file=sys.stderr)
        return 1
    try:
        merged, names = merge_plan_parts(job)
    except (OSError, ValueError, PlanError) as e:
        print("失敗: %s" % e, file=sys.stderr)
        return 1
    write_json(out, merged)
    print("ok: %s をまとめました → %s（カット%d / 切り抜き%d）。次に check で検証してください"
          % (", ".join(names), os.path.relpath(out, ROOT), len(merged["cuts"]), len(merged["clips"])))
    return 0


# ---------------------------------------------------------------- main

def main(argv=None):
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
    p = argparse.ArgumentParser(description="T025 自アカウント動画の編集補助")
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("scan", help="inbox-video の新規動画を文字起こししジェーン依頼文を作る")
    s.add_argument("--watch", action="store_true", help="前面で定期監視（常駐登録はしない）")
    s.add_argument("--interval", type=int, default=60)
    s.add_argument("--min-age", type=int, default=30, help="最終更新からこの秒数たったファイルだけ処理（コピー途中対策）")
    s.add_argument("--model", default="small", help="tiny/base/small/medium（大きいほど高精度・低速）")
    s.add_argument("--compute", default="int8")
    s.add_argument("--beam", type=int, default=1)
    s.add_argument("--lang", default="ja", help="空文字で自動判定")
    s.add_argument("--no-vad", action="store_true", help="無音区間の自動スキップを無効化")
    s.add_argument("--retry", action="store_true", help="error のジョブも再処理")
    s.set_defaults(func=cmd_scan)
    sub.add_parser("status", help="ジョブ一覧").set_defaults(func=cmd_status)
    for name, fn in (("check", cmd_check), ("build", cmd_build)):
        b = sub.add_parser(name, help="plan.json の検証" if name == "check" else "ffmpeg 編集スクリプト生成（--runで書き出し）")
        b.add_argument("plan")
        b.add_argument("--encoder", choices=sorted(ENCODERS), default="x264")
        b.add_argument("--run", action="store_true")
        b.set_defaults(func=fn)
    m = sub.add_parser("merge", help="分割依頼の返答 plan-partN.json を plan.json にまとめる（上書きしない）")
    m.add_argument("job", help="work\\video\\<ジョブ> フォルダ")
    m.set_defaults(func=cmd_merge)
    args = p.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
