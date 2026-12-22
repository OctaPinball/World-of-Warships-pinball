"""Check that every slide and widget the yaml players ask for exists as a Godot scene.

GMC finds a slide / widget by the scene FILE's basename (media.gd), and an unknown name only
shows up at runtime, in the Godot log, as "Assertion failed: Unknown widget name '...'".
This script finds them up front: it reads every slide_player / widget_player (config/,
modes/*/config/, legacy files skipped) and every show step's slides: / widgets:, and lists
the names that have no .tscn under slides/, widgets/, modes/*/slides|widgets or the GMC addon.

Run it after the generator (the _generated folders must exist), with the MPF venv python:

    E:\\MPF\\wows\\venv\\mpf\\Scripts\\python.exe tools/check_player_names.py
"""

import glob
import os
import sys

sys.path.insert(0, r"E:\MPF\wows\venv\mpf\Lib\site-packages")
from mpf.file_interfaces.yaml_interface import YamlInterface  # noqa: E402

YAML = YamlInterface()  # load() is not a classmethod

# Folders GMC's media.gd scans, per kind (plus GMC's own bundled defaults).
SCENE_DIRS = {
    "widget": ["widgets", "modes/*/widgets", "addons/mpf-gmc"],
    "slide": ["slides", "modes/*/slides", "addons/mpf-gmc"],
}


def scene_names(kind):
    names = set()
    for folder in SCENE_DIRS[kind]:
        for path in glob.glob(folder + "/**/*.tscn", recursive=True):
            names.add(os.path.splitext(os.path.basename(path))[0])
    return names


def main():
    known = {kind: scene_names(kind) for kind in SCENE_DIRS}
    if not any(n for n in known["widget"]):
        sys.exit("no widget scenes found: run the generator first")
    missing = {}  # (kind, name) -> set of files

    def note(kind, name, where):
        # "(award_slide)" is a show token, filled in by the show_player's show_tokens.
        if isinstance(name, str) and name.startswith("(") and name.endswith(")"):
            return
        if name not in known[kind]:
            missing.setdefault((kind, name), set()).add(where)

    def walk_player(kind, block, where):
        # player:  event: {name: {settings}}  |  event: name  |  event: [names]
        if not isinstance(block, dict):
            return
        for entries in block.values():
            if isinstance(entries, dict):
                for name in entries:
                    note(kind, str(name), where)
            elif isinstance(entries, str):
                note(kind, entries, where)
            elif isinstance(entries, list):
                for name in entries:
                    note(kind, str(name), where)

    configs = glob.glob("config/**/*.yaml", recursive=True) + glob.glob("modes/*/config/*.yaml")
    for path in configs:
        if "legacy" in path:
            continue
        data = YAML.load(path) or {}
        walk_player("widget", data.get("widget_player"), path)
        walk_player("slide", data.get("slide_player"), path)

    # A show file's root is a list of steps.
    for path in glob.glob("shows/*.yaml") + glob.glob("modes/*/shows/*.yaml"):
        steps = YAML.load(path) or []
        for step in steps if isinstance(steps, list) else []:
            for key, kind in (("widgets", "widget"), ("slides", "slide")):
                if isinstance(step.get(key), dict):
                    for name in step[key]:
                        note(kind, str(name), path)

    for (kind, name), files in sorted(missing.items()):
        print("%-6s %-32s %s" % (kind, name, ", ".join(sorted(files))))
    print("%d unknown name(s)" % len(missing))
    sys.exit(1 if missing else 0)


if __name__ == "__main__":
    main()
