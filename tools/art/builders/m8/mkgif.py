# usage: mkgif.py run_dir from to out.gif   (times "HH:MM:SS,mmm"), 3x scale, real frame timing
import csv, sys
from PIL import Image
run, t0, t1, out = sys.argv[1:5]
rows = [r for r in csv.DictReader(open(f"{run}/frames/frames.csv")) if t0 <= r["wall_time"][11:] <= t1]
ims, durs = [], []
for i, r in enumerate(rows):
    im = Image.open(f"{run}/frames/{r['file']}").convert("RGB")
    ims.append(im.resize((im.width * 3, im.height * 3), Image.NEAREST))
    nxt = int(rows[i + 1]["ms"]) if i + 1 < len(rows) else int(r["ms"]) + 800
    durs.append(max(20, nxt - int(r["ms"])))
ims[0].save(out, save_all=True, append_images=ims[1:], duration=durs, loop=0)
print(out, len(ims), "frames", sum(durs), "ms")
