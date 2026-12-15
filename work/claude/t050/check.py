import shutil, importlib
print("ffmpeg", shutil.which("ffmpeg"))
for m in ["PIL", "numpy", "cv2", "imageio_ffmpeg"]:
    try:
        mod = importlib.import_module(m)
        print(m, getattr(mod, "__version__", "ok"))
    except Exception as e:
        print(m, "NG", e)
from PIL import Image
import glob
for f in glob.glob("C:/Users/hazam/ai-workspace/work/*-photo-*.jpg"):
    print(f.split("/")[-1][:8], Image.open(f).size)
