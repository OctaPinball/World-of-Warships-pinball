"""Gives the design scene widgets the frame rate their yaml image element asked for.

Decision 2026-12-22 (replacing "always 10 FPS"): where an image element in the yaml has an
`fps:` other than 10, that rate is used. The shows were timed for it, e.g. the mode end
transition `end_mode_2_completed_transition` has 27 frames at fps 20 = 1.35 s, and
sh_mode_2_completed removes it after exactly 1.35 s; at 10 FPS it was cut off halfway.

The generator reads the rate from the widget node's metadata `anim_fps`
(addons/mpf_design_tools/mpf_scene_generator.gd, FRAME ANIMATIONS), so this script sets
`metadata/anim_fps = <fps>` on the widget nodes in design/*.tscn (a widget that is a direct
child of a slide, or the root of design/shared/<widget>.tscn). It reads the yaml with MPF's
loader, including the commented-out migrated blocks. Text edit, the rest of each file stays.
Dry run by default; --apply writes. Re-running changes nothing.

    E:\\MPF\\wows\\venv\\mpf\\Scripts\\python.exe tools\\mpf_yaml_import\\apply_yaml_fps.py [--apply]
"""

import glob
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from mpf_yaml import settings              # noqa: E402
from mpf_yaml.loader import load_all       # noqa: E402

NODE_RE = re.compile(r'^\[node name="([^"]+)"(?: type="[^"]*")?(?: parent="([^"]*)")?')


def yaml_fps() -> dict:
    """widget name -> fps, for widgets whose image elements ask for something else than 10."""
    result, problems = {}, []
    for f in load_all(include_migrated=True):
        if f.kind != "config" or not isinstance(f.data, dict):
            continue
        for section in ("widgets", "slides"):
            for name, elements in (f.data.get(section) or {}).items():
                elements = elements if isinstance(elements, list) else [elements]
                rates = {float(e["fps"]) for e in elements
                         if isinstance(e, dict) and e.get("type") == "image" and e.get("fps") is not None}
                rates.discard(float(settings.FRAME_FPS))
                if not rates:
                    continue
                if section == "slides":
                    problems.append("slide %s (%s): fps %s on slide content is not supported" % (name, f.path, sorted(rates)))
                elif len(rates) > 1:
                    problems.append("widget %s: several fps %s, the highest is used" % (name, sorted(rates)))
                if section == "widgets":
                    result[str(name)] = max(rates)
    return result, problems


def set_meta(lines, header_index, value) -> bool:
    """Sets metadata/anim_fps in the node section starting at header_index. True if changed."""
    end = header_index + 1
    while end < len(lines) and not lines[end].startswith("["):
        end += 1
    text = "metadata/anim_fps = %s\n" % (repr(float(value)))
    for i in range(header_index + 1, end):
        if lines[i].startswith("metadata/anim_fps = "):
            if lines[i] == text:
                return False
            lines[i] = text
            return True
    at = end
    while at > header_index + 1 and lines[at - 1].strip() == "":
        at -= 1
    lines.insert(at, text)
    return True


def main() -> int:
    apply = "--apply" in sys.argv
    wanted, problems = yaml_fps()
    found = set()
    for path in sorted(glob.glob(os.path.join(settings.PROJECT_ROOT, settings.DESIGN_DIR, "**", "*.tscn"), recursive=True)):
        with open(path, encoding="utf-8") as f:
            lines = f.readlines()
        shared_name = os.path.splitext(os.path.basename(path))[0] if os.sep + "shared" + os.sep in path else None
        changed = []
        for i, line in enumerate(lines):
            m = NODE_RE.match(line)
            if not m:
                continue
            name, parent = m.group(1), m.group(2)
            is_widget = parent == "." or (parent is None and name == shared_name)
            if is_widget and name in wanted:
                found.add(name)
                if set_meta(lines, i, wanted[name]):
                    changed.append("%s=%g" % (name, wanted[name]))
        if changed:
            rel = os.path.relpath(path, settings.PROJECT_ROOT)
            print("%s %s: %s" % ("SET" if apply else "WOULD SET", rel, ", ".join(changed)))
            if apply:
                with open(path, "w", encoding="utf-8", newline="") as f:
                    f.writelines(lines)
    for name in sorted(set(wanted) - found):
        problems.append("widget %s (fps %g): no widget node in design/" % (name, wanted[name]))
    for p in problems:
        print("NOTE", p)
    print("%s. %d widget(s) with a yaml fps." % ("Applied" if apply else "Dry run (use --apply to write)", len(wanted)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
