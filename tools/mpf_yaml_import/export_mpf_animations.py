"""MPF yaml animations -> JSON for the Godot animation importer (migration phase 2).

    E:\\MPF\\wows\\venv\\mpf\\Scripts\\python.exe tools\\mpf_yaml_import\\export_mpf_animations.py

Reads the `animations:` blocks of every slide / widget element, including the migrated
(commented out, `#~ `) slides: / widgets: blocks, and writes
    tools/mpf_yaml_import/out/animations_import.json   <- addons/mpf_design_tools/import_mpf_animations.gd
    tools/mpf_yaml_import/out/animations_report.txt    <- read this first

Every element is identified by the same "source" string the static import put into the
design scene node's `metadata/mpf_source` ("<yaml file>: <slide or widget> #<n>"), so the
Godot importer finds the node even if it was renamed or moved by hand.

For each animation that an MPF event (not a magic trigger) starts, the JSON also lists the
widget_player entry it needs (`yaml_wiring`); tools/mpf_yaml_import/add_animation_players.py
writes those into the yaml.

It never changes the yaml or any Godot file. Exit code 1 if there are errors.
"""

import json
import os
import sys
from collections import defaultdict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from mpf_yaml import settings                         # noqa: E402
from mpf_yaml.animations import element_animations    # noqa: E402
from mpf_yaml.collect import collect                  # noqa: E402
from mpf_yaml.convert import Converter                # noqa: E402
from mpf_yaml.images import ImageIndex                # noqa: E402
from mpf_yaml.loader import load_all                  # noqa: E402
from mpf_yaml.report import Report                    # noqa: E402


def slide_transitions(files, c, report) -> list:
    """slide_player / show step `transition:` -> [{"slide", "duration", "source"}] (fade only)."""
    from mpf.core.utility_functions import Util
    found = {}   # slide -> entry

    def take(slide, entry, where):
        if not isinstance(entry, dict) or not isinstance(entry.get("transition"), dict):
            return
        t = entry["transition"]
        kind = str(t.get("type", "")).strip()
        if kind != "fade":
            report.warn("slide transition type not supported (only fade)", "%s: %s %s" % (where, slide, kind))
            return
        duration = Util.string_to_secs(t.get("duration", "1s"))
        if slide in found and found[slide]["duration"] != duration:
            report.warn("slide played with different fade durations (the first is used)",
                        "%s: %s %.2fs vs %.2fs" % (where, slide, duration, found[slide]["duration"]))
            return
        found.setdefault(slide, {"slide": slide, "duration": duration, "source": where})

    for f in files:
        if f.kind == "show":
            for index, step in enumerate(f.data if isinstance(f.data, list) else []):
                slides = step.get("slides") if isinstance(step, dict) else None
                if isinstance(slides, dict):
                    for slide, entry in slides.items():
                        take(str(slide), entry, "%s step %d" % (f.path, index + 1))
            continue
        for event, block in ((f.data or {}).get("slide_player") or {}).items():
            if isinstance(block, dict):
                for slide, entry in block.items():
                    take(str(slide), entry, "%s slide_player '%s'" % (f.path, event))
    return sorted(found.values(), key=lambda e: e["slide"])


def run(root=settings.PROJECT_ROOT) -> dict:
    report = Report()
    files = load_all(root, include_migrated=True)
    c = collect(files)
    # The static converter gives each element's size (image frame / rectangle); its own
    # messages were already reported by the static export, so they go to a scratch report.
    converter = Converter(ImageIndex(root), c.player_vars | settings.BUILTIN_PLAYER_VARS, Report())

    elements = []
    per_owner = defaultdict(lambda: defaultdict(list))   # (kind, owner) -> anim name -> [source]
    for kind, store in (("slide", c.slides), ("widget", c.widgets)):
        for name, definition in sorted(store.items()):
            if kind == "widget" and name in settings.HAND_MADE_WIDGETS:
                continue   # replaced by hand-made design, nothing to import
            for index, element in enumerate(definition.elements):
                if not isinstance(element, dict) or not element.get("animations"):
                    continue
                where = "%s: %s #%d" % (definition.source, name, index + 1)
                node = converter.convert(element, where)
                if node is None:
                    report.error("element not convertible", where)
                    continue
                result = element_animations(element, node, where, report)
                if not result["animations"] and not result["bindings"]:
                    continue
                result.update({"source": where, "owner_kind": kind, "owner": name,
                               "type": element.get("type")})
                elements.append(result)
                for a in result["animations"]:
                    per_owner[(kind, name)][a["name"]].append((where, a))

    # One AnimationPlayer per slide / widget plays ONE animation at a time, so every element
    # of an owner that shares a trigger ends up in the same Animation. Mixed loop settings or
    # different loop lengths in one Animation cannot be reproduced exactly.
    for (kind, owner), anims in sorted(per_owner.items()):
        for anim_name, items in sorted(anims.items()):
            loops = {a["loop"] for _, a in items}
            lengths = {a["length"] for _, a in items}
            if len(loops) > 1 or (True in loops and len(lengths) > 1):
                report.warn("elements of one animation loop differently (merged: longest length, loops if any loops)",
                            "%s %s '%s': %s" % (kind, owner, anim_name,
                                                "; ".join("%s loop=%s %.2fs" % (w, a["loop"], a["length"]) for w, a in items)))

    # widget_player entries for event-started widget animations.
    wiring = []
    for (kind, owner), anims in sorted(per_owner.items()):
        for anim_name, items in sorted(anims.items()):
            if not items[0][1]["event"]:
                continue
            if kind != "widget":
                report.error("event animation on slide content (not wired)", "%s '%s'" % (owner, anim_name))
                continue
            slides = sorted(c.placements.get(owner, {}))
            if not slides:
                manual = settings.MANUAL_WIDGET_SLIDES.get(owner)
                slides = [manual] if manual else []
            if not slides:
                report.error("event animation on a widget without a slide (not wired)", "%s '%s'" % (owner, anim_name))
                continue
            wiring.append({"event": items[0][1]["trigger"], "widget": owner, "animation": anim_name,
                           "slides": slides, "file": c.widgets[owner].source})

    # mpf-mc slide transitions. GMC has none (slide_player `transition:` is ignored), but it
    # keeps the outgoing current slide until the incoming slide's `created` animation ends
    # (MPFDisplay._update_stack), so a fade-in `created` animation is a cross-fade.
    transitions = slide_transitions(files, c, report)

    report.stats["elements with animations"] = len(elements)
    report.stats["slide fade-in transitions"] = len(transitions)
    report.stats["owners (slides/widgets) with animations"] = len(per_owner)
    report.stats["widget_player entries to add"] = sum(len(w["slides"]) for w in wiring)
    return {"format": 1, "elements": elements, "yaml_wiring": wiring,
            "slide_transitions": transitions, "report": report.as_dict(),
            "_report": report}


def main() -> int:
    data = run()
    report = data.pop("_report")
    os.makedirs(settings.OUT_DIR, exist_ok=True)
    with open(os.path.join(settings.OUT_DIR, settings.ANIM_JSON_FILE), "w", encoding="utf-8") as f:
        json.dump(data, f, indent=1, ensure_ascii=False)
    text = report.text().replace("MPF yaml -> design scene export report",
                                 "MPF yaml -> animation export report")
    with open(os.path.join(settings.OUT_DIR, settings.ANIM_REPORT_FILE), "w", encoding="utf-8") as f:
        f.write(text)
    print(text)
    return 1 if report.errors else 0


if __name__ == "__main__":
    sys.exit(main())
