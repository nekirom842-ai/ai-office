"""faster-whisper CPU benchmark (T021). Run with: python -I scripts/bench_whisper.py --audio X.wav --models tiny,base,small
Prints one JSON line per model: load seconds, transcribe seconds, audio seconds, real-time factor, first text.
Model weights are downloaded from Hugging Face on first use (tiny ~75MB, base ~145MB, small ~480MB, medium ~1.5GB).
"""
import argparse
import json
import sys
import time
import wave


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--audio", required=True)
    ap.add_argument("--models", default="tiny,base,small")
    ap.add_argument("--lang", default="ja")
    ap.add_argument("--compute", default="int8")
    ap.add_argument("--threads", type=int, default=0)
    a = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    with wave.open(a.audio, "rb") as w:
        audio_sec = w.getnframes() / float(w.getframerate())
    from faster_whisper import WhisperModel

    for name in [m.strip() for m in a.models.split(",") if m.strip()]:
        rec = {"model": name, "compute": a.compute, "audio_sec": round(audio_sec, 1)}
        try:
            t0 = time.perf_counter()
            model = WhisperModel(name, device="cpu", compute_type=a.compute, cpu_threads=a.threads)
            rec["load_sec"] = round(time.perf_counter() - t0, 1)
            t1 = time.perf_counter()
            segs, info = model.transcribe(a.audio, language=a.lang, beam_size=1, vad_filter=False)
            text = "".join(s.text for s in segs)  # generator: decoding happens here
            el = time.perf_counter() - t1
            rec.update(transcribe_sec=round(el, 1), rtf=round(el / audio_sec, 3),
                       x_realtime=round(audio_sec / el, 2), text_head=text[:80])
        except Exception as e:  # report and continue with the next model
            rec["error"] = repr(e)[:200]
        print(json.dumps(rec, ensure_ascii=False), flush=True)


if __name__ == "__main__":
    main()
