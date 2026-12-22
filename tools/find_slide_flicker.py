"""Find slide flicker candidates in an MPF log.

GMC posts ``slide_<name>_active`` / ``_inactive`` back to MPF over BCP whenever the top of the
slide stack changes, and MPF logs every one of them. A slide that becomes active and then
inactive again after only a few tens of milliseconds was on screen for a flash: that is the
"lower slide shows for an instant during a hand-over" bug (see docs/gmc-slide-stacking.md).

Two kinds are reported:

* FLASH  -- active for 5 ms .. ``--max-ms`` (default 300). Visible on the DMD. Typical cause: the
  new slide arrives in a *later* event than the removal of the old one (expire racing a show,
  or ``slide_X_removed`` -> mode stop -> ``clear``).
* BLIP   -- active for < 5 ms, i.e. inside one BCP message (log timestamps jitter by 1-2 ms). Not visible (one frame), but the
  ``slide_<name>_active`` event is still posted and can restart shows. Typical cause: a
  ``remove`` listed before the ``play`` in the same slide_player event.

Usage (any python, standard library only):

    python tools/find_slide_flicker.py                 # newest logs/*-mpf-*.log
    python tools/find_slide_flicker.py logs/<file>.log --max-ms 500
"""

import argparse
import glob
import os
import re
import sys
from datetime import datetime

# 2026-12-22 02:35:32,036 : INFO : EventManager : Event: ======'slide_x_active'====== Args={...}
LINE_RE = re.compile(
    r"^(\d{4}-\d\d-\d\d \d\d:\d\d:\d\d,\d{3}) : \w+ : EventManager : "
    r"Event: ======'slide_(?P<slide>[a-z0-9_]+)_(?P<what>active|inactive)'====== Args=(?P<args>.*)$"
)


def newest_mpf_log():
    logs = glob.glob(os.path.join("logs", "*-mpf-*.log"))
    if not logs:
        sys.exit("no logs/*-mpf-*.log found; pass a log file")
    return max(logs, key=os.path.getmtime)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("log", nargs="?", help="MPF log file (default: newest logs/*-mpf-*.log)")
    ap.add_argument("--max-ms", type=int, default=300, help="report slides active at most this long (default 300)")
    opts = ap.parse_args()

    path = opts.log or newest_mpf_log()
    print(f"log: {path}\n")

    active_since = {}  # slide name -> (time, line number, how it became active)
    hits = 0
    with open(path, encoding="utf-8", errors="replace") as f:
        for lineno, line in enumerate(f, 1):
            m = LINE_RE.match(line.rstrip("\n"))
            if not m:
                continue
            t = datetime.strptime(m.group(1), "%Y-%m-%d %H:%M:%S,%f")
            slide = m.group("slide")
            if m.group("what") == "active":
                # A play carries 'cmd': 'slides_play'; a slide uncovered by a removal does not.
                how = "played" if "'slides_play'" in m.group("args") else "uncovered"
                active_since[slide] = (t, lineno, how)
                continue
            if slide not in active_since:
                continue
            t0, line0, how = active_since.pop(slide)
            ms = (t - t0).total_seconds() * 1000
            if ms > opts.max_ms:
                continue
            kind = "BLIP " if ms < 5 else "FLASH"
            hits += 1
            print(f"{kind} {ms:6.0f} ms  {slide:<32} {how:<9}  lines {line0}-{lineno}  ({m.group(1)})")

    if not hits:
        print(f"no slide was active for <= {opts.max_ms} ms")


if __name__ == "__main__":
    main()
