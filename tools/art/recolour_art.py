"""Recolour art/*.aseprite from the old monitor palette to the panel-safe one (2026-12-28).

    E:\\MPF\\wows\\venv\\mpf\\Scripts\\python.exe tools\\art\\recolour_art.py            # every file
    E:\\MPF\\wows\\venv\\mpf\\Scripts\\python.exe tools\\art\\recolour_art.py m7_final   # only these

The map is OLD_TO_NEW in tools/art/panel_palette.py (old colour -> new colour); colours not in
it stay. The work is done by recolour_art.lua inside Aseprite (all cels, hidden layers too, not
`ref*` / `_*` layers), which also sets the file's palette to art/palette/wows_dmd.gpl.
Run it once per drawing: a recoloured file has no old colours left, so a second run changes
nothing. Afterwards export the images again: tools/art/export_art.py.
"""
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
import panel_palette  # noqa: E402

ASEPRITE = os.environ.get("ASEPRITE", r"C:\Program Files\Aseprite\Aseprite.exe")
ART = os.path.join(ROOT, "art")
PALETTE = os.path.join(ART, "palette", "wows_dmd.gpl")
LUA = os.path.join(HERE, "recolour_art.lua")


def main(names):
    files = sorted(f for f in os.listdir(ART) if f.endswith(".aseprite"))
    if names:
        files = [f for f in files if f[:-len(".aseprite")] in names]
    with tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False) as m:
        for (r, g, b), (nr, ng, nb) in panel_palette.OLD_TO_NEW.items():
            m.write("%d %d %d %d %d %d\n" % (r, g, b, nr, ng, nb))
    try:
        for f in files:
            r = subprocess.run([ASEPRITE, "-b", os.path.join(ART, f),
                                "--script-param", "map=" + m.name,
                                "--script-param", "pal=" + PALETTE,
                                "--script", LUA], capture_output=True, text=True)
            out = (r.stdout + r.stderr).strip()
            print(out if out else "no output (?): " + f)
    finally:
        os.unlink(m.name)


if __name__ == "__main__":
    main(sys.argv[1:])
