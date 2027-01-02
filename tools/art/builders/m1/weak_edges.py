# Marks weak edges in a preview key sheet of the RAW colours: neighbouring pixels of different colour
# whose panel levels differ too little (the brighter one under 3x the darker, channel by channel).
#   python weak_edges.py <scene.tscn> <shot> <keys> <out.png>   (uses preview_tscn.render via exec)
import os, sys
sys.path.insert(0, r"E:\MPF\wows\venv\mpf\Lib\site-packages")
from mpf.platforms.pin2dmd import GAMMA_TABLE
from PIL import Image
R = r"E:\MPF\wows\wows-dev\World-of-Warships-pinball"
scene, shot, keys, out = sys.argv[1], sys.argv[2], [int(k) for k in sys.argv[3].split(",")], sys.argv[4]
sys.argv = ["x", R, scene, os.devnull, shot]
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "preview_tscn.py"), encoding="utf-8").read()
src = src.split("# PANEL=1")[0]
g = {"__name__": "pv"}; exec(src, g)
L = lambda v: GAMMA_TABLE[int(255 * (v / 255) ** 1.25)]
def lv(p): return tuple(L(c) for c in p[:3])
def weak(a, b):
    la, lb = lv(a), lv(b)
    hi = max(max(la), max(lb))
    if hi == 0: return False
    diff = max(abs(x - y) for x, y in zip(la, lb))
    return diff < hi * 0.6            # ~2.5x or less between the two
S = 4; sheet = Image.new("RGB", (128 * S * 2 + 12, ((len(keys) + 1) // 2) * (32 * S + 6)), (60, 0, 60))
for i, k in enumerate(keys):
    im = g["render"](k).convert("RGB"); px = im.load()
    big = im.resize((128 * S, 32 * S), Image.NEAREST).point(lambda v: v // 3)
    bp = big.load(); n = 0
    for y in range(32):
        for x in range(128):
            for dx, dy in ((1, 0), (0, 1)):
                if x + dx < 128 and y + dy < 32 and px[x, y] != px[x + dx, y + dy] and weak(px[x, y], px[x + dx, y + dy]):
                    n += 1
                    for yy in range(S):
                        for xx in range(S):
                            bp[x * S + xx, y * S + yy] = (255, 0, 255); bp[(x + dx) * S + xx, (y + dy) * S + yy] = (255, 0, 255)
    sheet.paste(big, ((i % 2) * (128 * S + 12), (i // 2) * (32 * S + 6))); print(k, n)
sheet.save(out)
