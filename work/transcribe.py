import time, wave
import numpy as np
from faster_whisper import WhisperModel

src = r"C:\Users\hazam\ai-workspace\work\t044-audio.wav"
with wave.open(src, "rb") as w:
    frames = w.readframes(w.getnframes())
audio = np.frombuffer(frames, dtype=np.int16).astype(np.float32) / 32768.0
model = WhisperModel("small", device="cpu", compute_type="int8")
segments, info = model.transcribe(audio, language="ja", vad_filter=True)
start = time.time()
with open(r"C:\Users\hazam\ai-workspace\work\t044-transcript.txt", "w", encoding="utf-8") as f:
    for seg in segments:
        f.write(f"[{seg.start:08.2f} --> {seg.end:08.2f}] {seg.text.strip()}\n")
        f.flush()
print("done", time.time() - start)
