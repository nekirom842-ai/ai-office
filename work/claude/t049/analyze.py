import sys
import numpy as np
from PIL import Image

W = "C:/Users/hazam/ai-workspace/work/"
FILES = {
    "idle": "76EDB517-5B96-4BEF-A5D4-29536979203C-photo-57BC4DF0-5EF5-412F-890F-F2D8D7F23FB7.jpg",
    "pocket": "A1673FE7-7E19-4E9E-BE28-022CA6135168-photo-DFD97C35-64C5-40BF-87C3-B947F336551B.jpg",
    "hold": "1F03FC75-001E-4D8C-A491-0FF5AFC989E5-photo-D564DEBD-90AE-4202-9162-C4EAD7690469.jpg",
}
ims = {k: np.asarray(Image.open(W + v).convert("RGB")).astype(np.int16) for k, v in FILES.items()}
for k, a in ims.items():
    print(k, a.shape)
    g = a.mean(axis=2)
    nonwhite = g < 235
    ys, xs = np.where(nonwhite)
    print("  bbox nonwhite", xs.min(), ys.min(), xs.max(), ys.max())
    # black screen: very dark, within head area
    dark = (a.max(axis=2) < 30)
    dark[600:] = False
    ys, xs = np.where(dark)
    print("  dark bbox", xs.min(), ys.min(), xs.max(), ys.max(), "count", dark.sum())

# alignment: shift search on head region and on legs region
ref = ims["idle"].mean(axis=2)
def best_shift(a, b, y0, y1, x0, x1, r=6):
    best = None
    for dy in range(-r, r + 1):
        for dx in range(-r, r + 1):
            d = np.abs(a[y0:y1, x0:x1] - b[y0 + dy:y1 + dy, x0 + dx:x1 + dx]).mean()
            if best is None or d < best[0]:
                best = (d, dx, dy)
    return best
for k in ["pocket", "hold"]:
    b = ims[k].mean(axis=2)
    print(k, "head shift", best_shift(ref, b, 130, 450, 430, 780))
    print(k, "legs shift", best_shift(ref, b, 1150, 1500, 380, 840))
    print(k, "shoulders shift", best_shift(ref, b, 470, 650, 280, 950))
