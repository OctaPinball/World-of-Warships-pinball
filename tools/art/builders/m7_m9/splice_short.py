# Short top views for the merged status picture (2027-01-01): cut vertical strips out of the
# current full-width layers (already in the panel palette) and butt them together at x = 0.
#   mode_7: breech door + ring (x 8..15), the window with the torpedo's tail (24..35), the window
#           with the warhead (86..109), muzzle ring + lamp socket (117..127)   -> 55 px
#   mode_9: rear wall (0..2), breech, chamber with the shell, front armour (20..57), a short
#           barrel end with the muzzle swell (110..116), lamp socket (120..126) -> 55 px
import os, sys
from PIL import Image
I = "E:/MPF/wows/wows-dev/World-of-Warships-pinball/images"
OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True)
M7 = [(8, 15), (24, 35), (86, 109), (117, 127)]
M9 = [(0, 2), (20, 57), (110, 116), (120, 126)]
def splice(src, segs, dst):
    im = Image.open(f"{I}/{src}.png").convert("RGBA")
    out = Image.new("RGBA", (128, 32), (0, 0, 0, 0)); x = 0
    for a, b in segs:
        out.paste(im.crop((a, 0, b + 1, 32)), (x, 0)); x += b - a + 1
    out.save(os.path.join(OUT, dst + ".png")); return x
for s, d in [("m7_launcher_top", "m7_launcher_short")] + [(f"m7_launcher_torpedo_{n}", f"m7_launcher_short_torpedo_{n}") for n in (1, 2, 3)] + [(f"m7_launcher_lamp_{n}", f"m7_launcher_short_lamp_{n}") for n in (1, 2, 3)]:
    w = splice(s, M7, d)
for s, d in [("m9_turret_top", "m9_turret_short")] + [(f"m9_turret_shell_{n}", f"m9_turret_short_shell_{n}") for n in (1, 2, 3)] + [(f"m9_turret_lamp_{n}", f"m9_turret_short_lamp_{n}") for n in (1, 2, 3)]:
    w9 = splice(s, M9, d)
print("widths", w, w9)
