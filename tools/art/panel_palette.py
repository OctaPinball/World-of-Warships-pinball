"""The panel-safe palette (2026-12-28) and the old -> new colour map.

Why: the real display is a colour PIN2DMD. MPF sends every channel through a gamma ~2.5 table
with 6 bits, after the C7 output curve (scripts/dmd_calibration.gd). The user's eye test on the
panel (palette chart, C7) showed which old colours look the same:
    0-1, 2-3-4 (36/53/71 grey), 8-9 (147/168), 10-11 (187/214), 14-15 (cyan), 26-27 (red/orange)
and that the first visible grey above black is 16.
Model: panel level of an input value v = GAMMA_TABLE[255 * (v/255)^1.25] (0..63).
- Every value from ~16 up to ~70 lands on level 1.
- In the upper range two tones only differ if one is about twice as bright as the other on
  the panel (11 vs 16 and 23 vs 36 merged; 4, 7 and 11 did not).
- A second channel below ~100 vanishes next to a full one (255,90,0 looks plain red).
So every family below climbs in steps of about 2x panel level: max channel 110/135/160/200/255
-> level 4/8/14/29/63, and mixed colours keep their second channel at 130 or more.

The greys follow the recolour trial that worked on the panel (P20, mode_7 tubes): the old greys
spread upwards, and pairs the panel shows alike are merged.

Since 2026-12-28 this is THE palette: running this file writes art/palette/wows_dmd.gpl. The
old monitor palette is kept as art/palette/wows_dmd_v1_monitor.gpl (the keys of OLD_TO_NEW).
Used by tools/art/recolour_art.py (old drawings -> new colours) and by
tools/dmd_calibration/make_pictures.py (test pictures). Run:
    E:\\MPF\\wows\\venv\\mpf\\Scripts\\python.exe tools\\art\\panel_palette.py
"""
import os

# (r, g, b, name) — index 0 is the transparent colour (as in the old palette), so the new
# palette's indices are these list positions.
NEW = [
    (0, 0, 0, "transparent"),
    # greys: panel level 0, 1, 4, 8, 14, 29, 63
    (0, 0, 0, "black"),
    (40, 40, 40, "grey near-black (barely lit)"),
    (110, 110, 110, "grey dark"),
    (135, 135, 135, "grey mid-dark"),
    (160, 160, 160, "grey mid"),
    (200, 200, 200, "grey light"),
    (255, 255, 255, "white"),
    # sea / teal
    (0, 110, 120, "sea deep"),
    (0, 135, 145, "sea dark"),
    (0, 165, 175, "sea"),
    (0, 210, 220, "sea light"),
    (170, 240, 245, "foam"),
    # steel blue (hulls, metal)
    (60, 110, 135, "steel dark"),
    (100, 140, 170, "steel"),
    (140, 180, 210, "steel light"),
    (190, 220, 240, "steel highlight"),
    # fire / red
    (135, 40, 0, "ember"),
    (160, 0, 0, "red dark"),
    (210, 0, 0, "red"),
    (255, 0, 0, "red bright"),
    (255, 130, 0, "red-orange"),
    (255, 170, 0, "orange"),
    (255, 210, 0, "amber"),
    (255, 255, 0, "yellow"),
    (255, 235, 170, "flame pale"),
    # brass
    (160, 110, 0, "brass dark"),
    (200, 160, 30, "brass"),
    (240, 210, 90, "brass light"),
    # greens
    (0, 160, 60, "green dark"),
    (0, 210, 70, "green"),
    (0, 255, 0, "green bright"),
    (0, 255, 150, "mint"),
    # cyan / blue
    (0, 255, 210, "aqua"),
    (0, 255, 255, "cyan"),
    (0, 170, 255, "sky blue"),
    (0, 0, 255, "blue"),
]


def _grey(v):
    return (v, v, v)


# Old palette colour (art/palette/wows_dmd_v1_monitor.gpl) -> new colour.
OLD_TO_NEW = {
    _grey(36): _grey(0), _grey(53): _grey(40), _grey(71): _grey(40),
    _grey(89): _grey(110), _grey(107): _grey(135), _grey(127): _grey(160),
    _grey(147): _grey(200), _grey(168): _grey(200),
    _grey(187): _grey(255), _grey(214): _grey(255),
    (20, 100, 104): (0, 110, 120),
    (37, 160, 160): (0, 165, 175), (26, 183, 183): (0, 165, 175),
    (37, 202, 202): (0, 210, 220),
    (169, 209, 218): (170, 240, 245),
    (59, 85, 94): (60, 110, 135), (72, 102, 113): (60, 110, 135),
    (93, 131, 147): (100, 140, 170), (137, 177, 179): (140, 180, 210),
    (212, 232, 236): (190, 220, 240),
    (112, 41, 20): (135, 40, 0),
    (152, 0, 0): (160, 0, 0), (194, 0, 0): (210, 0, 0),
    (255, 37, 0): (255, 0, 0), (255, 90, 0): (255, 130, 0), (255, 132, 0): (255, 130, 0),
    (251, 169, 7): (255, 170, 0), (255, 204, 0): (255, 210, 0),
    (254, 221, 169): (255, 235, 170),
    (155, 97, 21): (160, 110, 0), (200, 160, 64): (200, 160, 30),
    (0, 166, 81): (0, 160, 60), (0, 245, 146): (0, 255, 150), (0, 255, 204): (0, 255, 210),
    (0, 174, 239): (0, 170, 255),
}


def recolour(rgb):
    """New colour for an old one; colours not in the old palette stay as they are."""
    return OLD_TO_NEW.get(tuple(rgb[:3]), tuple(rgb[:3]))


def write_gpl(path):
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write("GIMP Palette\nName: wows_dmd\nChannels: RGBA\n#\n")
        for i, (r, g, b, name) in enumerate(NEW):
            a = 0 if i == 0 else 255
            f.write("%3d %3d %3d %3d\t%s\n" % (r, g, b, a, name))


if __name__ == "__main__":
    root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    out = os.path.join(root, "art", "palette", "wows_dmd.gpl")
    write_gpl(out)
    print("written", out)
