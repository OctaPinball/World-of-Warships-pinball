# GIF of what was on screen in a vpin run between two wall times, sampled at 25 FPS.
#   python vpin_gif.py <run dir> <from HH:MM:SS,mmm> <to> <out.gif>
import csv, os, sys
from PIL import Image
run, a, b, out = sys.argv[1:5]
rows = list(csv.DictReader(open(os.path.join(run, 'frames', 'frames.csv'))))
def ms(t):  # 'HH:MM:SS,mmm' -> ms of day
    h, m, s = t.split(':'); s, f = s.split(','); return ((int(h) * 60 + int(m)) * 60 + int(s)) * 1000 + int(f)
pts = [(ms(r['wall_time'][11:]), r['file']) for r in rows]
frames = []; t = ms(a)
while t <= ms(b):
    f = [p for p in pts if p[0] <= t][-1][1]
    frames.append(Image.open(os.path.join(run, 'frames', f)).convert('RGB').resize((512, 128), Image.NEAREST)); t += 40
frames[0].save(out, save_all=True, append_images=frames[1:], duration=40, loop=0)
print(out, len(frames))
