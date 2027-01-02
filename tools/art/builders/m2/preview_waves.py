# Quick still of each wave (sky, formation, sea, ship, HUD panel), 4x, for a look before Godot.
import sys
from PIL import Image, ImageDraw
L = 'layers/'
def ld(p): return Image.open(L + p).convert('RGBA')
WAVES = [("dusk", "dusk", "TTTTT", [0, 18, 36, 54, 72], [10, 11, 10, 11, 10]),
         ("moon", "moon", "DDDDD", [0, 14, 28, 42, 56], [6, 3, 7, 2, 5]),
         ("night", "night", "DTDTD", [0, 16, 30, 46, 60], [3, 14, 2, 15, 4]),
         ("fire", "fire", "HHHHH", [0, 19, 38, 57, 76], [4, 6, 3, 7, 5])]
NAMES = {"T": "m2_torpedo_bomber", "D": "m2_dive_bomber", "H": "m2_heavy_bomber"}
SIZE = {"T": 16, "D": 16, "H": 20}
rows = []
for sky, light, types, dx, dy in WAVES:
    im = Image.new('RGBA', (128, 32), (0, 0, 0, 255))
    im.alpha_composite(ld(f'm2_skies/m2_sky_{sky}.png'))
    for i, t in enumerate(types):
        v = '' if light in ('night', 'fire') else '_' + light
        if t == 'D' and light == 'dusk': v = ''
        lit = '_lit' if (light == 'night' and i == 2) else v
        p = ld(f'{NAMES[t]}/{NAMES[t]}{lit}_f1.png')
        im.alpha_composite(p, (20 + dx[i] - SIZE[t] // 2, dy[i] - SIZE[t] // 2))
    im.alpha_composite(ld(f'm2_sea/m2_sea_{sky}.png'))
    im.alpha_composite(ld('m2_ship/m2_ship.png'))
    ImageDraw.Draw(im).rectangle([80, 19, 127, 31], fill=(0, 0, 0, 255))
    rows.append(im.convert('RGB').resize((512, 128), Image.NEAREST))
out = Image.new('RGB', (512, 4 * 132), (60, 0, 60))
for i, r in enumerate(rows): out.paste(r, (0, i * 132))
out.save('preview/waves.png')
pl = Image.new('RGB', (4 * 22 * 4, 8 * 22), (30, 30, 30))
for r, layer in enumerate(['m2_torpedo_bomber/m2_torpedo_bomber', 'm2_torpedo_bomber/m2_torpedo_bomber_dusk', 'm2_torpedo_bomber/m2_torpedo_bomber_lit',
                           'm2_dive_bomber/m2_dive_bomber', 'm2_dive_bomber/m2_dive_bomber_moon', 'm2_dive_bomber/m2_dive_bomber_lit', 'm2_heavy_bomber/m2_heavy_bomber']):
    for f in range(4):
        im = Image.new('RGBA', (20, 20), (0, 0, 0, 255)); im.alpha_composite(ld(f'{layer}_f{f + 1}.png'))
        pl.paste(im.convert('RGB'), (f * 22, r * 22))
pl.resize((pl.width * 4, pl.height * 4), Image.NEAREST).save('preview/planes.png')
