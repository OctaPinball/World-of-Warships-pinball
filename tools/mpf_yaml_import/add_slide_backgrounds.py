"""Give every migrated slide design scene the opaque black background mpf-mc gave it.

Why: in mpf-mc a slide's `background_color` defaulted to 000000ff (opaque black), so a
slide always hid the slides below it. None of our yaml slides set background_color, so
they were all black-backed. GMC has no such default (every slide of the stack is drawn,
transparency works), so the migrated slides need a real background node to look the
same. Decision 2026-12-22: transparency stays possible, the migrated slides get a
black background by default; delete the node where a slide should be see-through.

    E:\\MPF\\wows\\venv\\mpf\\Scripts\\python.exe tools\\mpf_yaml_import\\add_slide_backgrounds.py           (dry run)
    E:\\MPF\\wows\\venv\\mpf\\Scripts\\python.exe tools\\mpf_yaml_import\\add_slide_backgrounds.py --apply   (write)

Which scenes: res://design/*.tscn whose root is an MPFSlide carrying the importer's
`metadata/mpf_source` (= came from the yaml). Hand-made design scenes (attract,
score_single...) have no such metadata and are left alone. A scene whose root already
has a direct child called "background" is skipped, so running it twice is harmless.

The node is inserted as the FIRST child of the root (bottom of the slide), z 0, full
128x32, mouse_filter ignore. Only text is inserted; nothing else in the file changes.
The yaml importer (addons/mpf_design_tools/mpf_yaml_importer.gd) adds the same node to
slides it creates from now on.
"""

import argparse
import glob
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from mpf_yaml import settings          # noqa: E402

MPF_SLIDE_SCRIPT = "res://addons/mpf-gmc/classes/mpf_slide.gd"
BACKGROUND_NAME = "background"
BACKGROUND_NODE = (
    '[node name="%s" type="ColorRect" parent="."]\n'
    "layout_mode = 0\n"
    "offset_right = %d.0\n"
    "offset_bottom = %d.0\n"
    "mouse_filter = 2\n"
    "color = Color(0, 0, 0, 1)\n"
    "\n"
) % (BACKGROUND_NAME, settings.W, settings.H)

_EXT_RE = re.compile(r'^\[ext_resource [^\]]*path="([^"]+)"[^\]]*id="([^"]+)"')
_NODE_RE = re.compile(r'^\[node name="([^"]+)"(?: type="[^"]*")?(?: parent="([^"]*)")?')


def plan_for(path: str):
    """Returns (status, insert line index or None) for one design scene."""
    with open(path, encoding="utf-8", newline="") as fh:
        lines = fh.read().splitlines(keepends=True)
    slide_ids = set()
    root_index = None
    root_script = None
    root_has_source = False
    children = set()
    current = None
    for index, line in enumerate(lines):
        m = _EXT_RE.match(line)
        if m and m.group(1) == MPF_SLIDE_SCRIPT:
            slide_ids.add(m.group(2))
            continue
        m = _NODE_RE.match(line)
        if m:
            name, parent = m.group(1), m.group(2)
            current = "root" if parent is None else "other"
            if parent is None:
                root_index = index
            elif parent == ".":
                children.add(name)
            continue
        if line.startswith("["):
            current = None
            continue
        if current == "root":
            if line.startswith("script = ExtResource("):
                root_script = line.split('"')[1]
            elif line.startswith("metadata/mpf_source = "):
                root_has_source = True

    if root_index is None or root_script not in slide_ids:
        return "not a slide", None, lines
    if not root_has_source:
        return "hand-made (no mpf_source)", None, lines
    if BACKGROUND_NAME in children:
        return "already has a background", None, lines
    # Insert after the root's section: the first blank line after its header.
    for index in range(root_index + 1, len(lines)):
        if lines[index].strip() == "":
            return "add", index + 1, lines
    return "add", len(lines), lines   # root is the only node and the file has no blank line


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--apply", action="store_true", help="write the changes (default: dry run)")
    args = parser.parse_args()

    design = os.path.join(settings.PROJECT_ROOT, settings.DESIGN_DIR)
    by_status = {}
    for path in sorted(glob.glob(os.path.join(design, "*.tscn"))):   # not design/shared: widgets
        status, insert_at, lines = plan_for(path)
        by_status.setdefault(status, []).append(os.path.basename(path))
        if status == "add" and args.apply:
            if insert_at == len(lines) and lines and not lines[-1].endswith("\n"):
                lines[-1] += "\n"
            lines.insert(insert_at, BACKGROUND_NODE)
            with open(path, "w", encoding="utf-8", newline="") as fh:
                fh.write("".join(lines))

    for status, names in sorted(by_status.items()):
        print("%s: %d" % (status, len(names)))
        if status != "add":
            print("    " + ", ".join(names))
    added = len(by_status.get("add", []))
    print(("Written: %d background(s) added. Now run the generator." if args.apply
           else "Dry run: %d background(s) would be added. Run with --apply to write.") % added)
    return 0


if __name__ == "__main__":
    sys.exit(main())
