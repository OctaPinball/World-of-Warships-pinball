"""MPF yaml -> JSON description of the design scenes to create.

Step 1 of the yaml -> Godot migration (plan: the Claude Doc linked from CLAUDE.md).

    E:\\MPF\\wows\\venv\\mpf\\Scripts\\python.exe tools\\mpf_yaml_import\\export_mpf_yaml.py

Reads every slides: / widgets: block with MPF's own loader, decides which slide each
widget belongs to, converts every element to Godot values and writes
    tools/mpf_yaml_import/out/design_import.json   <- read by the Godot importer
    tools/mpf_yaml_import/out/report.txt           <- read this before importing

It never changes the yaml or any Godot file. Exit code 1 if there are errors.
"""

import json
import os
import re
import sys
from collections import defaultdict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from mpf_yaml import settings                                   # noqa: E402
from mpf_yaml.collect import collect, existing_scenes           # noqa: E402
from mpf_yaml.convert import Converter                          # noqa: E402
from mpf_yaml.images import ImageIndex                          # noqa: E402
from mpf_yaml.loader import included_config_files, load_all     # noqa: E402
from mpf_yaml.report import Report                              # noqa: E402
from mpf_yaml.z_levels import Groups, level_map                 # noqa: E402

NAME_RE = re.compile(r"^[a-z0-9_]+$")
# Characters Godot does not allow in node names.
_BAD_NODE_CHARS = re.compile(r'[.:@/"%]')


def unique_node_name(hint: str, taken: set) -> str:
    base = _BAD_NODE_CHARS.sub("_", hint).strip() or "Node"
    name, n = base, 2
    while name in taken:
        name = "%s_%d" % (base, n)
        n += 1
    taken.add(name)
    return name


def manual_slide(widget: str):
    for key, slide in settings.MANUAL_WIDGET_SLIDES.items():
        if key == widget or (key.endswith("*") and widget.startswith(key[:-1])):
            return slide
    return None


class Exporter:
    def __init__(self, root=settings.PROJECT_ROOT):
        self.root = root
        self.report = Report()

    def run(self) -> dict:
        r = self.report
        files = load_all(self.root)
        r.stats["yaml files read"] = len(files)
        c = collect(files)
        existing = existing_scenes(self.root)
        self.converter = Converter(ImageIndex(self.root), c.player_vars | settings.BUILTIN_PLAYER_VARS, r)

        r.stats["slides defined"] = len(c.slides)
        r.stats["widgets defined"] = len(c.widgets)
        r.stats["elements defined"] = sum(len(d.elements) for d in list(c.slides.values()) + list(c.widgets.values()))

        for kind, name, first, second in c.duplicates:
            r.error("duplicate definition", "%s '%s' in %s and %s (second one ignored)" % (kind, name, first, second))
        for source, section in c.directives_skipped:
            r.note("MPF directive skipped", "%s: _overwrite in %s:" % (source, section))
        self._check_included(c)

        # --- skip what already exists as a design scene ----------------------
        skipped_widgets = {w for w in c.widgets if w in existing["design_widgets"]}
        skipped_slides = {s for s in c.slides if s in existing["design_slides"]}
        for w in sorted(skipped_widgets):
            r.note("already migrated widget (skipped)", "%s -> %s" % (w, existing["design_widgets"][w]))
        for s in sorted(skipped_slides):
            r.note("already migrated slide (skipped)", "%s -> %s" % (s, existing["design_slides"][s]))

        # --- slide merges: yaml slide name -> design scene name --------------
        slide_target = {s: s for s in c.slides}
        for merged, parts in settings.SLIDE_MERGES.items():
            if merged in existing["design_slides"]:
                continue  # already imported; its yaml parts are commented out by now
            for part in parts:
                if part in slide_target:
                    slide_target[part] = merged
                else:
                    r.error("slide merge", "%s: part '%s' is not defined" % (merged, part))

        design_slides = {}   # design name -> {"sources": [...], "yaml_slides": [...]}
        for s, target in slide_target.items():
            if s in skipped_slides:
                continue
            entry = design_slides.setdefault(target, {"yaml_slides": [], "sources": []})
            entry["yaml_slides"].append(s)
            if c.slides[s].source not in entry["sources"]:
                entry["sources"].append(c.slides[s].source)

        # --- widget -> slide(s) ----------------------------------------------
        widget_slides = {}
        for w in c.widgets:
            if w in skipped_widgets:
                continue
            targets = {slide_target.get(s, s) for s in c.placements.get(w, {})}
            manual = manual_slide(w)
            if manual:
                if targets and targets != {manual}:
                    r.warn("manual slide ignored", "%s: manual '%s' but the config places it on %s" % (w, manual, sorted(targets)))
                elif not targets:
                    targets = {manual}
                    r.note("manual slide assignment", "%s -> %s" % (w, manual))
            if not targets:
                if c.no_slide_refs.get(w):
                    r.error("widget without slide", "%s: added without a slide: key (%s)" % (w, c.no_slide_refs[w][0]))
                elif w in c.referenced_widgets:
                    r.error("widget never added", "%s: only removed, never added (%s)" % (w, c.widgets[w].source))
                else:
                    r.error("widget unused", "%s: never mentioned by widget_player or a show (%s)" % (w, c.widgets[w].source))
                continue
            if c.no_slide_refs.get(w):
                r.note("also added without slide: key", "%s: %s" % (w, c.no_slide_refs[w][0]))
            widget_slides[w] = sorted(targets)

        # --- targets that are not slides we create ---------------------------
        # * an existing design scene (e.g. high_caliber): the importer APPENDS the
        #   missing widgets to it and never touches its existing nodes (decision 2026-12-21)
        # * a hand-made slide (slides/*.tscn): the widget cannot be composed into it, so
        #   it gets its own design scene in design/shared, like a shared widget
        append_to_existing = defaultdict(list)
        standalone = set()
        for w, targets in list(widget_slides.items()):
            for t in targets:
                if t in design_slides:
                    continue
                if t in existing["design_slides"]:
                    append_to_existing[t].append(w)
                elif t in existing["hand_made"]:
                    standalone.add(w)
                    r.note("widget on a hand-made slide (own design scene)", "%s -> %s (%s)" % (w, t, existing["hand_made"][t]))
                else:
                    r.error("widget on unknown slide", "%s -> '%s' is not defined anywhere" % (w, t))

        # --- build the scenes ------------------------------------------------
        shared = sorted(w for w, t in widget_slides.items() if len(t) > 1 or w in standalone)
        scenes = []
        for name in sorted(design_slides):
            scenes.append(self._slide_scene(name, design_slides[name], c, widget_slides, shared))
        shared_scenes = [self._shared_scene(w, c, widget_slides[w]) for w in shared]
        existing_scenes_out = [
            {"name": t, "path": "res://" + existing["design_slides"][t], "mode": "append",
             "widgets": [self._widget(w, c) for w in sorted(ws) if w not in shared],
             "instances": ["res://%s/%s.tscn" % (settings.SHARED_WIDGET_DIR, w) for w in sorted(ws) if w in shared]}
            for t, ws in sorted(append_to_existing.items())
        ]
        for item in existing_scenes_out:
            r.note("widgets appended to an existing design scene",
                   "%s (%s): %d widget(s): %s" % (item["name"], item["path"], len(item["widgets"]),
                                                  ", ".join(w["name"] for w in item["widgets"])))

        self._check_names(scenes, shared_scenes, existing)
        self._normalize_z(scenes, shared_scenes, existing_scenes_out)
        r.stats["design scenes (slides)"] = len(scenes)
        r.stats["design scenes (shared widgets)"] = len(shared_scenes)
        r.stats["widgets for existing design scenes"] = sum(len(i["widgets"]) for i in existing_scenes_out)
        r.stats["generated LabelSettings"] = len(self.converter.fonts)

        return {
            "format": 1,
            "display": [settings.W, settings.H],
            "frame_fps": settings.FRAME_FPS,
            "scenes": scenes,
            "shared_widgets": shared_scenes,
            "existing_scene_widgets": existing_scenes_out,
            "fonts": sorted(self.converter.fonts.values(), key=lambda f: f["path"]),
            "report": r.as_dict(),
        }

    # -- helpers --

    def _check_included(self, c):
        included = included_config_files(self.root)
        per_file = defaultdict(int)
        for d in list(c.slides.values()) + list(c.widgets.values()):
            if d.source.startswith("config/") and d.source not in included:
                per_file[d.source] += 1
        for source, n in sorted(per_file.items()):
            # Imported anyway (decision 2026-12-21); listed so it stays visible.
            self.report.note("defined in a file MPF does not load (imported anyway)",
                             "%s: %d slide/widget definition(s); the file is commented out in config/config.yaml" % (source, n))

    def _elements(self, definition, taken: set, label: str):
        nodes = []
        for index, element in enumerate(definition.elements):
            where = "%s: %s #%d" % (definition.source, label, index + 1)
            if not isinstance(element, dict):
                self.report.error("element", "%s: not a mapping" % where)
                continue
            node = self.converter.convert(element, where)
            if node:
                node["name"] = unique_node_name(node.pop("name_hint"), taken)
                nodes.append(node)
        return nodes

    def _widget(self, w, c) -> dict:
        definition = c.widgets[w]
        elements = self._elements(definition, set(), w)
        result = {"name": w, "source": definition.source, "elements": elements, "meta": {}}

        anims = [e["frame_anim"] for e in elements if "frame_anim" in e]
        if anims:
            if any(a != anims[0] for a in anims):
                self.report.warn("frame animation settings differ inside a widget",
                                 "%s: %s (the first is used)" % (w, anims))
            result["meta"] = {"anim_loop": anims[0]["loop"], "anim_autoplay": anims[0]["autoplay"]}
            if anims[0]["fps"] != settings.FRAME_FPS:
                result["meta"]["anim_fps"] = anims[0]["fps"]   # read by the generator

        expires = {str(e.get("expire")) for e in definition.elements if isinstance(e, dict) and "expire" in e}
        if expires:
            if len(expires) > 1 or len(expires) == 1 and any("expire" not in e for e in definition.elements):
                self.report.warn("element expire differs inside a widget", "%s: %s" % (w, sorted(expires)))
            result["expire"] = sorted(expires)[0]
            self.report.note("element expire -> widget_player expire (yaml change later)",
                             "%s: %s" % (w, result["expire"]))
        return result

    def _slide_scene(self, name, info, c, widget_slides, shared) -> dict:
        taken = set()
        content = []
        for s in info["yaml_slides"]:
            content += self._elements(c.slides[s], taken, s)
        for node in content:
            if node.get("hframes", 1) > 1:
                self.report.warn("animated sprite in slide content",
                                 "%s: %s - the generator only animates widgets; the importer adds an AnimationPlayer" % (name, node["src"]))
        widgets, instances = [], []
        for w, targets in sorted(widget_slides.items()):
            if name in targets:
                (instances if w in shared else widgets).append(w)
        widget_nodes = [self._widget(w, c) for w in widgets]
        if not content and not widget_nodes and not instances:
            self.report.warn("empty design scene", "%s: no content and no widgets" % name)
        return {
            "name": name,
            "path": "res://%s/%s.tscn" % (settings.DESIGN_DIR, name),
            "sources": info["sources"],
            "merged_from": info["yaml_slides"] if len(info["yaml_slides"]) > 1 else [],
            "content": content,
            "widgets": widget_nodes,
            "instances": ["res://%s/%s.tscn" % (settings.SHARED_WIDGET_DIR, w) for w in instances],
        }

    def _shared_scene(self, w, c, targets) -> dict:
        result = self._widget(w, c)
        result["path"] = "res://%s/%s.tscn" % (settings.SHARED_WIDGET_DIR, w)
        result["used_on"] = targets
        return result

    def _normalize_z(self, scenes, shared_scenes, existing_scenes_out):
        """yaml z values (50..500) -> each slide's 0..99 band, by the rule in z_levels.py.

        Same grouping as normalize_z.py: a slide with its widgets is one group, and a
        shared widget joins every slide it is used on. Widgets appended to an existing
        design scene are fitted only among themselves: the existing scene's own z values
        are not read here, so the report asks for a manual check.
        """
        groups = Groups()
        nodes_of = defaultdict(list)       # group member -> its node dicts
        for s in scenes:
            member = "slide:" + s["name"]
            groups.add(member)
            nodes_of[member] += s["content"] + [n for w in s["widgets"] for n in w["elements"]]
        for w in shared_scenes:
            member = "shared:" + w["name"]
            nodes_of[member] += w["elements"]
            for target in w["used_on"]:
                groups.join(member, "slide:" + target)
        for item in existing_scenes_out:
            member = "slide:" + item["name"]
            groups.add(member)
            nodes_of[member] += [n for w in item["widgets"] for n in w["elements"]]
            if item["widgets"]:
                self.report.warn("z fitted without the existing scene",
                                 "%s: the appended widgets got 0..99 z values among themselves; "
                                 "check them against the scene's own elements" % item["name"])
        for members in groups.groups():
            nodes = [n for m in members for n in nodes_of[m]]
            try:
                mapping = level_map(n["z_index"] for n in nodes)
            except ValueError as err:
                self.report.error("z levels", "%s: %s" % (", ".join(members), err))
                continue
            for n in nodes:
                n["z_index"] = mapping[n["z_index"]]

    def _check_names(self, scenes, shared_scenes, existing):
        r = self.report
        seen = {}
        all_names = [(s["name"], "slide", s["path"]) for s in scenes]
        all_names += [(w["name"], "widget", s["path"]) for s in scenes for w in s["widgets"]]
        all_names += [(w["name"], "widget", w["path"]) for w in shared_scenes]
        for name, kind, where in all_names:
            if not NAME_RE.match(name):
                r.error("invalid name", "%s '%s' (%s) must match ^[a-z0-9_]+$" % (kind, name, where))
            if name in seen:
                r.error("name used twice", "'%s' in %s and %s" % (name, seen[name], where))
            seen[name] = where
            if name in existing["hand_made"]:
                r.error("name clashes with a hand-made scene",
                        "%s '%s' vs %s - GMC finds scenes by file name; retire the hand-made one" % (kind, name, existing["hand_made"][name]))
            if kind == "widget" and name in existing["design_slides"]:
                r.error("name clashes with a design slide", "widget '%s' vs %s" % (name, existing["design_slides"][name]))


def main() -> int:
    exporter = Exporter()
    data = exporter.run()
    os.makedirs(settings.OUT_DIR, exist_ok=True)
    json_path = os.path.join(settings.OUT_DIR, settings.JSON_FILE)
    with open(json_path, "w", encoding="utf-8") as fh:
        json.dump(data, fh, indent=1, ensure_ascii=False)
    report_path = os.path.join(settings.OUT_DIR, settings.REPORT_FILE)
    with open(report_path, "w", encoding="utf-8") as fh:
        fh.write(exporter.report.text())

    r = exporter.report
    n_err = sum(len(v) for v in r.errors.values())
    n_warn = sum(len(v) for v in r.warnings.values())
    print("Wrote %s" % json_path)
    print("Wrote %s" % report_path)
    print("%d error(s), %d warning(s)" % (n_err, n_warn))
    return 1 if n_err else 0


if __name__ == "__main__":
    sys.exit(main())
