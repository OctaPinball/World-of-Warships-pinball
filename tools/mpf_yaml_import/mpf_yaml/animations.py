"""Turns one element's mpf-mc `animations:` block into Godot animation tracks (phase 2).

mpf-mc semantics (mpf-docs: mc/widgets/animation.md):
  * `animations:` maps a trigger (an MPF event or a "magic" one such as add_to_slide) to a
    list of steps. A single step may be given without the list.
  * A step animates `property` (one or a comma list) to `value` (same count) over
    `duration`, with an `easing` curve. `relative: true` adds `value` to the current value.
  * `timing: after_previous` (default) starts when ALL earlier steps have finished;
    `timing: with_previous` starts together with the step before it.
  * `repeat: true` on the last step loops the whole animation.
  * `value: (value)` on a `player_<var>` trigger follows a player variable.

Godot side (the importer, addons/mpf_design_tools/import_mpf_animations.gd, copies this):
  * Fixed animations become Animation resources with value tracks on the element node,
    one key per step boundary; the key's transition is the step's easing (Godot's curve,
    decision 2026-12-22).
  * Value-following animations become "bindings": a node with
    scripts/mpf_player_value_binding.gd that sets a property to `value * factor + offset`.

Every number is in Godot space (origin top-left, y down) on the 128 x 32 canvas, computed
from the yaml exactly like the static import (convert.py). Position and size tracks carry
their `initial` value, so the importer can shift them if a node was moved by hand later.
"""

import re

from . import settings
from .convert import (ConversionError, box_position, label_box, norm_anchor,
                      parse_position)

if settings.MPF_SITE_PACKAGES not in __import__("sys").path:
    __import__("sys").path.insert(0, settings.MPF_SITE_PACKAGES)
from mpf.core.utility_functions import Util  # noqa: E402  (MPF's own time-string parser)

W, H = settings.W, settings.H

MPF_PROPS = ("x", "y", "width", "height", "opacity", "font_size")
_VALUE_REF = re.compile(r"^\(\s*value\s*\)$")


class AnimError(ValueError):
    pass


def _split(value):
    """'x, y' -> ['x', 'y']; a list stays a list; a scalar becomes a one-item list."""
    if isinstance(value, list):
        return value
    if isinstance(value, str) and "," in value:
        return [v.strip() for v in value.split(",")]
    return [value]


def _num(value, where):
    if isinstance(value, (int, float)):
        return float(value)
    try:
        return float(str(value).strip())
    except ValueError:
        raise AnimError("%s: value %r is not a number" % (where, value))


class Geometry:
    """The element's yaml geometry; turns an MPF state into Godot property values."""

    def __init__(self, element: dict, node: dict):
        self.type = element.get("type")
        self.style = element.get("style") or settings.FALLBACK_STYLE
        self.ax = norm_anchor(element.get("anchor_x"), "x")
        self.ay = norm_anchor(element.get("anchor_y"), "y")
        size = node.get("frame_size") or node.get("size") or [0, 0]
        self.state0 = {
            "x": parse_position(element.get("x"), "x"),
            "y": parse_position(element.get("y"), "y"),
            "width": float(size[0]),
            "height": float(size[1]),
            "opacity": float(element.get("opacity", 1.0)),
            "font_size": float(element.get("font_size") or settings.STYLE_FONT_SIZES.get(
                element.get("style") or settings.FALLBACK_STYLE, 8)),
        }

    def godot(self, s: dict) -> dict:
        """MPF state -> Godot property values (only the ones that can change)."""
        out = {"modulate:a": max(0.0, min(1.0, s["opacity"]))}
        if self.type == "text":
            box = label_box(s["x"], s["y"], self.ax, self.ay)
            out["position:x"], out["position:y"] = float(box["offsets"][0]), float(box["offsets"][1])
            out["label_settings:font_size"] = float(round(s["font_size"]))
        else:
            left, top = box_position(s["x"], s["y"], self.ax, self.ay, s["width"], s["height"])
            out["position:x"], out["position:y"] = float(left), float(top)
            if self.type == "rectangle":
                out["size:x"], out["size:y"] = s["width"], s["height"]
        return out

    # Which Godot tracks a change of one MPF property touches.
    def tracks_for(self, prop: str) -> list:
        if prop == "opacity":
            return ["modulate:a"]
        if prop == "font_size":
            if self.type != "text":
                raise AnimError("font_size on a %s" % self.type)
            return ["label_settings:font_size"]
        if prop == "x":
            return ["position:x"]
        if prop == "y":
            return ["position:y"]
        if prop in ("width", "height"):
            if self.type != "rectangle":
                raise AnimError("%s on a %s (only rectangles are supported)" % (prop, self.type))
            axis = "x" if prop == "width" else "y"
            moves = (self.ax != "left") if prop == "width" else (self.ay != "top")
            return ["size:" + axis] + (["position:" + axis] if moves else [])
        raise AnimError("property %r is not supported" % prop)


def _easing(step, where, report) -> float:
    name = str(step.get("easing", "linear")).strip()
    if name not in settings.EASING_TRANSITIONS:
        report.warn("unknown easing (linear used)", "%s: %s" % (where, name))
        return 1.0
    return settings.EASING_TRANSITIONS[name]


def _duration(step, where, report) -> float:
    if "duration" not in step:
        report.note("step without duration (%.1f s used)" % settings.DEFAULT_STEP_DURATION, where)
        return settings.DEFAULT_STEP_DURATION
    return Util.string_to_secs(step["duration"])


def build_fixed(geo: Geometry, steps: list, where: str, report) -> dict:
    """One fixed (not value-following) animation -> {"loop", "length", "tracks"}."""
    state = dict(geo.state0)
    segments = []             # (start, end, {mpf_prop: (from, to)}, transition)
    touched = set()
    t_end = 0.0               # end of everything so far ("after_previous" starts here)
    prev_start = 0.0
    loop = False
    for index, step in enumerate(steps):
        sw = "%s step %d" % (where, index + 1)
        if not isinstance(step, dict):
            raise AnimError("%s: not a mapping" % sw)
        props, values = _split(step.get("property")), _split(step.get("value"))
        if len(props) != len(values):
            raise AnimError("%s: %d properties but %d values" % (sw, len(props), len(values)))
        timing = str(step.get("timing", "after_previous"))
        start = prev_start if (timing == "with_previous" and index > 0) else t_end
        duration = _duration(step, sw, report)
        change = {}
        for prop, value in zip(props, values):
            prop = str(prop).strip()
            if prop not in MPF_PROPS:
                raise AnimError("%s: property %r is not supported" % (sw, prop))
            if isinstance(value, str) and _VALUE_REF.match(value.strip()):
                raise AnimError("%s: (value) outside a player_* trigger" % sw)
            v = _num(value, sw)
            target = state[prop] + v if step.get("relative") else v
            if prop == "font_size":
                smallest = settings.NATIVE_FONT_SIZES.get(geo.style, (0,))[0]
                if target < smallest:
                    report.note("animated font size raised to the font's smallest native size",
                                "%s: %g -> %d (%s)" % (sw, target, smallest, geo.style))
                    target = float(smallest)
            if prop == "opacity" and not 0.0 <= target <= 1.0:
                report.note("opacity outside 0..1 (clamped)", "%s: %s" % (sw, target))
            change[prop] = (state[prop], target)
            state[prop] = target
            touched.add(prop)
        segments.append((start, start + duration, change, _easing(step, sw, report)))
        prev_start = start
        t_end = max(t_end, start + duration)
        if step.get("repeat"):
            if index != len(steps) - 1:
                report.warn("repeat on a step that is not the last (the whole animation loops)", sw)
            loop = True

    def state_at(t: float) -> dict:
        """MPF state at time t; exact at segment boundaries (where the keys go)."""
        s = dict(geo.state0)
        for start, end, change, _ in segments:
            for prop, (a, b) in change.items():
                if t >= end:
                    s[prop] = b
                elif t > start:
                    s[prop] = a + (b - a) * (t - start) / (end - start)
        return s

    tracks = {}
    for prop in sorted(touched):
        for track in geo.tracks_for(prop):
            tracks.setdefault(track, set())
    initial = geo.godot(geo.state0)
    result_tracks = []
    for track in sorted(tracks):
        # Key times: 0 and every boundary of a segment that touches this track.
        times = {0.0}
        trans_at = {}
        for start, end, change, transition in segments:
            if any(track in geo.tracks_for(p) for p in change):
                times.update((start, end))
                trans_at.setdefault(start, transition)
        keys = []
        for t in sorted(times):
            keys.append([round(t, 4), geo.godot(state_at(t))[track], trans_at.get(t, 1.0)])
        result_tracks.append({
            "property": track,
            "initial": initial[track],
            # position / size follow a hand-moved node; opacity and font size are absolute
            "relative": track.startswith(("position:", "size:")),
            "keys": keys,
        })
    return {"loop": loop, "length": round(max(t_end, 0.001), 4), "tracks": result_tracks}


def _tween(step, where, report) -> dict:
    """Easing name -> Godot Tween transition/ease names (exact curves exist for tweens)."""
    name = str(step.get("easing", "linear")).strip()
    if name == "linear":
        return {"trans": "LINEAR", "ease": "IN_OUT"}
    m = re.fullmatch(r"(in_out|in|out)_(quad|cubic|quart|quint|expo|sine|circ|back|elastic|bounce)", name)
    if not m:
        report.warn("unknown easing (linear used)", "%s: %s" % (where, name))
        return {"trans": "LINEAR", "ease": "IN_OUT"}
    return {"trans": m.group(2).upper(), "ease": m.group(1).upper()}


def build_bindings(geo: Geometry, trigger: str, steps: list, where: str, report) -> list:
    """A value-following trigger -> binding dicts (one per Godot property)."""
    if trigger.startswith("player_"):
        variable, start_value, travel = trigger[len("player_"):], None, None
    elif trigger in settings.PROGRESS_EVENTS:
        variable, start_value, travel = settings.PROGRESS_EVENTS[trigger]
    else:
        raise AnimError("%s: trigger %r is not value-following" % (where, trigger))
    s0 = geo.state0
    initial = geo.godot(s0)
    out = []
    for index, step in enumerate(steps):
        sw = "%s step %d" % (where, index + 1)
        if len(steps) > 1 and step.get("timing") != "with_previous" and index > 0:
            report.warn("value bar with several sequential steps (each becomes its own binding)", sw)
        for prop, value in zip(_split(step.get("property")), _split(step.get("value"))):
            prop = str(prop).strip()
            # Godot property and per-unit change of it, for MPF property `prop`.
            if prop == "height":
                gprop, unit = "size:y", 1.0
            elif prop == "width":
                gprop, unit = "size:x", 1.0
            elif prop == "y":
                gprop, unit = "position:y", -1.0     # MPF y grows upwards
            elif prop == "x":
                gprop, unit = "position:x", 1.0
            elif prop == "opacity":
                gprop, unit = "modulate:a", 1.0
            else:
                raise AnimError("%s: property %r cannot follow a value" % (sw, prop))
            if prop in ("width", "height") and geo.type != "rectangle":
                raise AnimError("%s: %s on a %s" % (sw, prop, geo.type))
            g0 = initial[gprop]
            if start_value is None:
                # value: (value), absolute: Godot = unit * value + (Godot at MPF value 0)
                if not (isinstance(value, str) and _VALUE_REF.match(value.strip())) or step.get("relative"):
                    raise AnimError("%s: a player_* trigger needs value: (value), relative: false" % sw)
                s_zero = dict(s0)
                s_zero[prop] = 0.0
                factor, offset = unit, geo.godot(s_zero)[gprop]
            else:
                # Godot = g0 + d * (start - value), d = the travel per unit in the direction of
                # the yaml's relative step (settings.PROGRESS_EVENTS: the bar empties fully)
                if not step.get("relative"):
                    raise AnimError("%s: a progress event needs relative: true" % sw)
                yaml_step = unit * _num(value, sw)
                d = (travel / start_value) * (1 if yaml_step > 0 else -1)
                if abs(yaml_step) != abs(d):
                    report.note("progress bar step scaled to empty the bar (settings.PROGRESS_EVENTS)",
                                "%s: %g px per unit instead of the yaml's %g" % (sw, abs(d), abs(yaml_step)))
                factor, offset = -d, g0 + d * start_value
            binding = {
                "variable": variable,
                "property": gprop,
                "factor": factor,
                "offset": offset,
                "initial": g0,
                "duration": _duration(step, sw, report),
                "keep_end": "none",
            }
            binding.update(_tween(step, sw, report))
            # A size change keeps the anchored edge in place (bottom / right anchors).
            if gprop == "size:y" and geo.ay == "bottom":
                binding["keep_end"] = "bottom"
            elif gprop == "size:x" and geo.ax == "right":
                binding["keep_end"] = "right"
            elif (gprop == "size:y" and geo.ay == "middle") or (gprop == "size:x" and geo.ax == "center"):
                report.warn("value bar anchored in the middle (grows from the top/left edge)", sw)
            out.append(binding)
    return out


def element_animations(element: dict, node: dict, where: str, report) -> dict:
    """All animations of one element: {"animations": [...], "bindings": [...]}."""
    geo = Geometry(element, node)
    anims, bindings = [], []
    for trigger, steps in element["animations"].items():
        trigger = str(trigger)
        if isinstance(steps, (dict, str)):
            steps = [steps]
        tw = "%s [%s]" % (where, trigger)
        if any(isinstance(s, str) for s in steps):
            report.error("named animations are not supported", "%s: %s" % (tw, steps))
            continue
        try:
            if trigger.startswith("player_") or trigger in settings.PROGRESS_EVENTS:
                bindings += build_bindings(geo, trigger, steps, tw, report)
                report.count("value bindings")
                continue
            fixed = build_fixed(geo, steps, tw, report)
        except (AnimError, ConversionError) as e:
            report.error("animation", str(e))
            continue
        name = settings.CORE_ANIMATION_TRIGGERS.get(trigger, trigger)
        fixed.update({"name": name, "trigger": trigger,
                      "event": trigger not in settings.CORE_ANIMATION_TRIGGERS})
        anims.append(fixed)
        report.count("animations: " + ("core '%s'" % name if not fixed["event"] else "event"))
    return {"animations": anims, "bindings": bindings,
            "font_size_animated": any(t["property"] == "label_settings:font_size"
                                      for a in anims for t in a["tracks"])}
