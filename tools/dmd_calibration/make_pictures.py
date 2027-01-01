"""Test pictures for the DMD calibration (scripts/dmd_calibration.gd), 2026-12-28.

Writes 128 x 32 PNGs to tools/dmd_calibration/pictures/ (that folder has a .gdignore: Godot does
not import them, the calibration script reads them straight from disk). F7 / F8 in the GMC window
step through them in file name order.

    E:\\MPF\\wows\\venv\\mpf\\Scripts\\python.exe tools\\dmd_calibration\\make_pictures.py

Pictures:
  01 palette     every colour of art/palette/wows_dmd.gpl, numbered as in Aseprite (0..41)
  02 dark ramp   top: grey 0, 4, 8 .. 60 (where black ends on the panel)
                 bottom: grey 0, 17, 34 .. 255
  03 hue ramps   grey, red, green, blue, cyan, yellow, 16 steps each from 0 to 255
  22             the panel-safe palette (tools/art/panel_palette.py), numbered by its index
  23..33         scene pictures 07..17 recoloured to the panel-safe palette
  18..21         recolour trials of the mode_2 day and mode_7 tube pictures (VARIANTS)
  34..37         mode_2 night only, one frame per wave (already in the panel-safe palette)
  04..17         real frames of the shot made scenes, taken from vpin runs (tools/vpin/out/<run>/
                 frames/<frame>.png, 256 x 64 window captures). The runs are not versioned: the
                 copied pictures are, so this script only needs the runs to make them again.
"""
import os
import re
import sys

from PIL import Image

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "art"))
import panel_palette  # noqa: E402  (tools/art/panel_palette.py)

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, "tools", "dmd_calibration", "pictures")
PALETTE = os.path.join(ROOT, "art", "palette", "wows_dmd.gpl")
RUNS = os.path.join(ROOT, "tools", "vpin", "out")

# (file name, vpin run, frame): what each scene picture shows is in its name.
FRAMES = [
    ("04_m2_dawn", "111704_mode_2", "00014274"),
    ("05_m2_day", "111704_mode_2", "00015041"),
    ("06_m2_dusk", "111704_mode_2", "00022591"),
    ("07_m2_night", "111704_mode_2", "00026391"),
    ("08_m4_generator", "220348_mode_4", "00021321"),
    ("09_m4_smoke", "220348_mode_4", "00036338"),
    ("10_m5_telegraph", "223140_mode_5", "00018232"),
    ("11_m5_sea", "223140_mode_5", "00026682"),
    ("12_m8_radar", "150615_mode_8", "00019289"),
    ("13_m8_horizon", "150615_mode_8", "00027272"),
    ("14_m3_pilot", "103510_mode_3", "00018072"),
    ("15_m3_sight", "103510_mode_3", "00022306"),
    ("16_m7_tubes", "152605_mode_7", "00015361"),
    ("17_text_page", "111704_mode_2", "00030357"),
    # mode_2 night only (2026-12-28 evening), in the panel-safe palette: one frame per wave
    ("34_m2_w1_dusk", "221433_mode_2", "00014052"),
    ("35_m2_w2_moon", "221433_mode_2", "00019818"),
    ("36_m2_w3_searchlights", "221433_mode_2", "00022202"),
    ("37_m2_w4_fire_lit_bellies", "221433_mode_2", "00024785"),
]

# Recolour trials (2026-12-28, after C7 won): a scene picture with some colours swapped, to see
# on the panel which direction helps. (name, source picture, {old colour: new colour}).
def _greys(pairs):
    return {(a, a, a): (b, b, b) for a, b in pairs}

VARIANTS = [
    # mode_2 day, A: deep blue sky, ship and planes brighter.
    ("18_m2_day_A_dark_sky", "05_m2_day", {
        (59, 85, 94): (0, 40, 90), (72, 102, 113): (0, 60, 130), (93, 131, 147): (40, 110, 190),
        (20, 100, 104): (0, 130, 140),
        **_greys([(53, 40), (71, 70), (89, 140), (107, 165), (127, 190), (147, 210), (168, 230),
                  (187, 245)])}),
    # mode_2 day, B: bright sky, ship and planes as dark silhouettes.
    ("19_m2_day_B_bright_sky", "05_m2_day", {
        (59, 85, 94): (120, 190, 230), (72, 102, 113): (150, 210, 240),
        (93, 131, 147): (190, 230, 250), (20, 100, 104): (0, 110, 130),
        **_greys([(53, 0), (71, 20), (89, 40), (107, 60), (127, 80), (147, 100), (168, 120),
                  (187, 140)])}),
    # mode_7 tubes: the greys spread into the range the panel can tell apart.
    ("20_m7_tubes_A_spread", "16_m7_tubes", _greys([
        (36, 0), (53, 20), (71, 70), (89, 110), (107, 135), (127, 155), (147, 180), (168, 200),
        (187, 225), (214, 245)])),
    ("21_m7_tubes_B_spread_more", "16_m7_tubes", _greys([
        (36, 0), (53, 0), (71, 60), (89, 100), (107, 130), (127, 160), (147, 190), (168, 215),
        (187, 235), (214, 255)])),
]

# The panel-safe palette (tools/art/panel_palette.py) applied to scene pictures: "<n>_new_<scene>"
# is the same frame recoloured old -> new, to compare with the original picture on the panel.
NEW_PALETTE_SCENES = ["07_m2_night", "08_m4_generator", "09_m4_smoke", "10_m5_telegraph",
                      "11_m5_sea", "12_m8_radar", "13_m8_horizon", "14_m3_pilot", "15_m3_sight",
                      "16_m7_tubes", "17_text_page"]

# 3 x 5 digits, rows top to bottom, "1" = lit.
DIGITS = {
    "0": ["111", "101", "101", "101", "111"], "1": ["010", "110", "010", "010", "111"],
    "2": ["111", "001", "111", "100", "111"], "3": ["111", "001", "111", "001", "111"],
    "4": ["101", "101", "111", "001", "001"], "5": ["111", "100", "111", "001", "111"],
    "6": ["111", "100", "111", "101", "111"], "7": ["111", "001", "010", "010", "010"],
    "8": ["111", "101", "111", "101", "111"], "9": ["111", "101", "111", "001", "111"],
}
TEXT = (214, 214, 214)


def text(img, x, y, s, color=TEXT):
    for ch in s:
        for dy, row in enumerate(DIGITS[ch]):
            for dx, bit in enumerate(row):
                if bit == "1":
                    img.putpixel((x + dx, y + dy), color)
        x += 4


def rect(img, x0, y0, w, h, color):
    for y in range(y0, y0 + h):
        for x in range(x0, x0 + w):
            img.putpixel((x, y), color)


def read_palette():
    cols = []
    for line in open(PALETTE, encoding="utf-8"):
        m = re.match(r"\s*(\d+)\s+(\d+)\s+(\d+)", line)
        if m:
            cols.append(tuple(int(v) for v in m.groups()))
    return cols


def palette_page(cols):
    # 3 rows x 14 cells of 9 px: the number on top (5 px), 1 px gap, a 8 x 4 swatch.
    img = Image.new("RGB", (128, 32))
    for i, c in enumerate(cols[:42]):
        x, y = (i % 14) * 9 + 1, (i // 14) * 11
        text(img, x if i >= 10 else x + 2, y, str(i))  # one digit: centred
        rect(img, x, y + 6, 8, 4, c)
    return img


def dark_ramp_page():
    img = Image.new("RGB", (128, 32))
    for i in range(16):
        v = i * 4
        rect(img, i * 8, 0, 7, 15, (v, v, v))
        v = i * 17
        rect(img, i * 8, 17, 7, 15, (v, v, v))
    return img


def hue_ramps_page():
    img = Image.new("RGB", (128, 32))
    hues = [(1, 1, 1), (1, 0, 0), (0, 1, 0), (0, 0, 1), (0, 1, 1), (1, 1, 0)]
    for row, h in enumerate(hues):
        for i in range(16):
            v = i * 17
            rect(img, i * 8, row * 5 + 1, 8, 5, tuple(v * k for k in h))
    return img


def main():
    os.makedirs(OUT, exist_ok=True)
    open(os.path.join(OUT, ".gdignore"), "w").close()
    palette_page(read_palette()).save(os.path.join(OUT, "01_palette.png"))
    dark_ramp_page().save(os.path.join(OUT, "02_dark_ramp.png"))
    hue_ramps_page().save(os.path.join(OUT, "03_hue_ramps.png"))
    for name, run, frame in FRAMES:
        src = os.path.join(RUNS, run, "frames", frame + ".png")
        if not os.path.exists(src):
            print("missing (kept the old picture):", src)
            continue
        im = Image.open(src).convert("RGB").resize((128, 32), Image.NEAREST)
        im.save(os.path.join(OUT, name + ".png"))
    for name, src, cmap in VARIANTS:
        im = Image.open(os.path.join(OUT, src + ".png")).convert("RGB")
        im.putdata([cmap.get(c, c) for c in im.getdata()])
        im.save(os.path.join(OUT, name + ".png"))
    palette_page([c[:3] for c in panel_palette.NEW]).save(os.path.join(OUT, "22_new_palette.png"))
    for n, src in enumerate(NEW_PALETTE_SCENES, start=23):
        im = Image.open(os.path.join(OUT, src + ".png")).convert("RGB")
        im.putdata([panel_palette.recolour(c) for c in im.getdata()])
        im.save(os.path.join(OUT, "%02d_new_%s.png" % (n, src.split("_", 1)[1])))
    print("written to", OUT)


if __name__ == "__main__":
    main()
