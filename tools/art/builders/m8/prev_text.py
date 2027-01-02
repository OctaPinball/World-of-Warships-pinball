# Offline preview of the m8_ready text phase: composites the exported images like the scene does
# (horizon, smoke drifted, shadow, ghost full, red outline) and draws the two Quadrit 10 labels with a
# 1 px black outline. usage: prev_text.py <out.png>
import sys
from PIL import Image, ImageDraw, ImageFont
I = "images/"
def im(n): return Image.open(I + n + ".png").convert("RGBA")
f = ImageFont.truetype("fonts/Quadrit.ttf", 10)
def text(c, s, y, col):
    d = ImageDraw.Draw(c); w = f.getlength(s); x = round((128 - w) / 2)
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1):
            d.text((x + dx, y + dy), s, font=f, fill=(0, 0, 0, 255))
    d.text((x, y), s, font=f, fill=col)
out = []
for value_on in (True, False):
    c = Image.new("RGBA", (128, 32), (0, 0, 0, 255))
    c.alpha_composite(im("m8_horizon"))
    sm = im("m8_smoke"); c.alpha_composite(sm, (-12, 0)); c.alpha_composite(sm, (116, 0))
    for n in ("m8_ship_shadow", "m8_ship_ghost", "m8_ship_outline"): c.alpha_composite(im(n))
    text(c, "ENEMY SPOTTED", -1, (255, 0, 0, 255))
    if value_on: text(c, "20,000,000", 10, (255, 255, 255, 255))
    out.append(c)
sheet = Image.new("RGBA", (128 * 6, 32 * 6 * 2 + 6), (40, 40, 40, 255))
for i, c in enumerate(out): sheet.paste(c.resize((768, 192), Image.NEAREST), (0, i * 198))
sheet.save(sys.argv[1])
