"""Turns one yaml element (image / text / rectangle) into a Godot-ready node description.

Everything that depends on the *meaning* of the yaml is decided here, so the Godot
importer only has to create nodes and copy values. All numbers in the output are in
Godot coordinates on the 128 x 32 canvas (origin top-left, y grows downwards).

MPF coordinates: origin bottom-left, y grows upwards.
"""

import math
import re

from . import settings

W, H = settings.W, settings.H

# Godot enums used in the output (so the importer can assign them directly).
H_ALIGN = {"left": 0, "center": 1, "right": 2}        # HorizontalAlignment
V_ALIGN = {"top": 0, "middle": 1, "bottom": 2}        # VerticalAlignment
GROW_BEGIN, GROW_END, GROW_BOTH = 0, 1, 2             # Control.GrowDirection


class ConversionError(ValueError):
    pass


# --- Positions ----------------------------------------------------------------

_X_NAMES = {"left": 0.0, "right": float(W), "center": W / 2, "middle": W / 2}
_Y_NAMES = {"bottom": 0.0, "top": float(H), "middle": H / 2, "center": H / 2}
_POS_RE = re.compile(r"^\s*([a-z]+)\s*(?:([+-])\s*([0-9]*\.?[0-9]+))?\s*$")


def parse_position(value, axis: str) -> float:
    """yaml x / y -> number in MPF space (`mx` / `my` in the plan).

    'left+17' -> 17, 'right-2' -> W-2, 'top-9' -> H-9, 'middle' -> H/2, 12 -> 12.
    None means "not given": MPF-MC then centers the element (center / middle).
    """
    names = _X_NAMES if axis == "x" else _Y_NAMES
    if value is None:
        return names["center"]
    if isinstance(value, (int, float)):
        return float(value)
    text = str(value).strip()
    try:
        return float(text)
    except ValueError:
        pass
    m = _POS_RE.match(text)
    if not m or m.group(1) not in names:
        raise ConversionError("cannot read %s position %r" % (axis, value))
    result = names[m.group(1)]
    if m.group(2):
        offset = float(m.group(3))
        result += offset if m.group(2) == "+" else -offset
    return result


def norm_anchor(value, axis: str) -> str:
    """Missing anchors default to center / middle (confirmed by the user, 2026-12-21)."""
    if value is None:
        return "center" if axis == "x" else "middle"
    v = str(value).strip().lower()
    if axis == "x":
        if v in ("center", "middle"):
            return "center"
        if v in ("left", "right"):
            return v
    else:
        if v in ("center", "middle"):
            return "middle"
        if v in ("top", "bottom"):
            return v
    raise ConversionError("unknown anchor_%s %r" % (axis, value))


def box_position(mx: float, my: float, ax: str, ay: str, w: float, h: float):
    """Top-left corner in Godot space of a w x h box anchored at (mx, my) in MPF space.

    Fractions (from centering an odd size) are floored: on a pixel display a half
    pixel position only blurs. Floor matches round_anchor left / top, which almost
    every element uses.
    """
    left = {"left": mx, "right": mx - w, "center": mx - w / 2}[ax]
    top = {"bottom": H - h - my, "top": H - my, "middle": H - my - h / 2}[ay]
    return [math.floor(left), math.floor(top)]


def label_box(mx: float, my: float, ax: str, ay: str) -> dict:
    """Label layout without knowing the text size (it depends on font metrics).

    Instead of a position we give the Label a box whose edge sits at the anchor point
    and let the alignment put the text against that edge. The box is always at least
    as large as the display, so the text never gets cut and never needs to grow; the
    grow direction is set as well, in case a text is larger than the box anyway.
    """
    ax_px, ay_px = math.floor(mx), math.floor(H - my)  # anchor point in Godot space
    if ax == "left":
        left, right, grow_h = ax_px, ax_px + 2 * W, GROW_END
    elif ax == "right":
        left, right, grow_h = ax_px - 2 * W, ax_px, GROW_BEGIN
    else:
        left, right, grow_h = ax_px - W, ax_px + W, GROW_BOTH
    if ay == "top":
        top, bottom, grow_v = ay_px, ay_px + 2 * H, GROW_END
    elif ay == "bottom":
        top, bottom, grow_v = ay_px - 2 * H, ay_px, GROW_BEGIN
    else:
        top, bottom, grow_v = ay_px - H, ay_px + H, GROW_BOTH
    return {
        "offsets": [left, top, right, bottom],
        "h_align": H_ALIGN[ax],
        "v_align": V_ALIGN[ay],
        "grow_h": grow_h,
        "grow_v": grow_v,
    }


# --- Colors -------------------------------------------------------------------

def parse_color(value):
    """Hex (RRGGBB / RRGGBBAA) or an MPF color name -> [r, g, b, a] floats 0..1."""
    from mpf.core.rgb_color import NAMED_RGB_COLORS  # MPF's own name table
    text = str(value).strip()
    if text.lower() in NAMED_RGB_COLORS:
        r, g, b = NAMED_RGB_COLORS[text.lower()]
        return [r / 255, g / 255, b / 255, 1.0]
    hex_text = text.lstrip("#")
    if re.fullmatch(r"[0-9a-fA-F]{6}([0-9a-fA-F]{2})?", hex_text):
        parts = [int(hex_text[i:i + 2], 16) / 255 for i in range(0, len(hex_text), 2)]
        return parts + [1.0] if len(parts) == 3 else parts
    raise ConversionError("cannot read color %r" % value)


# --- Variables ----------------------------------------------------------------

_VAR_RE = re.compile(r"\(([^()]+)\)")


def parse_variable(text: str, player_vars: set):
    """'BALL (ball)' -> MPFVariable settings, or None for plain text.

    Returns (variable_dict_or_None, problem_string).
    The surrounding text becomes the template ('BALL %s'); a literal % is escaped.
    """
    matches = list(_VAR_RE.finditer(text))
    if not matches:
        return None, ""
    if len(matches) > 1:
        return None, "more than one variable in %r: imported as plain text" % text
    m = matches[0]
    ref = m.group(1).strip()
    if "|" in ref:
        scope, name = [p.strip() for p in ref.split("|", 1)]
        pm = re.fullmatch(r"player([1-4])", scope)
        if scope == "machine":
            var_type = settings.VAR_MACHINE
        elif pm:
            var_type = settings.VAR_PLAYER_1 + int(pm.group(1)) - 1
        else:
            return None, "unknown variable scope %r in %r: imported as plain text" % (scope, text)
    else:
        name = ref
        var_type = settings.VAR_CURRENT_PLAYER if name in player_vars else settings.VAR_EVENT_ARG

    before = text[:m.start()].replace("%", "%%")
    after = text[m.end():].replace("%", "%%")
    template = before + "%s" + after
    return {
        "name": name,
        "type": var_type,
        "template": "" if template == "%s" else template,
    }, ""


# --- Element conversion -------------------------------------------------------

KNOWN_KEYS = {
    "common": {"type", "x", "y", "z", "anchor_x", "anchor_y", "opacity", "color",
               "animations", "expire", "key"} | settings.IGNORED_ELEMENT_KEYS,
    "image": {"image", "fps", "loops", "auto_play"},
    "text": {"text", "style", "font_size", "bold", "number_grouping", "min_digits"},
    "rectangle": {"width", "height"},
}


class Converter:
    def __init__(self, images, player_vars: set, report):
        self.images = images
        self.player_vars = player_vars
        self.report = report
        self.fonts = {}   # generated LabelSettings path -> spec

    def convert(self, element: dict, where: str):
        """Returns a node dict, or None if the element is skipped."""
        etype = element.get("type")
        if etype == "text_input":
            self.report.warn("skipped: text_input", "%s: text_input has no GMC equivalent (high score entry, phase 3)" % where)
            return None
        if etype not in ("image", "text", "rectangle"):
            self.report.error("unknown element type", "%s: type %r" % (where, etype))
            return None

        unknown = set(element) - KNOWN_KEYS["common"] - KNOWN_KEYS[etype]
        if unknown:
            self.report.warn("unknown keys (ignored)", "%s: %s" % (where, ", ".join(sorted(unknown))))

        try:
            ax = norm_anchor(element.get("anchor_x"), "x")
            ay = norm_anchor(element.get("anchor_y"), "y")
            mx = parse_position(element.get("x"), "x")
            my = parse_position(element.get("y"), "y")
        except ConversionError as e:
            self.report.error("position", "%s: %s" % (where, e))
            return None
        if element.get("x") is None or element.get("y") is None:
            self.report.count("elements without x or y (centered)")

        node = {"src": where}
        if etype == "image":
            ok = self._image(element, where, node, mx, my, ax, ay)
        elif etype == "rectangle":
            ok = self._rectangle(element, where, node, mx, my, ax, ay)
        else:
            ok = self._text(element, where, node, mx, my, ax, ay)
        if not ok:
            return None

        node["z_index"] = int(element.get("z", 0))
        if "opacity" in element:
            opacity = float(element["opacity"])
            if not 0.0 <= opacity <= 1.0:
                self.report.warn("opacity clamped", "%s: opacity %s outside 0..1, set to 1" % (where, element["opacity"]))
                opacity = 1.0
            if opacity != 1.0:
                node["modulate_a"] = opacity
        if "color" in element and etype != "rectangle":
            try:
                node["self_modulate"] = parse_color(element["color"])
            except ConversionError as e:
                self.report.error("color", "%s: %s" % (where, e))
        if element.get("animations"):
            node["animations"] = element["animations"]   # phase 2, kept for later
            self.report.count("elements with animations (phase 2)")
        self.report.count("elements converted: " + etype)
        return node

    # -- per type --

    def _image(self, element, where, node, mx, my, ax, ay) -> bool:
        name = str(element.get("image", ""))
        info = self.images.lookup(name)
        if info is None:
            self.report.error("missing image", "%s: no file for image %r" % (where, name))
            return False
        if info.fatal:
            self.report.error("image file Godot cannot load", "%s: %s" % (where, info.fatal))
            return False
        if info.problem:
            self.report.warn("image file", "%s: %s" % (where, info.problem))
        node.update({
            "type": "Sprite2D",
            "name_hint": name,
            "texture": info.texture,
            "hframes": info.hframes,
            "frame_size": [info.width, info.height],
            "position": box_position(mx, my, ax, ay, info.width, info.height),
        })
        if info.hframes > 1:
            self.report.count("animated images")
            # Decision 2026-12-22 (replacing "always 10 FPS"): a yaml fps other than 10 is
            # used; the shows are timed for it (e.g. the mode end transitions at 20 / 33).
            fps = element.get("fps")
            if fps is not None and float(fps) != settings.FRAME_FPS:
                self.report.note("fps is not 10 (the yaml's fps is used)", "%s: fps %s" % (where, fps))
            # mpf-mc >= 0.50 (mc/widgets/image.md): loops -1 = forever, and -1 is the
            # default, so a missing loops loops forever. loops: 0 and loops: 1 both play
            # ONCE (decision 2026-12-22, replacing the earlier "0 = forever"; the machine
            # ran mpf-mc 0.54). Other counts are not supported: played once, reported.
            loops = element.get("loops")
            if loops not in (None, -1, 0, 1):
                self.report.warn("loops", "%s: loops %r is not -1 (forever), 0 or 1 (once); played once" % (where, loops))
            if loops is None:
                self.report.note("animated image without loops (loops forever)", where)
            if "auto_play" not in element:
                self.report.note("animated image without auto_play (autoplay on)", where)
            node["frame_anim"] = {
                "loop": loops in (None, -1),
                "autoplay": bool(element.get("auto_play", True)),
                "fps": float(fps) if fps is not None else float(settings.FRAME_FPS),
            }
        elif any(k in element for k in ("fps", "loops", "auto_play")):
            self.report.note("animation keys on a static image", "%s: %s" % (where, name))
        return True

    def _rectangle(self, element, where, node, mx, my, ax, ay) -> bool:
        w, h = element.get("width"), element.get("height")
        if w is None or h is None:
            self.report.error("rectangle size", "%s: width/height missing" % where)
            return False
        try:
            color = parse_color(element.get("color", "white"))
        except ConversionError as e:
            self.report.error("color", "%s: %s" % (where, e))
            return False
        node.update({
            "type": "ColorRect",
            "name_hint": "ColorRect",
            "position": box_position(mx, my, ax, ay, float(w), float(h)),
            "size": [w, h],
            "color": color,
        })
        return True

    def _text(self, element, where, node, mx, my, ax, ay) -> bool:
        text = str(element.get("text", ""))
        node.update({"type": "Label", "name_hint": "Label", "text": text})
        node.update(label_box(mx, my, ax, ay))
        node["label_settings"] = self._font(element, where)

        variable, problem = parse_variable(text, self.player_vars)
        if problem:
            self.report.warn("variable", "%s: %s" % (where, problem))
        if variable:
            if element.get("number_grouping"):
                variable["comma_separate"] = True
            if element.get("min_digits"):
                variable["min_digits"] = int(element["min_digits"])
                if variable["template"]:
                    # MPFVariable only pads numbers when there is no template_string.
                    self.report.note("min_digits ignored with a template",
                                     "%s: %r" % (where, text))
            node["variable"] = variable
            self.report.count("variables: type %d" % variable["type"])
        return True

    def _font(self, element, where) -> str:
        style = element.get("style")
        if style is None:
            style = settings.FALLBACK_STYLE
            self.report.note("text without style (uses %s)" % settings.FALLBACK_STYLE, where)
        if style not in settings.STYLE_FONTS:
            self.report.error("unknown style", "%s: style %r (uses %s)" % (where, style, settings.FALLBACK_STYLE))
            style = settings.FALLBACK_STYLE
        base = settings.STYLE_FONTS[style]
        size = element.get("font_size") or 0  # 0 means "not set"
        if element.get("font_size") == 0:
            self.report.note("font_size 0 (style size used)", where)
        bold = bool(element.get("bold", False))
        if (not size or size == settings.STYLE_FONT_SIZES[style]) and not bold:
            return base
        size = int(size or settings.STYLE_FONT_SIZES[style])
        file_name = "%s_%d%s.tres" % (style, size, "_bold" if bold else "")
        path = "res://%s/%s" % (settings.GENERATED_FONT_DIR, file_name)
        self.fonts[path] = {"path": path, "base": base, "font_size": size, "bold": bold}
        return path
