# Shared geometry and timing for the mode_4 (SMOKE GENERATOR) shot made drafts, idea 4A
# (storyboard 2026-12-27). Used by m4_draw.py (the layers), anim_m4.py (preview from the
# exported layers) and build_m4.py (the Godot design scenes), so all three agree to the pixel.
import math

FPS = 25
W, H = 128, 32

# palette (art/palette/wows_dmd.gpl), RGBA
K = (0, 0, 0, 255); WHITE = (255, 255, 255, 255)
G1, G2, G3, G4, G5, G6, G7, G8, G9, G10 = [(v, v, v, 255) for v in (36, 53, 71, 89, 107, 127, 147, 168, 187, 214)]
ST0, ST1, ST2, ST3 = (59, 85, 94, 255), (72, 102, 113, 255), (93, 131, 147, 255), (137, 177, 179, 255)
RED = (255, 37, 0, 255); DRED = (194, 0, 0, 255); YELLOW = (255, 204, 0, 255)
CYAN = (0, 255, 255, 255); GREEN = (0, 255, 0, 255); BRASS = (200, 160, 64, 255)

# ---------------------------------------------------------------- m4_load (shots 1-3), 75 frames
LOAD_FRAMES = 75
WHEEL_END = 12              # frames 0..11: the wheel turns one 22.5 degree step per frame
NEEDLE = {12: 1, 13: 2, 14: 4, 15: 4}   # needle layer per frame (1 rest, 2 mid, 4 overshoot, 3 red)
PUFF_START = 18             # 0.72 s: hiss + puff (12 frames), 1 px shake for 2 frames
CUT = 30                    # 1.20 s: cut to the canister rack
FILL_START = 31             # the new canister fills, 20 frames
FULL = 51                   # 2.04 s: full: 2 white frames, the count flips, the value blinks
SLIDE = {30: 48, 31: 36, 32: 24, 33: 12, 34: -1}   # text x offset per frame (1 px overshoot)

def needle_layer(f):
    if f < 12: return 1
    return NEEDLE.get(f, 3)

def blink(k):               # 0.12 s on, 0.12 s off, from the first frame
    return (k // 3) % 2 == 0

TANK = (6, 9, 58, 27)
GAUGE = (24, 18, 6)
WHEEL = (68, 8, 6)
NOZ = 86
CANS = [6, 16, 26, 36]      # canister left x, 7 px wide, body y 7..26

# ---------------------------------------------------------------- m4_ready (shot 4), 87 frames
READY_FRAMES = 87
SMOKE_FRAMES = 41           # the smoke screen spritesheet: frames 0..40, then it holds;
                            # the ship is hidden from then on (covered)
LOCK_LOST = 25              # 1.00 s: the cloud rolls over everything, the lock breaks
SEARCH_START = 38           # 1.52 s: the reticle searches
LOST = 58                   # 2.32 s: SMOKE SCREEN SET + value, the smoke darkens
READY = 73                  # unused since 2026-12-27 (was SMOKE READY after TARGET LOST)
SHIP_Y = 10                 # the ship sprite (58 x 16) top; waterline at y 22
RET_C = (11, 9)             # reticle sprite (23 x 19): its centre pixel

def ship_x(t):              # the ship sprite's left x: enters left, slows down a little
    return round(-58 + 128 * (1 - (1 - min(t, 1.5) / 1.5) ** 1.3))

def ship_bob(f):
    return 1 if (f // 6) % 2 else 0

SEARCH = [(38, 64, 15), (41, 92, 12), (47, 34, 17), (52, 76, 19), (58, 76, 19)]

def search_pos(f):
    for (f0, x0, y0), (f1, x1, y1) in zip(SEARCH, SEARCH[1:]):
        if f0 <= f < f1:
            u = min(1.0, (f - f0) / 2.5)                     # fast hop (3 frames), then hold
            return round(x0 + (x1 - x0) * u), round(y0 + (y1 - y0) * u)
    return SEARCH[-1][1:]

def reticle_track():
    """Per frame of m4_ready: (state, x, y) of the reticle centre; state closed / open / None."""
    out, lock = [], None
    for f in range(READY_FRAMES):
        t = f / FPS
        sx = ship_x(t); target = (sx + 40, SHIP_Y + 3 + ship_bob(f))
        if f < LOCK_LOST:
            lock = target if lock is None else (lock[0] + (target[0] - lock[0]) * 0.5, lock[1] + (target[1] - lock[1]) * 0.5)
            out.append(("closed", round(lock[0]), round(lock[1])) if f >= 4 else (None, 0, 0))
        elif f < SEARCH_START:                                # lock broken: open, blinking, drifting
            u = (f - LOCK_LOST) / (SEARCH_START - LOCK_LOST)
            out.append(("open", round(lock[0]) + round(u * 4), round(lock[1])) if f % 4 < 3 else (None, 0, 0))
        elif f < LOST:
            x, y = search_pos(f)
            out.append(("open", x, y) if f % 6 < 4 else (None, x, y))
        else:
            out.append((None, 0, 0))
    return out

# puffs for the smoke screen: (start s, x, y, size)
def puffs():
    p = []
    for k in range(34):                     # dropped at the stern every 2 frames
        ts = k * 2 / FPS
        p.append((ts, ship_x(ts) + 1, 19, 1.0))
    import random
    r = random.Random(4)
    for k in range(18):                     # after 0.9 s the cloud rolls on over everything
        ts = 0.9 + k * 0.04
        p.append((ts, -6 + k * 9 + r.randint(-3, 3), r.randint(12, 28), 1.4))
    for ts, x, y in ((1.40, 104, 8), (1.48, 118, 11), (1.52, 126, 16)):   # the last of the ship
        p.append((ts, x, y, 1.2))
    for k in range(10):                     # thick over the ship, low down to the sea too
        ts = 1.16 + k * 0.04
        p.append((ts, 66 + k * 6 + r.randint(-2, 2), (10, 22, 16, 6, 20)[k % 5], 1.3))
    p.sort()
    return p
