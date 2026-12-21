"""Finds the file behind a yaml `image:` name and measures it.

Animated images exist twice in images/: `<name>.gif` (one frame = the widget size)
and `<name>_spritesheet.png` (all frames side by side, a horizontal strip).
    hframes = spritesheet width / gif width,  vframes = 1
Static images are `<name>.png` / `.jpg` / `.gif`.
"""

import os
from dataclasses import dataclass

from PIL import Image

from . import settings

STATIC_EXTENSIONS = (".png", ".jpg", ".jpeg", ".gif")
EXPECTED_FORMAT = {".png": "PNG", ".jpg": "JPEG", ".jpeg": "JPEG", ".gif": "GIF"}


@dataclass
class ImageInfo:
    name: str
    texture: str       # res:// path of the texture the Sprite2D shows
    width: int         # size of ONE frame
    height: int
    hframes: int       # 1 for static images
    problem: str = ""  # non-empty: something is off (the image is still usable)
    fatal: str = ""    # non-empty: Godot cannot load this file at all


class ImageIndex:
    def __init__(self, root: str = settings.PROJECT_ROOT):
        self.root = root
        self.dir = os.path.join(root, settings.IMAGE_DIR)
        # Exact file names, and a lower-case map to detect case mismatches. Windows
        # does not care about case, but an exported Godot game does.
        self.files = set(os.listdir(self.dir))
        self.lower = {f.lower(): f for f in self.files}
        self._cache = {}

    def _find(self, file_name: str):
        if file_name in self.files:
            return file_name, ""
        real = self.lower.get(file_name.lower())
        if real:
            return real, "case mismatch: yaml says '%s', file is '%s'" % (file_name, real)
        return None, ""

    def _res(self, file_name: str) -> str:
        return "res://%s/%s" % (settings.IMAGE_DIR, file_name)

    def lookup(self, name: str):
        """Returns ImageInfo, or None if no file exists for this name."""
        if name in self._cache:
            return self._cache[name]
        info = self._lookup(name)
        self._cache[name] = info
        return info

    def _lookup(self, name: str):
        sheet, sheet_problem = self._find(name + "_spritesheet.png")
        gif, gif_problem = self._find(name + ".gif")
        if sheet and gif:
            with Image.open(os.path.join(self.dir, gif)) as g:
                fw, fh = g.size
                gif_frames = getattr(g, "n_frames", 1)
            with Image.open(os.path.join(self.dir, sheet)) as s:
                sw, sh = s.size
            problems = [p for p in (sheet_problem, gif_problem) if p]
            if sw % fw != 0:
                problems.append("spritesheet width %d is not a multiple of the gif width %d" % (sw, fw))
            if sh != fh:
                problems.append("spritesheet height %d differs from the gif height %d" % (sh, fh))
            hframes = max(1, sw // fw)
            # Cross-check: the gif itself knows how many frames it has. If the strip was
            # made from this gif, both numbers must agree.
            if gif_frames != hframes:
                problems.append("the gif has %d frames but the spritesheet holds %d" % (gif_frames, hframes))
            return ImageInfo(name, self._res(sheet), fw, fh, hframes, "; ".join(problems))

        for ext in STATIC_EXTENSIONS:
            found, problem = self._find(name + ext)
            if found:
                with Image.open(os.path.join(self.dir, found)) as im:
                    w, h = im.size
                    frames = getattr(im, "n_frames", 1)
                    real_format = im.format
                if frames > 1:
                    problem = (problem + "; " if problem else "") + \
                        "animated gif with %d frames but no spritesheet: only the first frame is shown" % frames
                # mpf-mc looked at the file content, Godot goes by the extension: a GIF
                # named .jpg fails to import ("valid=false" in its .import file).
                fatal = ""
                if real_format != EXPECTED_FORMAT[ext]:
                    fatal = "'%s' is really a %s file; Godot cannot import it. Convert it to a real %s (or PNG)." % (
                        found, real_format, EXPECTED_FORMAT[ext])
                return ImageInfo(name, self._res(found), w, h, 1, problem, fatal)
        return None
