"""Tests for the mpf-mc animation -> Godot track rules (phase 2). Plain unittest:

    E:\\MPF\\wows\\venv\\mpf\\Scripts\\python.exe -m unittest discover -s tools\\mpf_yaml_import\\tests -v
"""

import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))

from mpf_yaml import settings                                       # noqa: E402
from mpf_yaml.animations import element_animations                  # noqa: E402
from mpf_yaml.report import Report                                  # noqa: E402


def keys(result, prop, anim=0):
    track = next(t for t in result["animations"][anim]["tracks"] if t["property"] == prop)
    return track["keys"]


class TimingTests(unittest.TestCase):
    # super_timer_add_widget (hc_multiball_super.yaml), the most complex block.
    ELEMENT = {
        "type": "text", "text": "+5", "style": "medium", "opacity": 0, "x": 64, "y": 16,
        "animations": {"add_to_slide": [
            {"property": "opacity", "value": 2, "duration": "0.3s", "easing": "in_cubic"},
            {"property": "y", "value": 4, "relative": True, "duration": "0.3s", "timing": "with_previous"},
            {"property": "font_size", "value": 12, "duration": "0.2s", "timing": "with_previous"},
            {"property": "font_size", "value": 7, "duration": "0.1s", "timing": "after_previous"},
            {"property": "opacity", "value": 0, "duration": "0.6s", "timing": "after_previous"},
            {"property": "y", "value": 8, "relative": True, "duration": "0.6s", "timing": "with_previous"},
        ]},
    }
    NODE = {}

    def setUp(self):
        self.report = Report()
        self.result = element_animations(self.ELEMENT, self.NODE, "test", self.report)

    def test_core_name_and_length(self):
        anim = self.result["animations"][0]
        self.assertEqual(anim["name"], "created")       # add_to_slide -> GMC created
        self.assertFalse(anim["event"])
        self.assertFalse(anim["loop"])
        self.assertAlmostEqual(anim["length"], 1.0)    # 0.3 + 0.1 (waits for all) + 0.6

    def test_after_previous_waits_for_all_simultaneous_steps(self):
        # the second font step starts at 0.3 (after the 0.3 s opacity), not at 0.2
        self.assertEqual(keys(self.result, "label_settings:font_size"),
                         [[0.0, 8.0, 1.0], [0.2, 12.0, 1.0], [0.3, 12.0, 1.0], [0.4, 8.0, 1.0]])
        # (the yaml says 7; Minecraftia's smallest native size is 8: settings.NATIVE_FONT_SIZES)

    def test_opacity_clamped_and_eased(self):
        self.assertEqual(keys(self.result, "modulate:a"),
                         [[0.0, 0.0, 3.0], [0.3, 1.0, 1.0], [0.4, 1.0, 1.0], [1.0, 0.0, 1.0]])
        self.assertIn("opacity outside 0..1 (clamped)", self.report.notes)

    def test_relative_y_moves_up_in_godot(self):
        ys = [k[1] for k in keys(self.result, "position:y")]
        self.assertEqual([ys[1] - ys[0], ys[3] - ys[0]], [-4.0, -12.0])   # MPF +y = Godot -y

    def test_font_size_flag(self):
        self.assertTrue(self.result["font_size_animated"])


class LoopAndEventTests(unittest.TestCase):
    def test_repeat_loops(self):
        element = {"type": "text", "text": "X", "x": 10, "y": 10, "animations": {"add_to_slide": [
            {"property": "opacity", "value": 0, "duration": "0.1s", "easing": "in_out_expo"},
            {"property": "opacity", "value": 1, "duration": "0.1s", "repeat": True}]}}
        anim = element_animations(element, {}, "t", Report())["animations"][0]
        self.assertTrue(anim["loop"])
        self.assertAlmostEqual(anim["length"], 0.2)
        self.assertEqual(anim["tracks"][0]["keys"][0][2], settings.EASING_TRANSITIONS["in_out_expo"])

    def test_event_trigger_keeps_its_name(self):
        element = {"type": "image", "image": "x", "x": 0, "y": 0,
                   "animations": {"fade_out_super_screen": {"property": "opacity", "value": 0, "duration": "0.6s"}}}
        anim = element_animations(element, {"frame_size": [10, 10]}, "t", Report())["animations"][0]
        self.assertEqual(anim["name"], "fade_out_super_screen")
        self.assertTrue(anim["event"])

    def test_rectangle_height_keeps_bottom(self):
        element = {"type": "rectangle", "x": 0, "y": 0, "anchor_x": "left", "anchor_y": "bottom",
                   "width": 10, "height": 30,
                   "animations": {"add_to_slide": [{"property": "height", "value": 0, "duration": "3s"}]}}
        result = element_animations(element, {"size": [10, 30]}, "t", Report())
        self.assertEqual([k[1] for k in keys(result, "size:y")], [30.0, 0.0])
        self.assertEqual([k[1] for k in keys(result, "position:y")], [2.0, 32.0])   # top moves down


class BindingTests(unittest.TestCase):
    def test_player_var_height(self):
        element = {"type": "rectangle", "x": 1, "y": 1, "anchor_x": "left", "anchor_y": "bottom",
                   "width": 30, "height": 30,
                   "animations": {"player_dmg_con_timer_display": [
                       {"property": "height", "relative": False, "value": "(value)"}]}}
        report = Report()
        b = element_animations(element, {"size": [30, 30]}, "t", report)["bindings"][0]
        self.assertEqual((b["variable"], b["property"], b["factor"], b["offset"], b["keep_end"]),
                         ("dmg_con_timer_display", "size:y", 1.0, 0.0, "bottom"))
        self.assertEqual(b["duration"], settings.DEFAULT_STEP_DURATION)

    def test_progress_event_is_a_function_of_the_variable(self):
        # m1_square #3: a 1 px line, y 31 (top of a 16 px bar), -4 per advance, need starts at 4
        element = {"type": "rectangle", "x": 16, "y": 31, "anchor_x": "left", "anchor_y": "bottom",
                   "width": 16, "height": 1,
                   "animations": {"advance_m1_progress": [{"property": "y", "relative": True, "value": -4}]}}
        b = element_animations(element, {"size": [16, 1]}, "t", Report())["bindings"][0]
        self.assertEqual(b["variable"], "m1_shot_need")
        top = lambda need: need * b["factor"] + b["offset"]
        self.assertEqual([top(4), top(3), top(0)], [0.0, 4.0, 16.0])

    def test_progress_bar_empties_fully_whatever_the_start(self):
        # m10_square #2: 16 px bar, the yaml says -4 per hit, but m10 starts at 1
        element = {"type": "rectangle", "x": 16, "y": 16, "anchor_x": "left", "anchor_y": "bottom",
                   "width": 16, "height": 16,
                   "animations": {"advance_m10_progress": [{"property": "height", "relative": True, "value": -4}]}}
        b = element_animations(element, {"size": [16, 16]}, "t", Report())["bindings"][0]
        height = lambda need: need * b["factor"] + b["offset"]
        self.assertEqual([height(1), height(0)], [16.0, 0.0])


if __name__ == "__main__":
    unittest.main()
