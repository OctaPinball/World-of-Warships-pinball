"""Adds the widget_player entries that start event-triggered widget animations (phase 2).

In mpf-mc a widget animation could be triggered directly by any MPF event:

    widgets:
      gun_1_face:
        - type: image
          animations:
            fade_out_super_screen: [...]

In GMC the animation lives in the widget's AnimationPlayer (import_mpf_animations.gd puts
it there, named after the event), and a widget_player entry starts it:

    widget_player:
      fade_out_super_screen:
        gun_1_face:
          action: animation
          animation: fade_out_super_screen
          slide: hc_super_slide

The list comes from out/animations_import.json (`yaml_wiring`, made by
export_mpf_animations.py). Each entry goes into the yaml file that defined the widget:
under an existing widget_player event, as a new event at the end of widget_player, or in a
new widget_player section (placed before the commented-out migrated blocks).

Dry run by default; --apply writes. Lines are inserted as text, so the rest of each file
(comments, formatting) is untouched. Re-running adds nothing that is already there; a
widget that the event already plays / removes is reported, not changed (a yaml mapping
cannot hold the same widget twice).

    E:\\MPF\\wows\\venv\\mpf\\Scripts\\python.exe tools\\mpf_yaml_import\\add_animation_players.py [--apply]
"""

import json
import os
import re
import sys
from collections import defaultdict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from mpf_yaml import settings                    # noqa: E402
from mpf_yaml.loader import YamlInterface        # noqa: E402

COMMENT = "  # Migrated mpf-mc animation (phase 2): starts the widget's '%s' animation."
TOP_LEVEL = re.compile(r"^(?:[A-Za-z_]|#~)")     # a top-level key or a migrated block


def entry_lines(widget, animation, slide, indent):
    pad = " " * indent
    return ["%s%s:\n" % (pad, widget),
            "%s  action: animation\n" % pad,
            "%s  animation: %s\n" % (pad, animation),
            "%s  slide: %s\n" % (pad, slide)]


def plan_file(path, entries, messages):
    """Returns the new text of one yaml file (or None if nothing changes)."""
    with open(path, encoding="utf-8") as f:
        lines = f.readlines()
    data = YamlInterface().load(path) or {}
    players = data.get("widget_player") or {}

    start = next((i for i, l in enumerate(lines) if l.rstrip() == "widget_player:"), None)
    if start is not None:
        end = next((i for i in range(start + 1, len(lines)) if TOP_LEVEL.match(lines[i])), len(lines))
    by_event = defaultdict(list)
    for e in entries:
        for slide in e["slides"]:
            by_event[e["event"]].append((e["widget"], e["animation"], slide))

    changed = False
    new_sections = []
    for event, items in by_event.items():
        existing = players.get(event)
        existing = existing if isinstance(existing, dict) else {}
        todo = []
        for widget, animation, slide in items:
            have = existing.get(widget)
            if isinstance(have, dict) and have.get("action") == "animation" and have.get("animation") == animation:
                continue   # already wired (an earlier run)
            if widget in existing:
                messages.append("MANUAL %s: widget_player '%s' already has '%s' (%s); add the animation by hand"
                                % (path, event, widget, have))
                continue
            todo.append((widget, animation, slide))
        if not todo:
            continue
        changed = True
        if start is not None and event in players:
            # Under the existing event key: right after its line, with its child indent.
            key_line = next(i for i in range(start + 1, end)
                            if re.match(r"^\s+%s\s*:\s*$" % re.escape(event), lines[i]))
            key_indent = len(lines[key_line]) - len(lines[key_line].lstrip())
            insert = []
            for w, a, s in todo:
                insert += entry_lines(w, a, s, key_indent + 2)
            lines[key_line + 1:key_line + 1] = insert
            end += len(insert)
            messages.append("ADD %s: %d entr%s under existing '%s'" % (path, len(todo), "y" if len(todo) == 1 else "ies", event))
        else:
            block = ["\n", COMMENT % todo[0][1] + "\n", "  %s:\n" % event]
            for w, a, s in todo:
                block += entry_lines(w, a, s, 4)
            if start is not None:
                # At the end of the widget_player section (before trailing blank lines).
                at = end
                while at > start + 1 and lines[at - 1].strip() == "":
                    at -= 1
                lines[at:at] = block
                end += len(block)
                messages.append("ADD %s: new event '%s' in widget_player (%d entr%s)" % (path, event, len(todo), "y" if len(todo) == 1 else "ies"))
            else:
                new_sections += block
                messages.append("ADD %s: new widget_player section, event '%s' (%d entr%s)" % (path, event, len(todo), "y" if len(todo) == 1 else "ies"))
    if new_sections:
        # Before the first commented-out migrated block, else at the end of the file.
        at = next((i for i, l in enumerate(lines) if l.startswith("#~~")), len(lines))
        while at > 0 and lines[at - 1].strip() == "":
            at -= 1
        if lines and not lines[at - 1].endswith("\n"):
            lines[at - 1] += "\n"
        lines[at:at] = ["\n", "widget_player:\n"] + new_sections[1:] + ["\n"]
    return "".join(lines) if changed else None


def main() -> int:
    apply = "--apply" in sys.argv
    with open(os.path.join(settings.OUT_DIR, settings.ANIM_JSON_FILE), encoding="utf-8") as f:
        wiring = json.load(f)["yaml_wiring"]
    per_file = defaultdict(list)
    for w in wiring:
        per_file[w["file"]].append(w)

    messages, errors = [], 0
    for rel_path, entries in sorted(per_file.items()):
        path = os.path.join(settings.PROJECT_ROOT, rel_path)
        text = plan_file(path, entries, messages)
        if text is None:
            continue
        if apply:
            with open(path, "w", encoding="utf-8", newline="") as f:
                f.write(text)
            # Verify with MPF's own loader: every planned entry must now be there.
            data = YamlInterface().load(path) or {}
            for e in entries:
                got = ((data.get("widget_player") or {}).get(e["event"]) or {}).get(e["widget"])
                if not (isinstance(got, dict) and got.get("action") == "animation"):
                    messages.append("ERROR %s: '%s' -> '%s' not found after writing" % (rel_path, e["event"], e["widget"]))
                    errors += 1
    for m in messages:
        print(m)
    print("%s. %d message(s), %d error(s)." % ("Applied" if apply else "Dry run (use --apply to write)", len(messages), errors))
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
