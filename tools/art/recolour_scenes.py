"""Recolour the colours written into Godot files from the old palette to the panel-safe one
(2026-12-28), with OLD_TO_NEW from tools/art/panel_palette.py.

    E:\\MPF\\wows\\venv\\mpf\\Scripts\\python.exe tools\\art\\recolour_scenes.py <file> [<file> ...]

Rewrites `Color(r, g, b[, a])` (floats 0..1, as .tscn files store them) and `Color8(r, g, b[, a])`
(ints, as scripts write them) whose RGB is an old palette colour; alpha and everything else stay.
A colour not in the map (white, black, pure green ...) is left alone. Running it twice changes
nothing the second time (no new colour is an old one).
"""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import panel_palette  # noqa: E402

FLOAT = re.compile(r"Color\(\s*([\d.]+)\s*,\s*([\d.]+)\s*,\s*([\d.]+)\s*(,\s*[\d.]+\s*)?\)")
INT = re.compile(r"Color8\(\s*(\d+)\s*,\s*(\d+)\s*,\s*(\d+)\s*(,\s*\d+\s*)?\)")


def _f(v):
    s = ("%.6f" % (v / 255)).rstrip("0").rstrip(".")
    return s if s else "0"


def recolour_text(text):
    count = 0

    def fl(m):
        nonlocal count
        rgb = tuple(round(float(v) * 255) for v in m.groups()[:3])
        new = panel_palette.OLD_TO_NEW.get(rgb)
        if new is None:
            return m.group(0)
        count += 1
        return "Color(%s, %s, %s%s)" % (_f(new[0]), _f(new[1]), _f(new[2]), m.group(4) or "")

    def it(m):
        nonlocal count
        rgb = tuple(int(v) for v in m.groups()[:3])
        new = panel_palette.OLD_TO_NEW.get(rgb)
        if new is None:
            return m.group(0)
        count += 1
        return "Color8(%d, %d, %d%s)" % (new[0], new[1], new[2], m.group(4) or "")

    text = FLOAT.sub(fl, text)
    text = INT.sub(it, text)
    return text, count


if __name__ == "__main__":
    for path in sys.argv[1:]:
        with open(path, encoding="utf-8") as f:
            old = f.read()
        new, n = recolour_text(old)
        if n:
            with open(path, "w", encoding="utf-8", newline="") as f:
                f.write(new)
        print("%3d colour(s): %s" % (n, path))
