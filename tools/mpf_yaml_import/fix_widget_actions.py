"""widget_player `action: add` -> `action: play` (MPF 0.80 has no "add").

mpf-mc called adding a widget "add"; MPF 0.80's config_spec allows only
play, remove, update, preload, animation, method for widget_player, so "add" fails
config validation. Only lines inside a top-level `widget_player:` section change:
`action: add` is valid elsewhere (variable_player, timers control_events).

    E:\\MPF\\wows\\venv\\mpf\\Scripts\\python.exe tools\\mpf_yaml_import\\fix_widget_actions.py           (dry run)
    E:\\MPF\\wows\\venv\\mpf\\Scripts\\python.exe tools\\mpf_yaml_import\\fix_widget_actions.py --apply   (write)

Every written file is parsed again with MPF's loader: the data must equal the original
with exactly those actions changed, otherwise the original text is restored.
"""

import argparse
import copy
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from mpf_yaml import settings                      # noqa: E402
from mpf_yaml.loader import YamlInterface           # noqa: E402

_TOP_KEY = re.compile(r"^([A-Za-z_][A-Za-z0-9_]*)\s*:")
_ACTION_ADD = re.compile(r"^(\s+action:\s*)add(\s*)$")


def fix_text(text: str):
    out, section, changed = [], None, 0
    for line in text.splitlines(keepends=True):
        m = _TOP_KEY.match(line)
        if m:
            section = m.group(1)
        body = line.rstrip("\r\n")
        a = _ACTION_ADD.match(body)
        if section == "widget_player" and a:
            line = a.group(1) + "play" + a.group(2) + line[len(body):]
            changed += 1
        out.append(line)
    return "".join(out), changed


def expected_after(data):
    """The original data with every widget_player action add -> play."""
    data = copy.deepcopy(data)
    for entries in (data.get("widget_player") or {}).values():
        if isinstance(entries, dict):
            for widget_settings in entries.values():
                if isinstance(widget_settings, dict) and widget_settings.get("action") == "add":
                    widget_settings["action"] = "play"
    return data


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--apply", action="store_true", help="write the changes (default: dry run)")
    args = parser.parse_args()
    root = settings.PROJECT_ROOT
    yaml = YamlInterface()

    total, plans = 0, []
    for rel_dir in settings.CONFIG_DIRS:
        for dir_path, dir_names, file_names in os.walk(os.path.join(root, rel_dir)):
            dir_names[:] = sorted(d for d in dir_names if not any(m in d for m in settings.SKIP_DIR_MARKERS))
            for name in sorted(file_names):
                if not name.endswith(".yaml"):
                    continue
                path = os.path.join(dir_path, name)
                with open(path, encoding="utf-8", newline="") as fh:
                    text = fh.read()
                new_text, changed = fix_text(text)
                if changed:
                    plans.append((path, text, new_text, changed))
                    total += changed
                    print("%s: %d" % (os.path.relpath(path, root), changed))

    if not args.apply:
        print("\nDry run: %d line(s) in %d file(s). Run again with --apply to write." % (total, len(plans)))
        return 0

    failed = False
    for path, text, new_text, changed in plans:
        before = yaml.load(path)
        with open(path, "w", encoding="utf-8", newline="") as fh:
            fh.write(new_text)
        try:
            if yaml.load(path) != expected_after(before):
                raise ValueError("parsed data differs from the expected result")
        except Exception as e:  # noqa: BLE001 - any failure restores the file
            with open(path, "w", encoding="utf-8", newline="") as fh:
                fh.write(text)
            print("RESTORED %s: %s" % (path, e))
            failed = True
    print("Some files were restored, see above." if failed else "%d line(s) in %d file(s) written and verified." % (total, len(plans)))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
