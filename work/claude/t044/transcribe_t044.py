"""T044 文字起こし: faster-whisper small / CPU int8 / VAD あり。
使い方（作業フォルダ C:\\Users\\hazam\\ai-workspace で）:
    python -I work\\claude\\t044\\transcribe_t044.py
出力: work\\t044-transcript.txt / work\\t044-transcript.srt （途中経過も逐次追記）
"""
import os
import sys
import time

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
SRC = os.path.join(ROOT, "inbox-video", "stream-full.mp4")
TXT = os.path.join(ROOT, "work", "t044-transcript.txt")
SRT = os.path.join(ROOT, "work", "t044-transcript.srt")


def hms(t, srt=False):
    h, rem = divmod(t, 3600)
    m, s = divmod(rem, 60)
    if srt:
        return "%02d:%02d:%02d,%03d" % (h, m, int(s), int((s - int(s)) * 1000))
    return "%d:%02d:%02d" % (h, m, int(s))


def main():
    from faster_whisper import WhisperModel
    t0 = time.monotonic()
    model = WhisperModel("small", device="cpu", compute_type="int8", cpu_threads=8)
    segs, info = model.transcribe(SRC, language="ja", beam_size=1, vad_filter=True,
                                  vad_parameters={"min_silence_duration_ms": 700},
                                  condition_on_previous_text=False)
    print("audio %.0fs, load %.1fs" % (info.duration, time.monotonic() - t0), flush=True)
    with open(TXT, "w", encoding="utf-8") as ft, open(SRT, "w", encoding="utf-8") as fs:
        for i, s in enumerate(segs, 1):
            text = s.text.strip()
            ft.write("[%s - %s] %s\n" % (hms(s.start), hms(s.end), text))
            fs.write("%d\n%s --> %s\n%s\n\n" % (i, hms(s.start, True), hms(s.end, True), text))
            if i % 50 == 0:
                ft.flush(); fs.flush()
                el = time.monotonic() - t0
                print("%s / %s  経過%.0f秒  %.2f倍速" % (hms(s.end), hms(info.duration), el, s.end / el), flush=True)
    print("done %.0fs" % (time.monotonic() - t0), flush=True)


if __name__ == "__main__":
    sys.exit(main())
