"""Plays the shot made animations of the modes one after another, for the user to watch on the
real panel (and in the GMC window). Each mode runs in a fresh game (vpin launch -> the mode's
scenario -> vpin stop), then it waits for a key: Enter = next mode, r = again, q = quit.

Run with the MPF venv python, from the project folder:
    & "E:\\MPF\\wows\\venv\\mpf\\Scripts\\python.exe" tools\\vpin\\showcase.py            # mode_2 .. mode_9
    & "E:\\MPF\\wows\\venv\\mpf\\Scripts\\python.exe" tools\\vpin\\showcase.py mode_7 mode_9

The scenarios' own output goes to tools/vpin/out/showcase_<time>.log, not to the screen.
"""
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parents[1]
VPIN = [sys.executable, str(HERE / "vpin.py")]

# What the user sees in each mode (Hungarian, for the user).
MODES = {
    "mode_2": "DEF. AA – bumperenként egy bombázó lelövése, 4 hullám × 5 gép, a 20. után finálé",
    "mode_3": "FIGHTER – felszállás, üldözés, célkereszt (3 lövés), majd a lelövés (SKY CLEAR)",
    "mode_4": "SMOKE – füstgránát-töltés 3×, a 4. lövésre SMOKE READY",
    "mode_5": "ENGINE – gépteleráf 3×, a 4. lövésre FLANK SPEED",
    "mode_6": "SONAR – szonár 3×, a 4. lövésre a víz alatti felfedés",
    "mode_7": "TORPEDO – torpedótöltés 3× (TORPEDO LOADED), a 4. lövésre a hajórobbantó finálé",
    "mode_8": "RADAR – radar 3×, a 4. lövésre ENEMY SPOTTED",
    "mode_9": "SHELL – lövedéktöltés 3× (SHELL LOADED); a 4., citadella-finálé még nincs meg",
}


def game_running() -> bool:
    """True if something listens on the GMC (5050) or MPF (5051) port. Reads netstat only:
    connecting to 5050 would make GMC quit."""
    out = subprocess.run(["netstat", "-ano", "-p", "TCP"], capture_output=True, text=True).stdout
    return any(("LISTENING" in l) and (":5050 " in l or ":5051 " in l) for l in out.splitlines())


def play(mode: str, log) -> None:
    stamp = time.strftime("%H%M%S")
    print(f"\n=== {mode}: {MODES.get(mode, '')}")
    print("    indul a játék (kb. 15 mp)...", flush=True)
    for args in (["launch", "--name", f"{stamp}_showcase_{mode}"],
                 ["run", str(HERE / "scenarios" / f"{mode}.py")]):
        log.write(f"\n##### {mode}: {' '.join(args)}\n")
        log.flush()
        if args[0] == "run":
            print("    most figyeld a panelt!", flush=True)
        r = subprocess.run(VPIN + args, cwd=PROJECT, stdout=log, stderr=subprocess.STDOUT)
        if r.returncode != 0:
            print(f"    hiba ({args[0]}), részletek: {log.name}")
            break
    subprocess.run(VPIN + ["stop"], cwd=PROJECT, stdout=log, stderr=subprocess.STDOUT)
    time.sleep(3)   # let the ports close before the next launch


def main() -> None:
    modes = sys.argv[1:] or list(MODES)
    unknown = [m for m in modes if not (HERE / "scenarios" / f"{m}.py").exists()]
    if unknown:
        sys.exit(f"nincs ilyen scenario: {', '.join(unknown)}")
    if game_running():
        sys.exit("Már fut egy játék (5050/5051 port). Zárd be, aztán indítsd újra ezt.")
    log_path = HERE / "out" / f"showcase_{time.strftime('%H%M%S')}.log"
    log_path.parent.mkdir(exist_ok=True)
    with open(log_path, "w", encoding="utf-8") as log:
        i = 0
        while i < len(modes):
            play(modes[i], log)
            nxt = modes[i + 1] if i + 1 < len(modes) else None
            prompt = f"Enter = tovább ({nxt})" if nxt else "Enter = vége"
            answer = input(f"    {prompt}, r = még egyszer, q = kilépés: ").strip().lower()
            if answer == "q":
                break
            if answer != "r":
                i += 1
    print("Kész.")


if __name__ == "__main__":
    main()
