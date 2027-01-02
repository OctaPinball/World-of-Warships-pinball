"""Export the Aseprite sources in art/ to images/, in the formats the project uses.

Run with the MPF venv python, from the project folder:

    E:\\MPF\\wows\\venv\\mpf\\Scripts\\python.exe tools\\art\\export_art.py            # every file
    E:\\MPF\\wows\\venv\\mpf\\Scripts\\python.exe tools\\art\\export_art.py m9_breech  # some files
    ... export_art.py --images <dir>   # export elsewhere (a trial run; its manifest goes there too)

Rules (art/README.md explains them for drawing):
- Every layer of an art/*.aseprite file is one image, named after the LAYER (globally unique,
  ^[a-z0-9_]+$, like the slide / widget names). Layers whose name starts with 'ref' or '_' are
  references / helpers and are not exported. Hidden layers are exported too.
- One frame, or all frames identical -> images/<layer>.png.
- Several different frames -> images/<layer>_spritesheet.png (horizontal strip) and
  images/<layer>.gif. The generator / CLAUDE.md derive the frame count as
  spritesheet width / gif width, so both are written.
- The script only overwrites images it wrote itself (listed in art/exported.txt). An existing
  image of the same name that it did not write is an error: rename the layer.

Needs Aseprite (default C:\\Program Files\\Aseprite\\Aseprite.exe, or the ASEPRITE environment
variable) and Pillow (requirements.txt).
"""
import json
import os
import re
import subprocess
import sys
import tempfile

from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
ART = os.path.join(ROOT, "art")
IMAGES = os.path.join(ROOT, "images")
MANIFEST = os.path.join(ART, "exported.txt")
ASEPRITE = os.environ.get("ASEPRITE", r"C:\Program Files\Aseprite\Aseprite.exe")
NAME_RE = re.compile(r"^[a-z0-9_]+$")


def ase(*args):
    """Run Aseprite in batch mode, return stdout; raise on failure."""
    r = subprocess.run([ASEPRITE, "-b", *args], capture_output=True, text=True)
    if r.returncode != 0:
        raise RuntimeError(f"Aseprite failed ({r.returncode}): {' '.join(args)}\n{r.stderr}")
    return r.stdout


def read_manifest():
    if not os.path.isfile(MANIFEST):
        return set()
    with open(MANIFEST, encoding="utf-8") as f:
        return {line.strip() for line in f if line.strip() and not line.startswith("#")}


def write_manifest(names):
    with open(MANIFEST, "w", encoding="utf-8", newline="\n") as f:
        f.write("# Images in images/ written by tools/art/export_art.py (it overwrites only these).\n")
        for n in sorted(names):
            f.write(n + "\n")


def export_layer(src, layer, tmp, owned, written):
    """Export one layer; returns a one-line report."""
    sheet = os.path.join(tmp, "sheet.png")
    data = os.path.join(tmp, "sheet.json")
    # --all-layers: hidden layers count too (alternatives such as a closed hatch are hidden
    # while drawing); --layer then keeps only this one.
    ase("--all-layers", "--layer", layer, src, "--sheet", sheet, "--sheet-type", "horizontal",
        "--data", data, "--format", "json-array")
    with open(data, encoding="utf-8") as f:
        meta = json.load(f)
    frames = meta["frames"]
    w = frames[0]["sourceSize"]["w"]
    im = Image.open(sheet).convert("RGBA")
    cells = [im.crop((i * w, 0, (i + 1) * w, im.height)) for i in range(len(frames))]
    static = all(c.tobytes() == cells[0].tobytes() for c in cells[1:])

    targets = [f"{layer}.png"] if static else [f"{layer}_spritesheet.png", f"{layer}.gif"]
    for t in targets:
        if os.path.exists(os.path.join(IMAGES, t)) and t not in owned:
            raise RuntimeError(f"images/{t} exists and was not written by this script: "
                               f"rename layer '{layer}' in {os.path.basename(src)}")
    # an image that changed between static and animated leaves its other form behind
    for old in (f"{layer}.png", f"{layer}_spritesheet.png", f"{layer}.gif"):
        if old not in targets and old in owned and os.path.exists(os.path.join(IMAGES, old)):
            os.remove(os.path.join(IMAGES, old))
            owned.discard(old)

    if static:
        cells[0].save(os.path.join(IMAGES, targets[0]))
        report = f"{targets[0]} ({w}x{im.height})"
    else:
        im.save(os.path.join(IMAGES, targets[0]))
        ase("--all-layers", "--layer", layer, src, "--save-as", os.path.join(IMAGES, targets[1]))
        durations = {fr["duration"] for fr in frames}
        fps = 1000 / frames[0]["duration"]
        report = (f"{targets[0]} + {targets[1]} ({len(frames)} frames of {w}x{im.height}, "
                  f"{fps:g} FPS" + (", WARNING: frame durations differ" if len(durations) > 1 else "") + ")")
    owned.update(targets)
    written.update(targets)
    return report


def main(argv):
    global IMAGES, MANIFEST
    if "--images" in argv:
        i = argv.index("--images")
        IMAGES = os.path.abspath(argv[i + 1])
        MANIFEST = os.path.join(IMAGES, "exported.txt")
        os.makedirs(IMAGES, exist_ok=True)
        argv = argv[:i] + argv[i + 2:]
    if not os.path.isfile(ASEPRITE):
        sys.exit(f"Aseprite not found: {ASEPRITE} (set the ASEPRITE environment variable)")
    wanted = set(argv)
    sources = sorted(f for f in os.listdir(ART) if f.endswith(".aseprite"))
    if wanted:
        sources = [f for f in sources if f[:-len(".aseprite")] in wanted]
        missing = wanted - {f[:-len(".aseprite")] for f in sources}
        if missing:
            sys.exit(f"no such file in art/: {', '.join(sorted(missing))}")
    owned = read_manifest()
    written = set()
    errors = 0
    with tempfile.TemporaryDirectory() as tmp:
        for f in sources:
            src = os.path.join(ART, f)
            # --all-layers: without it hidden layers are not listed
            layers = [l.strip() for l in ase("--all-layers", "--list-layers", src).splitlines() if l.strip()]
            print(f"{f}:")
            for layer in layers:
                if layer.startswith(("ref", "_")):
                    continue
                if not NAME_RE.match(layer):
                    print(f"  ERROR layer '{layer}': the name must match ^[a-z0-9_]+$")
                    errors += 1
                    continue
                try:
                    print("  " + export_layer(src, layer, tmp, owned, written))
                except RuntimeError as e:
                    print(f"  ERROR {e}")
                    errors += 1
    write_manifest(owned)
    print(f"\n{len(written)} image(s) written to {IMAGES}."
          " Godot imports them when its editor gets the focus."
          " Never run Godot --import: it breaks the Git LFS pointer images' .import files.")
    if errors:
        sys.exit(f"{errors} error(s)")


if __name__ == "__main__":
    main(sys.argv[1:])
