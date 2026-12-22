"""Unit tests for the per-slide z rule (mpf_yaml/z_levels.py).

    E:\\MPF\\wows\\venv\\mpf\\Scripts\\python.exe -m unittest discover -s tools\\mpf_yaml_import\\tests
"""

import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

from mpf_yaml.z_levels import Groups, level_map  # noqa: E402


class LevelMapTest(unittest.TestCase):
    def test_zero_stays_zero(self):
        self.assertEqual(level_map([0, 0]), {0: 0})
        self.assertEqual(level_map([0, 110])[0], 0)

    def test_single_value_goes_to_50(self):
        self.assertEqual(level_map([110, 110]), {0: 0, 110: 50})

    def test_ten_apart_around_50(self):
        self.assertEqual(level_map([200, 100]), {0: 0, 100: 50, 200: 60})
        self.assertEqual(level_map([1, 2, 3]), {0: 0, 1: 40, 2: 50, 3: 60})
        self.assertEqual(sorted(level_map(range(1, 10)).values())[1:], list(range(10, 100, 10)))

    def test_five_apart_above_nine_levels(self):
        # high_caliber: 10 levels -> 30..75, 100 is never used
        values = [100, 110, 120, 150, 200, 300, 320, 350, 400, 500]
        self.assertEqual([level_map(values)[v] for v in values], list(range(30, 80, 5)))

    def test_order_kept_and_idempotent(self):
        values = [80, 90, 100, 110, 115, 120, 200, 220]
        first = level_map(values)
        new = [first[v] for v in values]
        self.assertEqual(new, sorted(new))
        self.assertEqual(level_map(new), {0: 0, **{v: v for v in new}})

    def test_too_many_levels(self):
        with self.assertRaises(ValueError):
            level_map(range(1, 21))


class GroupsTest(unittest.TestCase):
    def test_join(self):
        g = Groups()
        for name in ("a", "b", "c", "d"):
            g.add(name)
        g.join("a", "c")
        g.join("c", "x")
        self.assertEqual(g.groups(), [["a", "c", "x"], ["b"], ["d"]])


if __name__ == "__main__":
    unittest.main()
