"""Reads every config and show yaml with MPF's own loader.

MPF's YamlInterface understands the `#config_version` header and MPF's yaml quirks.
The venv has no pyyaml, so this is also the only yaml parser available.
"""

import os
import sys
from dataclasses import dataclass

from . import settings

if settings.MPF_SITE_PACKAGES not in sys.path:
    sys.path.insert(0, settings.MPF_SITE_PACKAGES)

from mpf.file_interfaces.yaml_interface import YamlInterface  # noqa: E402


@dataclass
class SourceFile:
    path: str        # project relative, forward slashes (used in messages and the JSON)
    kind: str        # "config" or "show"
    data: object     # dict for config files, list (of steps) for show files


def _yaml_files(root: str, rel_dir: str):
    """Every *.yaml under root/rel_dir, sorted, skipping legacy folders."""
    result = []
    for dir_path, dir_names, file_names in os.walk(os.path.join(root, rel_dir)):
        # Pruning dir_names in place stops os.walk from descending into them.
        dir_names[:] = sorted(d for d in dir_names
                              if not any(m in d for m in settings.SKIP_DIR_MARKERS))
        for name in sorted(file_names):
            if name.endswith(".yaml"):
                result.append(os.path.join(dir_path, name))
    return result


def rel(root: str, path: str) -> str:
    return os.path.relpath(path, root).replace("\\", "/")


# comment_out_yaml.py comments migrated slides:/widgets: blocks out with this prefix on
# every line (and a "#~~" header line). Stripping it gives back the original yaml.
MIGRATED_MARKER = "#~ "


def _restore_migrated(text: str) -> str:
    return "".join(line[len(MIGRATED_MARKER):] if line.startswith(MIGRATED_MARKER) else line
                   for line in text.splitlines(keepends=True))


def load_all(root: str = settings.PROJECT_ROOT, include_migrated: bool = False) -> list:
    """Loads all config and show files. A show file's root is a list, not a dict.

    include_migrated=True also reads the slides:/widgets: blocks that comment_out_yaml.py
    has commented out (phase 2 needs their animations: blocks).
    """
    yaml = YamlInterface()  # load() is not a classmethod, it needs an instance
    files = []
    for kind, dirs in (("config", settings.CONFIG_DIRS), ("show", settings.SHOW_DIRS)):
        for rel_dir in dirs:
            for path in _yaml_files(root, rel_dir):
                if include_migrated:
                    with open(path, encoding="utf-8") as fh:
                        text = fh.read()
                    data = YamlInterface.to_plain_dict(YamlInterface.process(_restore_migrated(text)))
                else:
                    data = yaml.load(path)
                if data is None:
                    data = [] if kind == "show" else {}
                files.append(SourceFile(rel(root, path), kind, data))
    return files


def included_config_files(root: str = settings.PROJECT_ROOT) -> set:
    """The machine-wide config files MPF actually loads (config/config.yaml `config:` list).

    Mode configs are loaded by their mode, so only files directly under config/ matter
    here. Used to warn about slides/widgets defined in a file MPF never reads.
    """
    main = YamlInterface().load(os.path.join(root, "config", "config.yaml")) or {}
    included = {"config/config.yaml"}
    for entry in main.get("config", []) or []:
        included.add("config/" + str(entry).replace("\\", "/"))
    return included
