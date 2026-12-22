"""Squeeze the z_index values of the design scenes into each slide's 0..99 band.

The rule itself (groups, 0 stays 0, 10 apart around 50, 5 apart above 9 levels) lives
in mpf_yaml/z_levels.py, shared with the yaml export. This script only applies it to
the existing res://design scenes:

    E:\\MPF\\wows\\venv\\mpf\\Scripts\\python.exe tools\\mpf_yaml_import\\normalize_z.py           (dry run)
    E:\\MPF\\wows\\venv\\mpf\\Scripts\\python.exe tools\\mpf_yaml_import\\normalize_z.py --apply   (write)

How the groups are found
------------------------
* Every design scene is a group of its own: a slide scene with all of its widgets, or
  a shared widget scene (design/shared).
* The current yaml (widget_player + shows) says which slide each widget is played on.
  A widget played on a slide outside its own scene joins that slide's group, so its z
  keeps its place against that slide too. Slides that share a widget end up in one group.

Only `z_index = N` lines inside [node] sections change; a value that becomes 0 is
removed, because Godot does not write the default. Nothing else in the file is touched.
After writing, run the generator again (the _generated scenes are rebuilt from design).
"""

import argparse
import os
import re
import sys
from collections import defaultdict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from mpf_yaml import settings                                  # noqa: E402
from mpf_yaml.collect import collect, existing_scenes          # noqa: E402
from mpf_yaml.loader import load_all                           # noqa: E402
from mpf_yaml.z_levels import BAND, Groups, level_map          # noqa: E402

_NODE_RE = re.compile(r'^\[node name="([^"]+)"(?: type="[^"]*")?(?: parent="([^"]*)")?')
_Z_RE = re.compile(r"^z_index = (-?\d+)\s*$")


class Scene:
    """The z lines of one .tscn file, read with a tiny text parser."""

    def __init__(self, rel_path: str, full_path: str):
        self.rel_path = rel_path
        self.full_path = full_path
        with open(full_path, encoding="utf-8", newline="") as fh:
            self.lines = fh.read().splitlines(keepends=True)
        self.z_lines = []      # (line index, node path, z)
        node_z = {}            # node path -> its own z (only nodes that set one)
        current = None
        for index, line in enumerate(self.lines):
            m = _NODE_RE.match(line)
            if m:
                name, parent = m.group(1), m.group(2)
                # Node path relative to the root: the root is ".", "." children are "name".
                if parent is None:
                    current = "."
                elif parent == ".":
                    current = name
                else:
                    current = parent + "/" + name
                continue
            if line.startswith("["):
                current = None        # [connection], [editable], [sub_resource] ...
                continue
            z = _Z_RE.match(line.rstrip("\r\n"))
            if z and current is not None:
                self.z_lines.append((index, current, int(z.group(1))))
                node_z[current] = int(z.group(1))

        # The mapping works on a node's own value. That equals the effective z only if
        # no ancestor sets a z too; refuse instead of guessing when that is not so.
        self.nested = []
        for path in node_z:
            ancestor = path
            while "/" in ancestor:
                ancestor = ancestor.rsplit("/", 1)[0]
                if node_z.get(ancestor):
                    self.nested.append("%s (inside %s)" % (path, ancestor))
            if path != "." and node_z.get("."):
                self.nested.append("%s (inside the root)" % path)

    def values(self) -> set:
        return {z for _, _, z in self.z_lines}

    def apply(self, mapping: dict) -> int:
        """Rewrite the z lines with `mapping`; returns the number of changed lines."""
        changed = 0
        for index, _, z in reversed(self.z_lines):   # reversed: deleting keeps indexes valid
            new = mapping[z]
            if new == z:
                continue
            changed += 1
            if new == 0:
                del self.lines[index]
            else:
                ending = self.lines[index][len(self.lines[index].rstrip("\r\n")):]
                self.lines[index] = "z_index = %d%s" % (new, ending)
        with open(self.full_path, "w", encoding="utf-8", newline="") as fh:
            fh.write("".join(self.lines))
        return changed


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--apply", action="store_true", help="write the changes (default: dry run)")
    args = parser.parse_args()
    root = settings.PROJECT_ROOT

    existing = existing_scenes(root)
    scene_paths = set(existing["design_slides"].values()) | set(existing["design_widgets"].values())
    scenes = {p: Scene(p, os.path.join(root, p)) for p in sorted(scene_paths)}

    problems = ["%s: z on nested nodes: %s" % (p, ", ".join(s.nested)) for p, s in scenes.items() if s.nested]
    if problems:
        print("Refusing: the per-node mapping needs flat z values.\n  " + "\n  ".join(problems))
        return 1

    # --- groups ---------------------------------------------------------------
    # Group members are names: "scene:<path>" for a design scene, "slide:<name>" for a
    # slide a widget is played on (a design slide resolves to its scene, a hand-made
    # slide stays a name: it has no z of its own but still ties its widgets together).
    groups = Groups()
    for path in scenes:
        groups.add("scene:" + path)

    def slide_member(slide: str) -> str:
        path = existing["design_slides"].get(slide)
        return "scene:" + path if path else "slide:" + slide

    placements = collect(load_all(root)).placements
    joins = []
    for widget, slides in sorted(placements.items()):
        home = existing["design_widgets"].get(widget)
        if not home:
            continue                       # not a design widget (hand-made or unknown)
        for slide in sorted(slides):
            target = slide_member(slide)
            if target != "scene:" + home:
                groups.join("scene:" + home, target)
                joins.append("%s (%s) -> slide %s" % (widget, home, slide))

    # --- mappings ---------------------------------------------------------------
    plan = []   # (group scenes, mapping)
    for members in groups.groups():
        paths = [m[len("scene:"):] for m in members if m.startswith("scene:")]
        values = set()
        for p in paths:
            values |= scenes[p].values()
        try:
            mapping = level_map(values)
        except ValueError as err:
            print("ERROR: group %s: %s" % (", ".join(members), err))
            return 1
        plan.append((members, paths, mapping))

    # --- report -----------------------------------------------------------------
    print("Design scenes: %d, groups: %d, band: 0..%d" % (len(scenes), len(plan), BAND - 1))
    print("\nWidgets played on a slide outside their own scene (these join groups):")
    for line in joins or ["(none)"]:
        print("  " + line)
    total = 0
    print("\nGroups with z values (old -> new):")
    for members, paths, mapping in plan:
        pairs = [(o, n) for o, n in sorted(mapping.items()) if o != 0]
        if not pairs:
            continue
        lines = sum(1 for p in paths for _, _, z in scenes[p].z_lines if mapping[z] != z)
        total += lines
        print("  %s" % " + ".join(os.path.basename(p) for p in paths)
              + ("  [+ %s]" % ", ".join(m for m in members if m.startswith("slide:")) if any(m.startswith("slide:") for m in members) else ""))
        print("      " + "  ".join("%d->%d" % pair for pair in pairs) + "   (%d line(s))" % lines)

    if not args.apply:
        print("\nDry run: %d z line(s) would change. Run with --apply to write." % total)
        return 0

    changed = 0
    for members, paths, mapping in plan:
        for p in paths:
            if any(mapping[z] != z for _, _, z in scenes[p].z_lines):
                changed += scenes[p].apply(mapping)
    print("\nWritten: %d z line(s) changed. Now run the generator." % changed)
    return 0


if __name__ == "__main__":
    sys.exit(main())
