import sys
from PIL import Image
# usage: crop.py out a b ... (side by side)
out, files = sys.argv[1], sys.argv[2:]
ims = [Image.open(f).convert("RGB") for f in files]
w = sum(i.width for i in ims); h = max(i.height for i in ims)
c = Image.new("RGB", (w, h), "white"); x = 0
for i in ims: c.paste(i, (x, 0)); x += i.width
c.save(out)
