# Shared geometry, palette and timing of the mode_5 shot made scenes (idea 5A, engine order
# telegraph). Used by m5_draw.py (the Aseprite layers) and build_m5.py (the design scenes).
import math

W, H, FPS = 128, 32, 25

# palette (art/palette/wows_dmd.gpl), RGBA
K = (0, 0, 0, 255); WHITE = (255, 255, 255, 255)
G1, G2, G3, G4, G5, G6, G7, G8, G9, G10 = [(v, v, v, 255) for v in (36, 53, 71, 89, 107, 127, 147, 168, 187, 214)]
ST0, ST1, ST2, ST3, ST4 = (59, 85, 94, 255), (72, 102, 113, 255), (93, 131, 147, 255), (137, 177, 179, 255), (212, 232, 236, 255)
RED = (255, 37, 0, 255); YELLOW = (255, 204, 0, 255); ORANGE = (255, 132, 0, 255)
CYAN = (0, 255, 255, 255); BRASS = (200, 160, 64, 255); DBRASS = (155, 97, 21, 255)
FOAM = (169, 209, 218, 255)
# 2026-12-28 the palette became panel-safe (tools/art/panel_palette.py) and the art / scenes were
# recoloured with its OLD_TO_NEW map; map the names above the same way, so a rebuild keeps the
# current colours.
import os as _os, sys as _sys
_sys.path.insert(0, _os.path.join("E:/MPF/wows/wows-dev/World-of-Warships-pinball", "tools", "art"))
from panel_palette import recolour as _recolour
_new = lambda c: tuple(_recolour(c)) + (255,)
K, WHITE, G1, G2, G3, G4, G5, G6, G7, G8, G9, G10 = map(_new, (K, WHITE, G1, G2, G3, G4, G5, G6, G7, G8, G9, G10))
ST0, ST1, ST2, ST3, ST4 = map(_new, (ST0, ST1, ST2, ST3, ST4))
RED, YELLOW, ORANGE, CYAN, BRASS, DBRASS, FOAM = map(_new, (RED, YELLOW, ORANGE, CYAN, BRASS, DBRASS, FOAM))
# the panel sea tones (panel level, C7 curve: 4-6 / 8-10 / 15-18 / 34-39)
SEA_DEEP, SEA_DARK, SEA, SEA_LIGHT = (0, 110, 120, 255), (0, 135, 145, 255), (0, 165, 175, 255), (0, 210, 220, 255)

# ---------------------------------------------------------------- the telegraph
PIV = (64, 30); RX, RY = 52, 27
ORDERS = ['slow', 'half', 'full', 'flank']
EDGES = [168, 130, 90, 50, 12]                    # window borders, degrees (180 = left)
# the pointer spritesheet: frame i points at 180 - 5 i degrees (32 frames: 180 .. 25)
PTR_STEP, PTR_FRAMES = 5, 32
POS = {'rest': 0, 'slow': 6, 'half': 14, 'full': 22, 'flank': 30}   # pointer frames (150/110/70/30 deg)
BELL = (6, 2)                                     # bell top-left corner

def ptr_angle(frame):
    return 180 - PTR_STEP * frame

def ell(a, r):
    a = math.radians(a)
    return PIV[0] + r * RX * math.cos(a), PIV[1] - r * RY * math.sin(a)

def telegraph_track(frm, to, n_hold, total, ring_period, shake_px):
    """One dict per frame of the telegraph shot: pointer frame, which window shows how, bell, shake.
    hold, 4 accelerating swing frames, 1 frame overshoot, slam (2 white frames, then lit)."""
    a, b = POS[frm], POS[to]
    d = b - a
    swing = [a + round(d * u * u) for u in (0.25, 0.5, 0.75)] + [b]
    slam = n_hold + 5
    out = []
    for f in range(total):
        if f < n_hold: p = a
        elif f < n_hold + 4: p = swing[f - n_hold]
        elif f == n_hold + 4: p = b + 1
        else: p = b
        ring = f >= slam and (f - slam) % (2 * ring_period) < ring_period
        sh = (0, 0)
        if slam <= f < slam + 5:
            k = f - slam
            sh = (shake_px if k % 2 == 0 else -shake_px, (shake_px // 2) if k % 2 == 0 else 0)
        out.append(dict(ptr=p, prev=f < slam and frm != 'rest', new=f >= slam, new_white=slam <= f < slam + 2,
                        ring=ring, bell_dx=1 if ring and f % 2 else 0, shake=sh))
    return out

# ---------------------------------------------------------------- the engine room
ENGINE_W = 53                                     # the engine fills x 0..52
ENGINE_FPS = {1: 8, 2: 14, 3: 24}
TEXT_X, TEXT_W = 53, 75                           # the text block, centred in x 53..127

# ---------------------------------------------------------------- the race
SEA_DY = 5                                        # m7f_sea's surface row 21 -> 26: more sky for the text
# 2027-01-01 (user, on the panel: the ship did not stand out from the water): mode_5 has its own,
# one step darker sea, m5_sea (art/m5_sea.aseprite), drawn at its final place (surface row 26):
# m7f_sea's rows 21..26 with sea -> sea dark (body), sea light -> sea (crest), sea deep stays
# (the dashes). Hull grey light (panel 29) vs the body (8-10): ~3x instead of ~1.6x.
SEA_REMAP = {SEA[:3]: SEA_DARK, SEA_LIGHT[:3]: SEA}
WATER = 21 + SEA_DY                               # the sea surface row
SHIP_Y = WATER - 13                               # m4_destroyer's waterline row 13 on the surface
FX_OX = 50                                        # m5_ship_fx canvas: the ship (ref) sits at x 50
SEA_SPEED, LINE_SPEED = 3, 10                     # px per frame
SPEED_LINES = [(14, 18, 0, ST4), (17, 10, 70, ST3), (20, 22, 30, WHITE), (23, 12, 110, ST3),
               (16, 14, 140, ST2), (22, 8, 90, ST4), (19, 16, 160, ST2), (24, 6, 50, ST3),
               (12, 8, 20, ST2), (0, 10, 120, ST2)]   # y, length, start x, colour
ENTER = [-58, -30, -8, 8, 18, 24, 28, 31, 32, 31, 30]  # ease out + 1 px overshoot

def ship_x(g):
    if g < len(ENTER): return ENTER[g]
    if g < 34: return 30
    return 30 + int(((g - 34) * 0.9) ** 2)        # pulls away to the right

def line_x(x0, g):
    return (x0 - g * LINE_SPEED) % 176 - 24

# ---------------------------------------------------------------- timing
LOAD_FRAMES, LOAD_CUT = 75, 30                    # 3.0 s; the telegraph 0 .. 1.2 s
READY_FRAMES, READY_CUT = 93, 18                  # 3.72 s (COMPLETED cuts it at ~3.5 s; the extra 0.2 s keep
                                                  # the sea moving until the COMPLETED slide is on screen); the telegraph 0 .. 0.72 s
TITLE_G, VALUE_G = 12, 46                         # race frames: FLANK SPEED in, the value from

def blink(k):
    """0.12 s on / 0.12 s off from the first frame (k = frames since the value appeared)."""
    return k % 6 < 3
