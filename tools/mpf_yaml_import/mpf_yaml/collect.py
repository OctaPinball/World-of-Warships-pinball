"""Collects slide/widget definitions and figures out which slide each widget belongs to.

Sources:
  * `slides:` / `widgets:` blocks          -> definitions (the elements to draw)
  * `widget_player:` + show `widgets:`     -> which slide a widget is added to
  * `player_vars:` / `variable_player:`    -> which names are player variables
  * design/*.tscn and hand-made scenes     -> what already exists in Godot
"""

import os
import re
from collections import defaultdict
from dataclasses import dataclass, field

from . import settings
from .loader import rel


@dataclass
class Definition:
    name: str
    kind: str            # "slide" or "widget"
    source: str          # project relative yaml path
    elements: list       # list of element dicts, exactly as in the yaml


@dataclass
class Collected:
    slides: dict = field(default_factory=dict)        # name -> Definition
    widgets: dict = field(default_factory=dict)       # name -> Definition
    duplicates: list = field(default_factory=list)    # (kind, name, first source, second source)
    # widget -> slide -> list of "where" strings (file + event / show step)
    placements: dict = field(default_factory=lambda: defaultdict(lambda: defaultdict(list)))
    # widget -> list of "where" strings for add/update entries that name no slide
    no_slide_refs: dict = field(default_factory=lambda: defaultdict(list))
    referenced_widgets: set = field(default_factory=set)   # any widget_player/show mention
    player_vars: set = field(default_factory=set)
    directives_skipped: list = field(default_factory=list)  # (source, section)


def _add_definition(store: dict, collected: Collected, kind: str, name: str, source: str, value):
    if name in store:
        collected.duplicates.append((kind, name, store[name].source, source))
        return
    # `slide_name: []` is a valid empty slide. A single element dict is wrapped in a list.
    elements = value if isinstance(value, list) else ([value] if isinstance(value, dict) else [])
    store[name] = Definition(name, kind, source, elements)


def _widget_entries(block):
    """Yields (widget_name, settings_dict) from a widget_player event or a show step."""
    if isinstance(block, str):           # shorthand: "event: widget_name"
        yield block, {}
    elif isinstance(block, list):
        for item in block:
            yield from _widget_entries(item)
    elif isinstance(block, dict):
        for widget_name, widget_settings in block.items():
            yield str(widget_name), widget_settings if isinstance(widget_settings, dict) else {}


def _record_use(collected: Collected, widget: str, widget_settings: dict, where: str):
    collected.referenced_widgets.add(widget)
    action = str(widget_settings.get("action", "add"))
    if action == "remove":
        return
    slide = widget_settings.get("slide")
    if slide:
        collected.placements[widget][str(slide)].append(where)
    else:
        collected.no_slide_refs[widget].append(where)


def collect(files: list) -> Collected:
    c = Collected()
    for f in files:
        if f.kind == "show":
            steps = f.data if isinstance(f.data, list) else []
            for index, step in enumerate(steps):
                if isinstance(step, dict) and step.get("widgets"):
                    for widget, ws in _widget_entries(step["widgets"]):
                        _record_use(c, widget, ws, "%s step %d" % (f.path, index + 1))
            continue

        data = f.data if isinstance(f.data, dict) else {}
        for section, kind, store in (("slides", "slide", c.slides), ("widgets", "widget", c.widgets)):
            for name, value in (data.get(section) or {}).items():
                if name in settings.DIRECTIVE_KEYS:
                    c.directives_skipped.append((f.path, section))
                    continue
                _add_definition(store, c, kind, str(name), f.path, value)

        for event, block in (data.get("widget_player") or {}).items():
            for widget, ws in _widget_entries(block):
                _record_use(c, widget, ws, "%s widget_player '%s'" % (f.path, event))

        for name in (data.get("player_vars") or {}):
            c.player_vars.add(str(name))
        for event, block in (data.get("variable_player") or {}).items():
            if isinstance(block, dict):
                c.player_vars.update(str(n) for n in block if n not in settings.DIRECTIVE_KEYS)
    return c


# --- What already exists in Godot ----------------------------------------------

_EXT_RE = re.compile(r'^\[ext_resource [^\]]*path="([^"]+)"[^\]]*id="([^"]+)"')
_NODE_RE = re.compile(r'^\[node name="([^"]+)"(?: type="[^"]*")?(?: parent="([^"]*)")?')
_SCRIPT_RE = re.compile(r'^script = ExtResource\("([^"]+)"\)')

MPF_WIDGET_SCRIPT = "res://addons/mpf-gmc/classes/mpf_widget.gd"


def design_scene_widgets(tscn_path: str) -> list:
    """Names of the MPFWidget nodes that are direct children of a design scene's root.

    A tiny text parser is enough here: we only need [node] headers and their script line.
    """
    widget_ids = set()
    result = []
    current = None  # (name, parent) of the node section we are in
    with open(tscn_path, encoding="utf-8") as fh:
        for line in fh:
            m = _EXT_RE.match(line)
            if m and m.group(1) == MPF_WIDGET_SCRIPT:
                widget_ids.add(m.group(2))
                continue
            m = _NODE_RE.match(line)
            if m:
                current = (m.group(1), m.group(2))
                continue
            if line.startswith("["):
                current = None
                continue
            m = _SCRIPT_RE.match(line)
            if m and current and current[1] == "." and m.group(1) in widget_ids:
                result.append(current[0])
    return result


def _scenes_under(root: str, rel_dir: str, skip_generated: bool = True) -> dict:
    found = {}
    base = os.path.join(root, rel_dir)
    for dir_path, dir_names, file_names in os.walk(base):
        if skip_generated:
            dir_names[:] = [d for d in dir_names if d != "_generated"]
        for name in file_names:
            if name.endswith(".tscn"):
                found[name[:-5]] = rel(root, os.path.join(dir_path, name))
    return found


def existing_scenes(root: str = settings.PROJECT_ROOT) -> dict:
    """What GMC / the generator would already see, by name.

    Returns {"design_slides": {name: path}, "design_widgets": {name: path},
             "hand_made": {name: path}}.
    Shared widget scenes in design/shared are reported as design widgets.
    """
    design_slides, design_widgets = {}, {}
    for name, path in _scenes_under(root, settings.DESIGN_DIR).items():
        full = os.path.join(root, path)
        if path.startswith(settings.SHARED_WIDGET_DIR + "/"):
            design_widgets[name] = path
            continue
        design_slides[name] = path
        for widget in design_scene_widgets(full):
            design_widgets[widget] = path

    hand_made = {}
    for type_dir in ("slides", "widgets"):
        hand_made.update(_scenes_under(root, type_dir))
        modes = os.path.join(root, "modes")
        for mode in sorted(os.listdir(modes)):
            if os.path.isdir(os.path.join(modes, mode, type_dir)):
                hand_made.update(_scenes_under(root, "modes/%s/%s" % (mode, type_dir)))
    return {"design_slides": design_slides, "design_widgets": design_widgets, "hand_made": hand_made}
