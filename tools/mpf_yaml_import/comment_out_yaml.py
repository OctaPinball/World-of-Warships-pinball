"""Comments out the migrated slides: / widgets: blocks and moves element expire.

Last step of phase 1 of the yaml -> Godot migration. Run it only after the design
scenes are imported and checked:

    E:\\MPF\\wows\\venv\\mpf\\Scripts\\python.exe tools\\mpf_yaml_import\\comment_out_yaml.py           (dry run)
    E:\\MPF\\wows\\venv\\mpf\\Scripts\\python.exe tools\\mpf_yaml_import\\comment_out_yaml.py --apply   (write)

What it does, as plain text edits (formatting and other comments stay untouched):

1. Every top-level `slides:` / `widgets:` section is commented out line by line with
   the marker "#~ ". Nothing is deleted: the original text stays readable in place, and
   mpf_yaml.loader can read it back (load_all(include_migrated=True)), which phase 2
   needs for the `animations:` blocks.
   A section is only touched if EVERY slide/widget in it exists as a design scene.
2. Element-level `expire:` (always the same on all elements of a widget) is really the
   widget's lifetime. It is added to the widget_player / show entry that adds the widget.

After writing, every changed file is parsed again with MPF's loader and compared with
the original: apart from the removed slides/widgets sections and the added expire keys,
the data must be identical. If not, the original text is restored.
"""

import argparse
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from mpf_yaml import settings                               # noqa: E402
from mpf_yaml.collect import collect, existing_scenes        # noqa: E402
from mpf_yaml.loader import MIGRATED_MARKER, YamlInterface, load_all   # noqa: E402

SECTIONS = ("slides", "widgets")
_TOP_KEY = re.compile(r"^([A-Za-z_][A-Za-z0-9_]*)\s*:")


def section_ranges(lines):
    """(name, first_line, end_line_exclusive) of every top-level slides:/widgets: section.

    A section ends at the next top-level key. Blank and comment lines at its end are
    left outside, they usually belong to whatever follows.
    """
    starts = [(i, m.group(1)) for i, line in enumerate(lines) if (m := _TOP_KEY.match(line))]
    result = []
    for n, (start, name) in enumerate(starts):
        if name not in SECTIONS:
            continue
        end = starts[n + 1][0] if n + 1 < len(starts) else len(lines)
        while end > start + 1 and (not lines[end - 1].strip() or lines[end - 1].lstrip().startswith("#")):
            end -= 1
        result.append((name, start, end))
    return result


def comment_lines(lines, start, end):
    # "#~~" on purpose: it does not start with the "#~ " marker, so it is not un-commented
    # when the loader reads the block back.
    header = "#~~ Migrated to Godot design scenes (res://design). Kept for reference; read back by tools/mpf_yaml_import.\n"
    out = [header]
    for line in lines[start:end]:
        out.append(line if not line.strip() else MIGRATED_MARKER + line)
    return out


def insert_expire(lines, widget, value, event=None, show=False):
    """Adds `expire: value` to the entry that adds `widget`. Returns a message or raises."""
    # Find the block to search in: the widget_player event, or the whole show file.
    if show:
        lo, hi = 0, len(lines)
    else:
        wp = next(i for i, l in enumerate(lines) if re.match(r"^widget_player\s*:", l))
        ev_re = re.compile(r"^(\s+)%s\s*:\s*$" % re.escape(event))
        lo = next(i for i in range(wp + 1, len(lines)) if ev_re.match(lines[i]))
        ev_indent = len(ev_re.match(lines[lo]).group(1))
        hi = lo + 1
        while hi < len(lines) and (not lines[hi].strip() or lines[hi].lstrip().startswith("#")
                                   or len(lines[hi]) - len(lines[hi].lstrip()) > ev_indent):
            hi += 1
    w_re = re.compile(r"^(\s+)%s\s*:\s*$" % re.escape(widget))
    hits = [i for i in range(lo, hi) if w_re.match(lines[i])]
    if len(hits) != 1:
        raise ValueError("expected one '%s:' entry, found %d" % (widget, len(hits)))
    at = hits[0]
    w_indent = len(w_re.match(lines[at]).group(1))
    # Children of the widget entry: the following lines that are indented deeper.
    child = at + 1
    child_indent = None
    while child < len(lines) and lines[child].strip() and len(lines[child]) - len(lines[child].lstrip()) > w_indent:
        if re.match(r"^\s+expire\s*:", lines[child]):
            raise ValueError("'%s' already has an expire" % widget)
        child_indent = child_indent or len(lines[child]) - len(lines[child].lstrip())
        child += 1
    indent = " " * (child_indent or w_indent + 2)
    lines.insert(child, "%sexpire: %s\n" % (indent, value))
    return child


def strip_sections(data):
    return {k: v for k, v in data.items() if k not in SECTIONS} if isinstance(data, dict) else data


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--apply", action="store_true", help="write the changes (default: dry run)")
    args = parser.parse_args()
    root = settings.PROJECT_ROOT

    files = load_all(root)
    c = collect(files)
    existing = existing_scenes(root)
    migrated = set(existing["design_slides"]) | set(existing["design_widgets"])
    # Merged slides (mode_7) live in a design scene with a different name.
    for merged, parts in settings.SLIDE_MERGES.items():
        if merged in migrated:
            migrated.update(parts)

    # Planned text changes per file.
    edits = {}      # path -> list of (kind, details)
    problems = []

    # 1. sections
    by_file = {}
    for d in list(c.slides.values()) + list(c.widgets.values()):
        by_file.setdefault(d.source, set()).add((d.kind, d.name))
    for path, names in sorted(by_file.items()):
        missing = sorted(n for k, n in names if n not in migrated)
        if missing:
            problems.append("%s: not commented, these have no design scene: %s" % (path, ", ".join(missing)))
            continue
        edits.setdefault(path, []).append(("sections", len(names)))

    # 2. expire
    expire_moves = []   # (file, widget, value, event or None, is_show)
    for w, d in c.widgets.items():
        values = {str(e["expire"]) for e in d.elements if isinstance(e, dict) and "expire" in e}
        if not values:
            continue
        for slide, wheres in c.placements.get(w, {}).items():
            for where in wheres:
                m = re.match(r"^(.*?) widget_player '(.*)'$", where)
                if m:
                    expire_moves.append((m.group(1), w, sorted(values)[0], m.group(2), False))
                else:
                    expire_moves.append((where.split(" step ")[0], w, sorted(values)[0], None, True))
    for path, w, value, event, show in expire_moves:
        edits.setdefault(path, []).append(("expire", "%s: %s" % (w, value)))

    # Apply to text, in memory first.
    originals, results = {}, {}
    for path in sorted(edits):
        full = os.path.join(root, path)
        with open(full, encoding="utf-8", newline="") as fh:
            text = fh.read()
        originals[path] = text
        lines = text.splitlines(keepends=True)
        try:
            for p, w, value, event, show in expire_moves:
                if p == path:
                    insert_expire(lines, w, value, event, show)
            if any(k == "sections" for k, _ in edits[path]):
                # From the bottom up, so earlier line numbers stay valid.
                for name, start, end in reversed(section_ranges(lines)):
                    lines[start:end] = comment_lines(lines, start, end)
        except (ValueError, StopIteration) as e:
            problems.append("%s: %s" % (path, e or "block not found"))
            continue
        results[path] = "".join(lines)

    for path in sorted(results):
        print("%s: %s" % (path, "; ".join("%s %s" % (k, v) for k, v in edits[path])))
    for p in problems:
        print("PROBLEM:", p)
    if problems:
        print("Nothing written: fix the problems first.")
        return 1
    if not args.apply:
        print("\nDry run: %d file(s) would change. Run again with --apply to write." % len(results))
        return 0

    # Write, then verify every file with MPF's loader; restore on any difference.
    yaml = YamlInterface()
    failed = False
    for path, new_text in sorted(results.items()):
        full = os.path.join(root, path)
        before = yaml.load(full)
        with open(full, "w", encoding="utf-8", newline="") as fh:
            fh.write(new_text)
        try:
            after = yaml.load(full)
            expected = strip_sections(before)
            for p, w, value, event, show in expire_moves:
                if p != path:
                    continue
                if show:
                    for step in expected:
                        if isinstance(step, dict) and w in (step.get("widgets") or {}):
                            step["widgets"][w]["expire"] = value
                            break
                else:
                    expected["widget_player"][event][w]["expire"] = value
            if strip_sections(after) != expected or (isinstance(after, dict) and any(s in after for s in SECTIONS)):
                raise ValueError("parsed data differs from the expected result")
        except Exception as e:  # noqa: BLE001 - any failure restores the file
            with open(full, "w", encoding="utf-8", newline="") as fh:
                fh.write(originals[path])
            print("RESTORED %s: %s" % (path, e))
            failed = True
    print("Some files were restored, see above." if failed else "%d file(s) written and verified." % len(results))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
