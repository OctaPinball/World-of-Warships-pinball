"""vpin: drive the virtual machine from a script, the way the MPF Monitor does (2026-12-22).

MPF listens for BCP clients on localhost:5051 (the MPF Monitor connects there). Through it a
client can set switches (`switch?name=..&state=..`), post events (`trigger?name=..`), evaluate
placeholders and subscribe to events, modes, player variables and switch states. This module
is such a client, plus a launcher for the game (GMC window + MPF) and helpers to look at the
DMD frames that scripts/dmd_capture.gd saves.

Run it with the MPF venv python (it reuses MPF's BCP encoder/decoder and Pillow from there):

    python tools/vpin/vpin.py launch            # start GMC (with frame capture) + MPF
    python tools/vpin/vpin.py tap s_start       # press and release a switch
    python tools/vpin/vpin.py run tools/vpin/scenarios/smoke.py
    python tools/vpin/vpin.py stop              # stop what `launch` started

See tools/vpin/README.md for the scenario API and the output files.
"""

from __future__ import annotations

import argparse
import csv
import json
import os
import socket
import subprocess
import sys
import threading
import time
from datetime import datetime
from pathlib import Path

# MPF's own BCP string encoding (typed values like int:5, json:..., url quoting).
from mpf.core.bcp.bcp_socket_client import decode_command_string, encode_command_string

PROJECT = Path(__file__).resolve().parents[2]
OUT = PROJECT / "tools" / "vpin" / "out"            # gitignored: pids, captures, run logs
GODOT = Path(r"E:\MPF\wows\godot\Godot_v4.5-stable_win64.exe")
MPF_EXE = Path(r"E:\MPF\wows\venv\mpf\Scripts\mpf.exe")
BCP_PORT = 5051
TROUGH_SWITCHES = ["s_trough1", "s_trough2", "s_trough3", "s_trough4", "s_trough5"]


def now_str() -> str:
    """Wall clock like the MPF log: 2026-12-22 21:31:28,212"""
    t = datetime.now()
    return t.strftime("%Y-%m-%d %H:%M:%S,") + "%03d" % (t.microsecond // 1000)


class Pin:
    """A BCP connection to the running MPF, with the machine state it reports.

    State kept up to date by a reader thread:
      events       list of (time.time(), name, kwargs) for every MPF event
      modes        names of the running modes (latest mode_list)
      player_vars  {name: value} of the current player
      switches     {name: state}
    """

    def __init__(self, host: str = "localhost", port: int = BCP_PORT, log_path: Path | None = None,
                 verbose: bool = True):
        self.verbose = verbose
        self.events: list[tuple[float, str, dict]] = []
        self.modes: list[str] = []
        self.player_vars: dict = {}
        self.switches: dict = {}
        self._cond = threading.Condition()   # notified on every message
        self._eval_result = None
        self._log = open(log_path, "a", encoding="utf-8") if log_path else None
        self._sock = socket.create_connection((host, port), timeout=5)
        self._sock.settimeout(None)
        self._alive = True
        threading.Thread(target=self._reader, daemon=True).start()
        self.send("hello", version="1.1", controller_name="vpin", controller_version="1")
        for category in ("events", "modes", "player_vars", "switches"):
            self.send("monitor_start", category=category)
        time.sleep(0.5)   # let the initial switch states and mode list arrive

    # ---- low level ---------------------------------------------------------------------------

    def send(self, cmd: str, **kwargs) -> None:
        self._sock.sendall((encode_command_string(cmd, **kwargs) + "\n").encode())

    def _reader(self) -> None:
        buf = b""
        while self._alive:
            try:
                data = self._sock.recv(65536)
            except OSError:
                break
            if not data:
                break
            buf += data
            while b"\n" in buf:
                line, buf = buf.split(b"\n", 1)
                try:
                    cmd, kw = decode_command_string(line.decode("utf-8", "replace"))
                except Exception:   # a message we cannot parse is not fatal for a test
                    continue
                self._handle(cmd, kw)
        self._alive = False
        with self._cond:
            self._cond.notify_all()

    def _handle(self, cmd: str, kw: dict) -> None:
        with self._cond:
            if cmd == "monitored_event":
                self.events.append((time.time(), kw.get("event_name", ""), kw.get("event_kwargs", {}) or {}))
            elif cmd == "mode_list":
                self.modes = [m[0] if isinstance(m, (list, tuple)) else m for m in kw.get("running_modes", [])]
            elif cmd == "mode_start":
                if kw.get("name") not in self.modes:
                    self.modes.append(kw.get("name"))
            elif cmd == "mode_stop":
                if kw.get("name") in self.modes:
                    self.modes.remove(kw.get("name"))
            elif cmd == "player_variable":
                self.player_vars[kw.get("name")] = kw.get("value")
            elif cmd == "switch":
                self.switches[kw.get("name")] = int(kw.get("state", 0))
            elif cmd == "evaluate_placeholder":
                self._eval_result = kw
            self._cond.notify_all()

    def note(self, text: str) -> None:
        """Print and log a line with the wall clock time (to match MPF log and DMD frames)."""
        line = f"{now_str()}  {text}"
        if self.verbose:
            print(line, flush=True)
        if self._log:
            self._log.write(line + "\n")
            self._log.flush()

    def close(self) -> None:
        self._alive = False
        try:
            self._sock.close()
        except OSError:
            pass

    # ---- actions -----------------------------------------------------------------------------

    def sw(self, name: str, state: int) -> None:
        """Set a switch: 1 active, 0 inactive, -1 toggle."""
        self.note(f"switch {name} = {state}")
        self.send("switch", name=name, state=state)

    def tap(self, name: str, hold: float = 0.1, after: float = 0.2) -> None:
        """Press and release a switch (a ball rolling over it, a button press)."""
        self.note(f"tap {name}")
        self.send("switch", name=name, state=1)
        time.sleep(hold)
        self.send("switch", name=name, state=0)
        time.sleep(after)

    def trigger(self, event: str, **kwargs) -> None:
        """Post an MPF event directly (a shortcut to reach a state)."""
        self.note(f"trigger {event} {kwargs or ''}")
        self.send("trigger", name=event, **kwargs)

    def wait(self, seconds: float) -> None:
        time.sleep(seconds)

    def eval(self, placeholder: str, timeout: float = 3):
        """Evaluate an MPF placeholder, e.g. 'current_player.score' or 'mode.hc_multiball.active'."""
        with self._cond:
            self._eval_result = None
        self.send("evaluate_placeholder", placeholder=placeholder)
        with self._cond:
            if not self._cond.wait_for(lambda: self._eval_result is not None or not self._alive, timeout):
                raise TimeoutError(f"no answer for placeholder {placeholder}")
            result = self._eval_result
        if result.get("error"):
            raise ValueError(f"placeholder {placeholder}: {result['error']}")
        return result.get("value")

    # ---- waiting -----------------------------------------------------------------------------

    def mark(self) -> int:
        """Index into self.events: pass it as `since` to wait only for events after this point."""
        with self._cond:
            return len(self.events)

    def wait_event(self, name: str, timeout: float = 10, since: int | None = None, where=None) -> dict:
        """Wait for an MPF event (after `since`, default: from now). Returns its arguments."""
        start = self.mark() if since is None else since

        def found():
            for _, ev, args in self.events[start:]:
                if ev == name and (where is None or where(args)):
                    return args
            return None

        with self._cond:
            ok = self._cond.wait_for(lambda: found() is not None or not self._alive, timeout)
            args = found()
        if not ok or args is None:
            raise TimeoutError(f"event {name} did not come within {timeout}s")
        self.note(f"got event {name}")
        return args

    def wait_mode(self, name: str, active: bool = True, timeout: float = 10) -> None:
        with self._cond:
            ok = self._cond.wait_for(lambda: (name in self.modes) == active or not self._alive, timeout)
        if not ok:
            raise TimeoutError(f"mode {name} did not {'start' if active else 'stop'} within {timeout}s")
        self.note(f"mode {name} {'running' if active else 'stopped'}")

    def saw_event(self, name: str, since: int = 0) -> bool:
        with self._cond:
            return any(ev == name for _, ev, _ in self.events[since:])

    # ---- ball handling (smart_virtual platform) -----------------------------------------------

    def drain(self) -> None:
        """A ball drains: one more trough switch goes active (smart_virtual counts the balls)."""
        # The switch monitor only reports changes, so ask MPF for the current states.
        for s in TROUGH_SWITCHES:
            if not self.eval(f"device.switches.{s}.state"):
                self.note(f"drain -> {s}")
                self.sw(s, 1)
                return
        raise RuntimeError("drain: every trough switch is already active")

    def start_game(self, timeout: float = 15) -> None:
        """Press start and wait for the first ball (ball_started)."""
        since = self.mark()
        self.tap("s_start")
        self.wait_event("ball_started", timeout=timeout, since=since)

    def plunge(self) -> None:
        """Launch the ball from the plunger lane (the player's launch button)."""
        self.tap("s_plunger_button")


# ---- launcher --------------------------------------------------------------------------------

def _port_listening(port: int) -> bool:
    """Is something LISTENING on this TCP port? Asked from netstat, never by connecting:
    GMC takes the first connection on 5050 as MPF and shuts down when it closes."""
    out = subprocess.run(["netstat", "-ano", "-p", "TCP"], capture_output=True, text=True).stdout
    return any(f":{port} " in line and "LISTENING" in line for line in out.splitlines())


def _wait_for(check, seconds: float, what: str, hint: Path) -> None:
    end = time.time() + seconds
    while time.time() < end:
        if check():
            return
        time.sleep(0.5)
    sys.exit(f"{what} did not happen within {seconds:.0f} s; see {hint}")


def launch(capture: bool = True, run_name: str | None = None) -> Path:
    """Start the GMC window (frame capture on) and MPF, both detached. Returns the run folder."""
    if _port_listening(5050) or _port_listening(BCP_PORT):
        sys.exit("A GMC (5050) or MPF (5051) is already running; stop it first.")
    run_dir = OUT / (run_name or datetime.now().strftime("run-%Y%m%d-%H%M%S"))
    run_dir.mkdir(parents=True, exist_ok=True)
    flags = subprocess.CREATE_NEW_PROCESS_GROUP | subprocess.DETACHED_PROCESS
    godot_args = [str(GODOT), "--path", str(PROJECT)]
    if capture:
        godot_args += ["--", f"--dmd-capture={(run_dir / 'frames').as_posix()}"]
    godot_out = run_dir / "godot_stdout.txt"
    godot = subprocess.Popen(godot_args, cwd=PROJECT, creationflags=flags,
                             stdout=open(godot_out, "w"), stderr=subprocess.STDOUT)
    # GMC is the BCP server MPF connects to (port 5050): wait for it before starting MPF.
    _wait_for(lambda: "GMC listening on port" in godot_out.read_text(errors="replace"), 60,
              "GMC start", godot_out)
    # -t: no text UI (the console is not ours). MPF writes its own log to logs/.
    mpf_out = run_dir / "mpf_stdout.txt"
    mpf = subprocess.Popen([str(MPF_EXE), "game", "-t"], cwd=PROJECT, creationflags=flags,
                           stdout=open(mpf_out, "w"), stderr=subprocess.STDOUT)
    _wait_for(lambda: _port_listening(BCP_PORT), 90, "MPF start (BCP port 5051)", mpf_out)
    logs = sorted((PROJECT / "logs").glob("*-mpf-*.log"), key=lambda f: f.stat().st_mtime)
    (OUT / "pids.json").write_text(json.dumps({"godot": godot.pid, "mpf": mpf.pid,
                                               "run_dir": str(run_dir), "started": now_str(),
                                               "mpf_log": str(logs[-1]) if logs else ""}))
    (run_dir / "mpf_log.txt").write_text(str(logs[-1]) if logs else "")
    time.sleep(2)   # attract mode settles
    print(f"running: godot pid {godot.pid}, mpf pid {mpf.pid}, output in {run_dir}")
    return run_dir


def stop() -> None:
    """Stop the processes `launch` started (by their pids, with their child processes)."""
    pids_file = OUT / "pids.json"
    if not pids_file.exists():
        print("nothing to stop (no pids.json)")
        return
    pids = json.loads(pids_file.read_text())
    for key in ("mpf", "godot"):
        subprocess.run(["taskkill", "/PID", str(pids[key]), "/T", "/F"], capture_output=True)
        print(f"stopped {key} (pid {pids[key]})")
    pids_file.unlink()


def current_run_dir() -> Path | None:
    pids_file = OUT / "pids.json"
    return Path(json.loads(pids_file.read_text())["run_dir"]) if pids_file.exists() else None


# ---- DMD frames ------------------------------------------------------------------------------

def read_frames(frames_dir: Path) -> list[dict]:
    """frames.csv rows as {file, wall_time, ms}. Early captures wrote the wall time unquoted,
    so its comma split it into two fields; both forms are read."""
    rows = []
    for rec in csv.reader(open(frames_dir / "frames.csv", encoding="utf-8")):
        if not rec or rec[0] == "file":
            continue
        if len(rec) == 4:                     # file, date time, millis, ms (unquoted form)
            rec = [rec[0], rec[1] + "," + rec[2], rec[3]]
        rows.append({"file": rec[0], "wall_time": rec[1], "ms": rec[2]})
    return rows


def frames_at(run_dir: Path, times: list[str], scale: int = 3, cols: int = 4) -> Path:
    """Sheet of the frames ON SCREEN at the given clock times ('HH:MM:SS,mmm'): for each time
    the last frame saved at or before it."""
    from PIL import Image, ImageDraw

    frames_dir = run_dir / "frames"
    rows = read_frames(frames_dir)
    clock = lambda r: r["wall_time"].split(" ")[1]
    picks = []
    for t in times:
        before = [r for r in rows if clock(r) <= t]
        picks.append((t, before[-1] if before else rows[0]))
    first = Image.open(frames_dir / picks[0][1]["file"])
    w, h = first.width * scale, first.height * scale
    sheet = Image.new("RGB", (cols * (w + 6), ((len(picks) + cols - 1) // cols) * (h + 20)), (40, 40, 40))
    draw = ImageDraw.Draw(sheet)
    for i, (t, r) in enumerate(picks):
        x, y = (i % cols) * (w + 6), (i // cols) * (h + 20)
        img = Image.open(frames_dir / r["file"]).convert("RGB").resize((w, h), Image.NEAREST)
        sheet.paste(img, (x, y))
        draw.text((x + 2, y + h + 3), t, fill=(230, 230, 230))
    out = run_dir / ("at_" + times[0].replace(":", "").replace(",", "") + ".png")
    sheet.save(out)
    print(out)
    return out


def frames_sheet(run_dir: Path, start: str | None = None, end: str | None = None,
                 scale: int = 3, cols: int = 4, out: Path | None = None) -> Path:
    """Contact sheet of the captured frames between two wall-clock times ('HH:MM:SS[,mmm]').

    Each tile is a frame scaled up `scale` times with its time printed under it.
    """
    from PIL import Image, ImageDraw

    frames_dir = run_dir / "frames"
    rows = read_frames(frames_dir)

    def clock(row):   # 'HH:MM:SS,mmm' part of the wall time
        return row["wall_time"].split(" ")[1]

    if start:
        rows = [r for r in rows if clock(r) >= start]
    if end:
        rows = [r for r in rows if clock(r) <= end]
    if not rows:
        raise SystemExit("no frames in that time range")
    first = Image.open(frames_dir / rows[0]["file"])
    w, h = first.width * scale, first.height * scale
    label_h = 14
    n_rows = (len(rows) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * (w + 6), n_rows * (h + label_h + 6)), (40, 40, 40))
    draw = ImageDraw.Draw(sheet)
    for i, r in enumerate(rows):
        img = Image.open(frames_dir / r["file"]).convert("RGB").resize((w, h), Image.NEAREST)
        x, y = (i % cols) * (w + 6), (i // cols) * (h + label_h + 6)
        sheet.paste(img, (x, y))
        draw.text((x + 2, y + h + 1), clock(r), fill=(220, 220, 220))
    out = out or run_dir / f"sheet_{(start or 'start').replace(':', '')}_{(end or 'end').replace(':', '')}.png"
    sheet.save(out)
    print(f"{len(rows)} frames -> {out}")
    return out


# ---- report --------------------------------------------------------------------------------

# Godot output lines that are noise in every run (editor-only plugins, exit cleanup).
GODOT_NOISE = ("Editor plugin is not registered", "editor_plugin.cpp", "ObjectDB instances leaked",
               "resources still in use at exit", "at: cleanup", "at: clear (core/io/resource")


def report(run_dir: Path) -> None:
    """Print what went wrong in a run: Godot / GMC errors and warnings, MPF errors, flashes."""
    godot_out = run_dir / "godot_stdout.txt"
    print(f"== Godot / GMC ({godot_out.name})")
    lines = godot_out.read_text(errors="replace").splitlines() if godot_out.exists() else []
    bad = [l for l in lines if any(k in l for k in ("ERROR", "WARNING", "Unable to", "Unknown", "SCRIPT"))
           and not any(n in l for n in GODOT_NOISE)]
    print("\n".join(bad) if bad else "  nothing")
    log_ref = run_dir / "mpf_log.txt"
    mpf_log = Path(log_ref.read_text().strip()) if log_ref.exists() else None
    if not mpf_log or not mpf_log.exists():
        print("== MPF: log unknown")
        return
    print(f"== MPF errors ({mpf_log.name})")
    errs = [l for l in mpf_log.read_text(errors="replace").splitlines()
            if " : ERROR : " in l or "Traceback" in l]
    print("\n".join(errs[:40]) if errs else "  nothing")
    print("== slide flashes (tools/find_slide_flicker.py)", flush=True)
    subprocess.run([sys.executable, str(PROJECT / "tools" / "find_slide_flicker.py"), str(mpf_log)])


# ---- command line ----------------------------------------------------------------------------

def main() -> None:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("launch", help="start GMC (frame capture) + MPF")
    s.add_argument("--no-capture", action="store_true")
    s.add_argument("--name", help="run folder name under tools/vpin/out")
    sub.add_parser("stop", help="stop what launch started")
    s = sub.add_parser("tap", help="press and release switches")
    s.add_argument("switches", nargs="+")
    s = sub.add_parser("sw", help="set a switch state")
    s.add_argument("name")
    s.add_argument("state", type=int, choices=[-1, 0, 1])
    s = sub.add_parser("trigger", help="post an MPF event")
    s.add_argument("event")
    s = sub.add_parser("eval", help="evaluate placeholders")
    s.add_argument("placeholders", nargs="+")
    sub.add_parser("state", help="print running modes and player variables")
    s = sub.add_parser("run", help="run a scenario file (it gets `pin`)")
    s.add_argument("scenario")
    s = sub.add_parser("report", help="errors, warnings and slide flashes of a run")
    s.add_argument("--run", help="run folder (default: the running one)")
    s = sub.add_parser("sheet", help="contact sheet of captured frames")
    s.add_argument("--run", help="run folder (default: the running one)")
    s.add_argument("--from", dest="start")
    s.add_argument("--to", dest="end")
    s.add_argument("--scale", type=int, default=3)
    s.add_argument("--cols", type=int, default=4)
    s = sub.add_parser("at", help="sheet of the frames on screen at given clock times")
    s.add_argument("times", nargs="+", help="HH:MM:SS,mmm")
    s.add_argument("--run", help="run folder (default: the running one)")
    a = p.parse_args()

    if a.cmd == "launch":
        launch(capture=not a.no_capture, run_name=a.name)
        return
    if a.cmd == "stop":
        stop()
        return
    if a.cmd == "report":
        run_dir = Path(a.run) if a.run else current_run_dir()
        if run_dir is None:
            sys.exit("no run folder given and nothing is running")
        report(run_dir)
        return
    if a.cmd == "at":
        run_dir = Path(a.run) if a.run else current_run_dir()
        if run_dir is None:
            sys.exit("no run folder given and nothing is running")
        frames_at(run_dir, a.times)
        return
    if a.cmd == "sheet":
        run_dir = Path(a.run) if a.run else current_run_dir()
        if run_dir is None:
            sys.exit("no run folder given and nothing is running")
        frames_sheet(run_dir, a.start, a.end, a.scale, a.cols)
        return

    run_dir = current_run_dir()
    pin = Pin(log_path=(run_dir / "vpin_log.txt") if run_dir else None)
    try:
        if a.cmd == "tap":
            for sw_name in a.switches:
                pin.tap(sw_name)
        elif a.cmd == "sw":
            pin.sw(a.name, a.state)
        elif a.cmd == "trigger":
            pin.trigger(a.event)
        elif a.cmd == "eval":
            for ph in a.placeholders:
                print(f"{ph} = {pin.eval(ph)!r}")
        elif a.cmd == "state":
            print("modes:", ", ".join(sorted(m for m in pin.modes if m)))
            for k in sorted(pin.player_vars):
                print(f"  {k} = {pin.player_vars[k]!r}")
        elif a.cmd == "run":
            code = Path(a.scenario).read_text(encoding="utf-8")
            pin.note(f"=== scenario {a.scenario}")
            exec(compile(code, a.scenario, "exec"), {"pin": pin, "__name__": "__vpin__"})
            pin.note(f"=== scenario {a.scenario} done")
        time.sleep(0.3)   # let the last messages go out
    finally:
        pin.close()


if __name__ == "__main__":
    main()
