# Alternatives for wave 1 (dusk) and wave 4 (flares + fire), 2027-01-01: stills, 4x, for the user.
import runpy, sys
from PIL import Image, ImageDraw
REPO = sys.argv[1]
sys.argv = ['m2_draw.py', REPO]
g = runpy.run_path('m2_draw.py')                      # re-runs the drafts (same output) and gives us its helpers
K, T, WHITE = g['K'], g['T'], g['WHITE']
N, GD, GMD, GM, GL = g['N'], g['GD'], g['GMD'], g['GM'], g['GL']
P = {k: g[k] for k in g if k.startswith('P_')}
COLS = g['COLS']
COLS['sil'] = ({'fin': K, 'body': K, 'belly': K, 'glass': P['P_AMBER'], 'engine': N, 'torp': K, 'gear': K}, None, None)
COLS['fire_b1'] = ({'fin': GMD, 'body': GM, 'belly': GD, 'glass': P['P_ST_L'], 'engine': GMD, 'torp': GL, 'gear': GMD}, None, P['P_RED_OR'])
COLS['fire_b2'] = ({'fin': GMD, 'body': GM, 'belly': GD, 'glass': P['P_ST_L'], 'engine': GMD, 'torp': GL, 'gear': GMD}, None, P['P_ORANGE'])
plane, BOMBER, TORP, ENG2 = g['plane'], g['BOMBER'], g['TORPEDO'], g['ENGINE2']
def ld(p): return Image.open('layers/' + p).convert('RGBA')

def dusk_b():
    im = Image.new('RGBA', (128, 32), K)
    for a, b, col in ((7, 9, P['P_EMBER']), (10, 13, P['P_RED_D']), (14, 17, P['P_RED']),
                      (18, 20, P['P_RED_OR']), (21, 23, P['P_ORANGE'])):
        ImageDraw.Draw(im).rectangle([0, a, 127, b], fill=col)
    return im

def scene(sky, planes, dy, dx, extra=None, sea='dusk'):
    im = Image.new('RGBA', (128, 32), K)
    im.alpha_composite(sky)
    if extra: extra(im, 'back')
    for i, p in enumerate(planes):
        im.alpha_composite(p, (20 + dx[i] - p.width // 2, dy[i] - p.height // 2))
    im.alpha_composite(ld(f'm2_sea/m2_sea_{sea}.png'))
    im.alpha_composite(ld('m2_ship/m2_ship.png'))
    if extra: extra(im, 'front')
    return im

def fire_fx(im, where):
    d = im.putpixel
    if where == 'back':
        for x, y in ((50, 4), (96, 12), (118, 2)):
            for ddx, ddy in ((1, 0), (-1, 0), (0, 1), (0, -1)): d((x + ddx, y + ddy), P['P_AMBER'][:3] + (255,))
            d((x, y), WHITE)
    else:
        for x, base in ((6, 31), (30, 30), (47, 29), (70, 31)):
            for ddx in range(-2, 3):
                for j in range(3 - abs(ddx)):
                    d((x + ddx, base - j), (P['P_RED_D'], P['P_RED'], P['P_ORANGE'])[j])

T1 = BOMBER + TORP; H = BOMBER + ENG2
dx1, dy1 = [0, 18, 36, 54, 72], [10, 11, 10, 11, 10]
dx4, dy4 = [0, 19, 38, 57, 76], [4, 6, 3, 7, 5]
rows = [
    ('1A', scene(ld('m2_skies/m2_sky_dusk.png'), [plane(T1, .55, 16, 'dusk', 0)] * 5, dy1, dx1)),
    ('1B', scene(dusk_b(), [plane(T1, .55, 16, 'sil', 0)] * 5, dy1, dx1)),
    ('4A', scene(ld('m2_skies/m2_sky_fire.png'), [plane(H, .75, 20, 'fire', 0)] * 5, dy4, dx4, fire_fx, 'fire')),
    ('4B', scene(ld('m2_skies/m2_sky_fire.png'), [plane(H, .75, 20, 'fire_b1' if i % 2 else 'fire_b2', 0) for i in range(5)], dy4, dx4, fire_fx, 'fire')),
    ('4C', scene(ld('m2_skies/m2_sky_fire.png'), [plane(H, .75, 20, 'night', 0)] * 5, dy4, dx4, fire_fx, 'fire')),
]
out = Image.new('RGB', (512 + 40, len(rows) * 132), (40, 40, 40))
dr = ImageDraw.Draw(out)
for i, (name, im) in enumerate(rows):
    ImageDraw.Draw(im).rectangle([0, 0, 0, 0])
    out.paste(im.convert('RGB').resize((512, 128), Image.NEAREST), (40, i * 132))
    dr.text((8, i * 132 + 56), name, fill=(255, 255, 255))
out.save('preview/alternatives.png')
print('ok')
