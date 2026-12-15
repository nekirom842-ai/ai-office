from PIL import Image
im = Image.open(r"C:/Users/hazam/ai-workspace/work/crt-character-front-reference.png").convert("RGB")
print(im.size)
w, h = im.size
# row/col bounding boxes of non-background pixels
def bright(p): return max(p)
px = im.load()
for y in range(0, h, 10):
    xs = [x for x in range(w) if bright(px[x, y]) > 18]
    if xs:
        print(y, xs[0], xs[-1], len(xs))
# sample colors
for pt in [(5,5),(500,300),(530,350),(470,550),(530,100),(560,80),(450,40),(430,100),(527,195),(415,465)]:
    print(pt, px[pt])
