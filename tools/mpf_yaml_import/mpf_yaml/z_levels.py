"""Per-slide z levels: the shared rule behind normalize_z.py and the yaml export.

Why this exists
---------------
GMC keeps every slide of the stack on screen, and Godot's z_index is global to the
canvas: a widget with z 220 on a LOWER slide draws above the background (z 0) of the
slide on top of it. The fix (decision 2026-12-22) is a z band per slide: a display
script gives each slide root z = 100 * (its place in the stack), and with
z_as_relative every element of the slide adds its own z to that. So inside one slide
the effective z of everything must stay in 0..99.

The rule (decided with the user, 2026-12-22)
--------------------------------------------
* The z values are looked at per GROUP: one slide with all of its widgets. Slides that
  show the same shared widget are one group, so the widget keeps its place on all of
  them (e.g. the capture letters on captured/capturing/capturing_6).
* 0 stays 0: the bottom level (elements without z, the black background).
* The other distinct values are ranked and spread around 50, 10 apart:
  1 value -> 50, 2 -> 50 60, 3 -> 40 50 60, ... 9 -> 10 .. 90.
* More than 9 levels: 5 apart instead (values may end in 5): 10 -> 30 .. 75, and up to
  19 levels still fit in 5 .. 95.
* 100 is never used (the next slide's band starts there).
"""

BAND = 100          # one slide's band: effective z must be 0 <= z < BAND
CENTER = 50


def level_map(values) -> dict:
    """Return {old z: new z} for the z values of one group.

    `values` may contain duplicates and 0; the result maps every given value.
    Raises ValueError if the group has too many distinct levels to fit the band.
    """
    nonzero = sorted({int(v) for v in values if int(v) != 0})
    n = len(nonzero)
    mapping = {0: 0}
    if n == 0:
        return mapping
    step = 10 if n <= 9 else 5
    # Start so that the levels sit around CENTER; with an even count the extra level
    # goes above it (2 -> 50 60, 4 -> 40..70).
    start = CENTER - step * ((n - 1) // 2)
    new_values = [start + i * step for i in range(n)]
    if new_values[0] <= 0 or new_values[-1] >= BAND:
        raise ValueError("%d distinct z levels do not fit into 1..%d" % (n, BAND - 1))
    mapping.update(zip(nonzero, new_values))
    return mapping


class Groups:
    """A tiny union-find: put names together, then read the groups back."""

    def __init__(self):
        self._parent = {}

    def add(self, name):
        self._parent.setdefault(name, name)

    def _find(self, name):
        self.add(name)
        while self._parent[name] != name:
            self._parent[name] = self._parent[self._parent[name]]  # path halving
            name = self._parent[name]
        return name

    def join(self, a, b):
        ra, rb = self._find(a), self._find(b)
        if ra != rb:
            self._parent[max(ra, rb)] = min(ra, rb)  # deterministic root

    def groups(self) -> list:
        """Every group as a sorted list of names, the groups sorted too."""
        result = {}
        for name in self._parent:
            result.setdefault(self._find(name), []).append(name)
        return sorted(sorted(g) for g in result.values())
