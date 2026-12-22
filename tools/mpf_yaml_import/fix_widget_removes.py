"""Give every slide-less widget `remove` the slide its widget lives on.

Why: GMC handles a widget_player entry without `slide:` on the CURRENT (top) slide only
(MPFDisplay.process_widget -> get_slide(null) returns _current_slide). A widget sitting
on a lower slide is then not found and stays on screen. The yaml was written for
mpf-mc and has 225 such removes. Decision 2026-12-22: add the slide explicitly.

    E:\\MPF\\wows\\venv\\mpf\\Scripts\\python.exe tools\\mpf_yaml_import\\fix_widget_removes.py           (dry run)
    E:\\MPF\\wows\\venv\\mpf\\Scripts\\python.exe tools\\mpf_yaml_import\\fix_widget_removes.py --apply   (write)

Where it looks: `widget_player:` in config/mode yaml and the `widgets:` of show steps.
Which slide, first match wins:
  1. the widget is played (with slide:) on exactly one slide anywhere in the yaml;
  2. ... on exactly one slide within the same file;
  3. the event context: the slides used by the other entries of the same event, where
     `event` and `event{condition}` count as one event (e.g. check_capturing_letter
     removes the letters, its conditional variants play them on capturing_slide);
  4. the widget is never played with a slide, but lives in exactly one design slide
     scene (e.g. mb1_offline in hc_super_slide).
Anything else is listed as "manual" and left unchanged.

Text edit: one `slide: <name>` line is inserted right after the `action: remove` line,
with the same indentation. Every written file is parsed again with MPF's loader; the
data must equal the original plus exactly those slide keys, otherwise the original text
is restored.
"""

import argparse
import copy
import os
import re
import sys
from collections import defaultdict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from mpf_yaml import settings                          # noqa: E402
from mpf_yaml.collect import collect, existing_scenes  # noqa: E402
from mpf_yaml.loader import YamlInterface, load_all    # noqa: E402

_ACTION_REMOVE = re.compile(r"^(\s+)action:\s*remove\s*$")


def base_event(event: str) -> str:
    """'check_letter{a == 1}' -> 'check_letter' (MPF conditional event)."""
    return str(event).split("{", 1)[0].strip()


def is_slideless_remove(ws) -> bool:
    return isinstance(ws, dict) and ws.get("action") == "remove" and not ws.get("slide") and not ws.get("target")


# --- Finding the entries in the parsed data ------------------------------------

def entries_of(f):
    """Yields (location, widget, settings dict, sibling entries) for one SourceFile.

    location: ("event", event key) for widget_player, ("step", index) for a show step.
    siblings: [(widget, settings)] of the same event / step, the entry itself included.
    """
    if f.kind == "show":
        for index, step in enumerate(f.data if isinstance(f.data, list) else []):
            widgets = step.get("widgets") if isinstance(step, dict) else None
            if isinstance(widgets, dict):
                items = list(widgets.items())
                for w, ws in items:
                    yield ("step", index), str(w), ws, items
        return
    for event, block in ((f.data or {}).get("widget_player") or {}).items():
        if isinstance(block, dict):
            items = list(block.items())
            for w, ws in items:
                yield ("event", str(event)), str(w), ws, items


# --- Text side: locate the `action: remove` line of an entry -------------------

def _indent(line: str) -> int:
    return len(line) - len(line.lstrip(" "))


def _key(line: str):
    """The mapping key of a block-style yaml line, or None. Braces may contain ':'."""
    text = line.strip()
    if not text or text.startswith("#") or text.startswith("- "):
        return None
    depth, quote = 0, None
    for i, ch in enumerate(text):
        if quote:
            if ch == quote:
                quote = None
        elif ch in "\"'":
            quote = ch
        elif ch == "{":
            depth += 1
        elif ch == "}":
            depth -= 1
        elif ch == ":" and depth == 0 and (i + 1 == len(text) or text[i + 1] == " "):
            key = text[:i].strip()
            if len(key) >= 2 and key[0] == key[-1] and key[0] in "\"'":
                key = key[1:-1]
            return key
    return None


def _children(lines, start, end):
    """Direct child keys of the block lines[start:end]: [(key, line index, block end)]."""
    result, child_indent = [], None
    for i in range(start, end):
        line = lines[i]
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        ind = _indent(line)
        if child_indent is None:
            child_indent = ind
        if ind == child_indent:
            k = _key(line)
            if k is not None:
                result.append([k, i, end])
        elif ind < child_indent:
            break
    for n in range(len(result) - 1):
        result[n][2] = result[n + 1][1]
    if result:
        # the last child ends where the indentation drops below child_indent
        last = result[-1]
        for i in range(last[1] + 1, end):
            if lines[i].strip() and not lines[i].lstrip().startswith("#") and _indent(lines[i]) < child_indent:
                last[2] = i
                break
    return [tuple(r) for r in result]


def _top_section(lines, name):
    for i, line in enumerate(lines):
        if line.startswith(name + ":"):
            end = len(lines)
            for j in range(i + 1, len(lines)):
                if lines[j].strip() and not lines[j].startswith((" ", "#")):
                    end = j
                    break
            return i + 1, end
    return None


def _show_steps(lines):
    """[(start, end)] of the root list items of a show file ('- time: ...')."""
    starts = [i for i, line in enumerate(lines) if line.startswith("- ")]
    return [(s, starts[n + 1] if n + 1 < len(starts) else len(lines)) for n, s in enumerate(starts)]


def find_remove_line(lines, location, widget):
    """Line index of the entry's `action: remove`, or None if not found as expected."""
    if location[0] == "event":
        section = _top_section(lines, "widget_player")
        if not section:
            return None
        events = [c for c in _children(lines, *section) if c[0] == location[1]]
        if len(events) != 1:
            return None
        block = (events[0][1] + 1, events[0][2])
    else:
        steps = _show_steps(lines)
        if location[1] >= len(steps):
            return None
        s, e = steps[location[1]]
        # the step's keys: the "- time:" line itself plus its continuation lines
        widgets_line = None
        for i in range(s, e):
            stripped = lines[i][2:] if i == s else lines[i]
            if _key(stripped) == "widgets" and stripped.strip() == "widgets:":
                widgets_line = i
                break
        if widgets_line is None:
            return None
        block = (widgets_line + 1, e)
    entries = [c for c in _children(lines, *block) if c[0] == widget]
    if len(entries) != 1:
        return None
    _, key_line, entry_end = entries[0]
    hits = [i for i in range(key_line + 1, entry_end) if _ACTION_REMOVE.match(lines[i].rstrip("\r\n"))]
    return hits[0] if len(hits) == 1 else None


# --- Main ------------------------------------------------------------------------

def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--apply", action="store_true", help="write the changes (default: dry run)")
    args = parser.parse_args()
    root = settings.PROJECT_ROOT

    files = load_all(root)
    c = collect(files)
    existing = existing_scenes(root)
    design_slide_names = set(existing["design_slides"])

    # widget -> slides it is played on, overall and per file
    overall = {w: set(slides) for w, slides in c.placements.items()}
    per_file = defaultdict(lambda: defaultdict(set))
    for w, slides in c.placements.items():
        for slide, wheres in slides.items():
            for where in wheres:
                per_file[where.split(" ")[0]][w].add(slide)

    # event context: base event -> slides of all entries of that event (plays with a
    # slide, and the single slide of each sibling widget)
    def unique(s):
        return next(iter(s)) if len(s) == 1 else None

    event_slides = defaultdict(set)
    for f in files:
        for location, w, ws, _ in entries_of(f):
            if location[0] != "event":
                continue
            key = (f.path, base_event(location[1]))
            if isinstance(ws, dict) and ws.get("slide"):
                event_slides[key].add(str(ws["slide"]))
            elif unique(overall.get(w, set())):
                event_slides[key].add(unique(overall[w]))

    plan = defaultdict(list)       # path -> [(location, widget, slide, rule)]
    manual = []
    for f in files:
        for location, w, ws, _ in entries_of(f):
            if not is_slideless_remove(ws):
                continue
            slide, rule = unique(overall.get(w, set())), "played on one slide"
            if not slide:
                slide, rule = unique(per_file[f.path].get(w, set())), "one slide in this file"
            if not slide and location[0] == "event":
                context = event_slides[(f.path, base_event(location[1]))] & overall.get(w, set())
                slide, rule = unique(context), "event context"
            if not slide and not overall.get(w):
                home = existing["design_widgets"].get(w, "")
                name = os.path.splitext(os.path.basename(home))[0]
                slide, rule = (name, "home design scene") if name in design_slide_names else (None, "")
            if slide:
                plan[f.path].append((location, w, slide, rule))
            else:
                manual.append("%s: %s %s -> candidates %s" % (f.path, location, w, sorted(overall.get(w, set()))))

    # --- report ------------------------------------------------------------------
    rules = defaultdict(int)
    for items in plan.values():
        for *_, rule in items:
            rules[rule] += 1
    total = sum(len(v) for v in plan.values())
    print("slide-less removes to fix: %d in %d file(s)" % (total, len(plan)))
    for rule, n in sorted(rules.items(), key=lambda x: -x[1]):
        print("  %-24s %d" % (rule, n))
    for path, items in sorted(plan.items()):
        print("\n%s" % path)
        for location, w, slide, rule in items:
            if rule != "played on one slide":
                print("    %s %s -> %s   (%s)" % (location[1] if location[0] == "event" else "step %d" % (location[1] + 1), w, slide, rule))
        print("    (%d entries)" % len(items))
    print("\nmanual (left unchanged): %d" % len(manual))
    for line in manual:
        print("  " + line)
    if c.no_slide_refs:
        print("\nnote: widgets ADDED without slide: (they land on the current slide): %d" % len(c.no_slide_refs))
        for w, wheres in sorted(c.no_slide_refs.items()):
            print("  %s: %s" % (w, wheres[0]))

    # --- write -------------------------------------------------------------------
    yaml = YamlInterface()
    failed = 0
    for path, items in sorted(plan.items()):
        full = os.path.join(root, path)
        with open(full, encoding="utf-8", newline="") as fh:
            original_text = fh.read()
        lines = original_text.splitlines(keepends=True)
        inserts = []
        for location, w, slide, _ in items:
            index = find_remove_line(lines, location, w)
            if index is None:
                print("ERROR %s: could not find the text of %s %s" % (path, location, w))
                failed += 1
                continue
            inserts.append((index, slide))
        if not args.apply or not inserts:
            continue
        for index, slide in sorted(inserts, reverse=True):
            line = lines[index]
            ending = line[len(line.rstrip("\r\n")):] or "\n"
            indent = _ACTION_REMOVE.match(line.rstrip("\r\n")).group(1)
            lines.insert(index + 1, "%sslide: %s%s" % (indent, slide, ending))
        with open(full, "w", encoding="utf-8", newline="") as fh:
            fh.write("".join(lines))

        # Verify: parsed data == original data + exactly the planned slide keys.
        before = next(f for f in files if f.path == path).data
        expected = copy.deepcopy(before)
        for location, w, slide, _ in items:
            if location[0] == "event":
                expected["widget_player"][location[1]][w]["slide"] = slide
            else:
                expected[location[1]]["widgets"][w]["slide"] = slide
        if yaml.load(full) != expected:
            with open(full, "w", encoding="utf-8", newline="") as fh:
                fh.write(original_text)
            print("ERROR %s: the result did not parse to the expected data, original restored" % path)
            failed += 1

    if args.apply:
        print("\nWritten. %d error(s)." % failed)
    else:
        print("\nDry run (%d text lookup error(s)). Run with --apply to write." % failed)
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
