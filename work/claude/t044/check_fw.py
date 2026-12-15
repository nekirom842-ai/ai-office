import os
import faster_whisper
import ctranslate2
print("faster_whisper", faster_whisper.__version__)
print("ctranslate2", ctranslate2.__version__)
print("cpu", os.cpu_count())
