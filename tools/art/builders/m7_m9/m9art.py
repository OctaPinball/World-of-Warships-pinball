# mode_9 load art, second pass (2026-12-27), in the style of the finished mode_7 pieces.
# Writes full-canvas PNGs named <file>__<layer>.png into OUT:
#   m9_breech: the gun breech in section (static: loading tray, breech ring, chamber, barrel,
#     recoil cylinder, cradle, deck, lamp housing), m9_breech_shell (the shell at its rammed
#     position), m9_powder (two powder bags rammed behind it), m9_rammer (chain rammer at the END
#     of its longest stroke: head against the rammed shell), m9_breech_block_open/_mid/_closed
#     (sliding block, drops below the bore), m9_breech_light_on.
#   m9_shell: the 22x7 shell alone (m9_shell.aseprite).
#   m9_turret_top: the triple turret from above with the roof cut away: three gun compartments,
#     each breech with an empty chamber; m9_turret_shell_1..3 (shell in the chamber, gun 1 = top)
#     and m9_turret_lamp_1..3 (lamp at the muzzle end), as in m7_launcher_top.
import math, os, sys
sys.path.insert(0, os.path.dirname(__file__))
from px import Canvas, step

OUT = sys.argv[1]
os.makedirs(OUT, exist_ok=True)


def save(f, layer, c):
    c.image().save(os.path.join(OUT, f"{f}__{layer}.png"))


# ------------------------------------------------------------------ the shell (22 x 7)
BODY = [9, 11, 10, 8, 7, 5, 4]                    # rows top -> bottom (lit from above)
RNG = {0: (1, 5), 16: (1, 5), 17: (1, 5), 18: (1, 5), 19: (2, 4), 20: (2, 4), 21: (3, 3)}


def shell(c, x0, y0):
    """Draw the shell with its base at (x0, y0) (top-left of the 22x7 box), nose to the right."""
    for x in range(22):
        r0, r1 = RNG.get(x, (0, 6))
        for r in range(r0, r1 + 1):
            col = BODY[r]
            if x == 0:
                col = step(col, -2)                      # base
            elif x in (2, 3):
                col = [34, 32, 34, 34, 33, 33, 23][r]     # copper driving band
            elif x in (11, 12):
                col = [26, 26, 25, 25, 24, 24, 23][r]     # red identification band
            elif x >= 14:
                col = step(col, 1)                       # ballistic cap, lighter
            c.set(x0 + x, y0 + r, col)
    c.set(x0 + 4, y0 + 1, 12)                            # glint behind the band
    c.set(x0 + 15, y0 + 1, 12); c.set(x0 + 16, y0 + 1, 12)
    c.set(x0 + 21, y0 + 3, 12)                           # tip
    c.set(x0 + 13, y0 + 0, 9); c.set(x0 + 13, y0 + 6, 4)  # cap seam
    c.set(x0 + 13, y0 + 3, 7)


s = Canvas(22, 7)
shell(s, 0, 0)
save("m9_shell", "m9_shell", s)

# ------------------------------------------------------------------ breech close-up geometry
BORE_TOP, BORE_BOT = 13, 19          # shell rows (bottom row 19 sits on row 20)
CH_TOP = 12                          # chamber ceiling (the chamber is one row taller than the bore)
FACE = 63                            # front face of the breech ring (opening rows 12..19)
SHELL_X = 84                         # rammed shell base -> nose at x105, in the forcing cone
POWDER_X = 64                        # rammed powder: two bags x64..73, x74..83
BLOCK_X0, BLOCK_X1 = 57, 62          # sliding block (10 rows tall)

b = Canvas(128, 32)


def hatch(x0, y0, x1, y1, base=6, line=8, phase=0):
    """A section face: base grey with diagonal hatching."""
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            b.set(x, y, line if (x + y + phase) % 4 == 0 else base)


# deck of the gunhouse
b.rect(0, 29, 127, 31, 4); b.hline(0, 127, 29, 7); b.hline(0, 127, 31, 3)
for x in range(5, 128, 16):
    b.vline(x, 30, 31, 2); b.set(x + 1, 30, 5)
# loading tray: beam with lightening holes, rollers (tops on row 20), two legs to the deck
b.hline(4, 55, 23, 9); b.hline(4, 55, 24, 5); b.set(4, 23, 10); b.set(55, 24, 4)
for x in range(8, 54, 6):
    b.set(x, 24, 2)
for cx in (9, 19, 29, 39, 49):
    for dx, col in ((-1, 8), (0, 11), (1, 8)): b.set(cx + dx, 20, col)
    for dx, col in ((-1, 9), (0, 12), (1, 6)): b.set(cx + dx, 21, col)
    for dx, col in ((-1, 6), (0, 5), (1, 4)): b.set(cx + dx, 22, col)
for lx in (12, 44):
    b.rect(lx, 25, lx + 1, 28, 5); b.vline(lx, 25, 28, 7); b.set(lx + 1, 28, 3)
    b.rect(lx - 2, 28, lx + 3, 28, 6); b.hline(lx - 2, lx + 3, 28, 7)
# block guides in front of the ring: above and below the bore, never across it
b.rect(56, 7, 56, 11, 8); b.set(56, 7, 10)
b.rect(56, 21, 56, 28, 7); b.set(56, 28, 4)
b.rect(57, 7, 62, 8, 7); b.hline(57, 62, 7, 9); b.set(62, 8, 4)        # brackets onto the ring
b.rect(57, 27, 62, 28, 6); b.hline(57, 62, 27, 8); b.set(62, 28, 3)
# breech ring: outer block x63..76, rows 5..26, in section (hatched cut faces above/below the chamber)
hatch(FACE, 5, 76, CH_TOP - 1, base=6, line=8)
hatch(FACE, BORE_BOT + 1, 76, 26, base=6, line=8)
b.hline(FACE, 76, 5, 10); b.vline(FACE, 5, 26, 9); b.hline(FACE, 76, 26, 3); b.vline(76, 5, 26, 4)
b.set(FACE, 5, 11)
for y in (7, 24):                                    # ring bolts
    for x in (66, 73):
        b.set(x, y, 11); b.set(x + 1, y + 1, 3)
# barrel walls in section, x77..127: chamber (rows 12..19) to x105, forcing cone, bore (13..19)
for x in range(77, 128):
    top = 8 if x < 116 else 9                        # outer top edge (the chase tapers)
    bot = 23 if x < 116 else 22
    ceil = CH_TOP if x <= 104 else BORE_TOP
    hatch(x, top, x, ceil - 1, base=6, line=8, phase=1)
    hatch(x, BORE_BOT + 1, x, bot, base=6, line=8, phase=1)
    b.set(x, top, 10); b.set(x, bot, 3)
b.vline(77, 8, 11, 7); b.vline(77, 20, 23, 5)          # ring/barrel joint
for x in (95, 115):                                   # hoops
    for y in list(range(8, CH_TOP)) + list(range(BORE_BOT + 1, 24)):
        if b.get(x, y):
            b.set(x, y, step(b.get(x, y), 2)); b.set(x + 1, y, step(b.get(x + 1, y), -1))
# chamber and bore interior (the dark cut-away)
for x in range(FACE, 128):
    ceil = CH_TOP if x <= 104 else BORE_TOP
    for y in range(ceil, BORE_BOT + 1):
        b.set(x, y, 2)
    b.set(x, ceil, 1)                                 # ceiling in shadow
    b.set(x, BORE_BOT, 3)                             # floor catches the light
    if x >= 107 and x % 3 == 0:                       # rifling
        b.set(x, BORE_TOP + 1, 3); b.set(x + 1, BORE_BOT - 1, 3)
b.set(104, CH_TOP, 3); b.set(105, BORE_TOP, 4); b.set(104, BORE_BOT, 4)   # forcing cone step
b.vline(FACE, CH_TOP, BORE_BOT, 4)                     # rim of the opening
b.set(FACE, CH_TOP, 7); b.set(FACE, BORE_BOT, 3)
# recoil cylinders on top (rows 1..4), brackets down to the barrel
CYL = [9, 11, 8, 5]
for x in range(70, 119):
    for i, col in enumerate(CYL):
        b.set(x, 1 + i, col)
for x in (70, 118):
    for i in range(4):
        b.set(x, 1 + i, step(CYL[i], 1 if x == 70 else -2))
b.vline(71, 1, 4, 7)
for x in range(88, 92):
    b.set(x, 2, 12)                                   # polished piston rod showing
for bx in (74, 98, 112):
    b.rect(bx, 5, bx + 1, 7, 7); b.set(bx, 5, 9); b.set(bx + 1, 7, 4)
# cradle under the barrel, trunnion disc, elevating arc
b.rect(78, 24, 112, 27, 5); b.hline(78, 112, 24, 8); b.hline(78, 112, 27, 3); b.vline(112, 24, 27, 3)
b.vline(78, 24, 27, 7)
for x in range(81, 111, 5):
    b.set(x, 25, 7); b.set(x, 26, 4)
cx, cy = 92, 26
for y in range(21, 32):
    for x in range(86, 99):
        d = math.hypot(x + .5 - (cx + .5), y + .5 - (cy + .5))
        if d <= 3.6:
            b.set(x, y, 11 if d > 2.6 and y < cy else (6 if d > 2.6 else 8))
b.set(cx, cy, 3); b.set(cx - 1, cy - 1, 12)
for x in range(100, 110):                             # elevating arc teeth
    b.set(x, 28, 7 if x % 2 else 4)
# lamp housing top right (unlit)
b.rect(120, 0, 126, 6, 4); b.hline(120, 126, 0, 7); b.vline(120, 0, 6, 6); b.hline(120, 126, 6, 3)
b.rect(121, 1, 125, 5, 2); b.set(121, 1, 3)
b.rect(122, 7, 123, 8, 5)                             # its bracket onto the barrel
save("m9_breech", "m9_breech", b)

l = Canvas(128, 32)
l.rect(121, 1, 125, 5, 36); l.hline(121, 125, 1, 37); l.set(121, 1, 12); l.set(122, 2, 12)
l.set(125, 5, 35)
save("m9_breech", "m9_breech_light_on", l)

# the shell and the powder at their rammed positions
sh = Canvas(128, 32)
shell(sh, SHELL_X, BORE_TOP)
save("m9_breech", "m9_breech_shell", sh)

pw = Canvas(128, 32)
BAG = [32, 34, 34, 34, 33, 23]                        # silk bag, rows 14..19
for k in range(2):
    x0 = POWDER_X + 10 * k
    for x in range(10):
        for r in range(6):
            if (x in (0, 9)) and r in (0, 5):
                continue                              # rounded corners
            col = BAG[r]
            if x in (3, 6):
                col = step(col, -1)                   # lacing
            if x == 9:
                col = step(col, -1)
            pw.set(x0 + x, 14 + r, col)
    for r in range(1, 5):
        pw.set(x0, 14 + r, [26, 25, 25, 24][r - 1])     # red igniter pad on the rear end
    pw.set(x0 + 1, 15, 32); pw.set(x0 + 4, 15, 32); pw.set(x0 + 7, 15, 32)
save("m9_breech", "m9_powder", pw)

# chain rammer at the end of its longest stroke: head against the rammed shell's base (x84)
rm = Canvas(128, 32)
HEAD = SHELL_X - 2                                    # pad x82..83
for x in range(0, HEAD - 1):
    outer = (x // 4) % 2 == 0
    rm.set(x, 15, 32 if outer else 34)
    rm.set(x, 16, 34 if outer else 33)
    rm.set(x, 17, 33 if outer else 23)
    if x % 4 == 0:
        rm.set(x, 16, 23)                             # link pins
rm.rect(HEAD - 1, 14, HEAD - 1, 18, 7); rm.set(HEAD - 1, 14, 9); rm.set(HEAD - 1, 18, 5)
rm.rect(HEAD, 13, HEAD + 1, 19, 8)
rm.vline(HEAD, 13, 19, 10); rm.set(HEAD, 13, 11); rm.set(HEAD + 1, 13, 9)
rm.vline(HEAD + 1, 14, 18, 6); rm.set(HEAD + 1, 16, 4)
rm.set(HEAD, 19, 6); rm.set(HEAD + 1, 19, 4)
save("m9_breech", "m9_rammer", rm)


# sliding breech block, 6 x 10, three positions
def block(y0):
    c = Canvas(128, 32)
    for y in range(y0, y0 + 10):
        for x in range(BLOCK_X0, BLOCK_X1 + 1):
            c.set(x, y, 8)
    c.vline(BLOCK_X0, y0, y0 + 9, 10); c.hline(BLOCK_X0, BLOCK_X1, y0, 11)
    c.vline(BLOCK_X1, y0 + 1, y0 + 9, 5); c.hline(BLOCK_X0 + 1, BLOCK_X1, y0 + 9, 4)
    for y in (y0 + 3, y0 + 6):                        # obturator grooves
        c.hline(BLOCK_X0 + 1, BLOCK_X1 - 1, y, 6)
    c.set(BLOCK_X0 + 2, y0 + 4, 12); c.set(BLOCK_X0 + 3, y0 + 5, 3)   # firing lock
    c.rect(BLOCK_X0 - 2, y0 + 7, BLOCK_X0 - 1, y0 + 8, 9)            # operating lug
    c.set(BLOCK_X0 - 2, y0 + 8, 6)
    return c


save("m9_breech", "m9_breech_block_open", block(22))
save("m9_breech", "m9_breech_block_mid", block(16))
save("m9_breech", "m9_breech_block_closed", block(11))

# ------------------------------------------------------------------ turret from above
GUN_Y = (5, 16, 27)                  # centre row of each gun, gun 1 = top
REAR, FRONT0, FRONT1 = 3, 52, 57     # rear wall x0..3, front armour x52..57
SH0 = 25                             # shell base in the chamber (x25..46)
t = Canvas(128, 32)
# floor of the gunhouse: dark plating
for y in range(32):
    for x in range(REAR + 1, FRONT0):
        t.set(x, y, 3 if (x // 8 + y // 6) % 2 else 2)
for x in range(REAR + 1, FRONT0, 8):
    t.vline(x, 0, 31, 2)
# rear wall and front armour in section
for y in range(32):
    for x in range(0, REAR + 1):
        t.set(x, y, 8 if (x + y) % 4 == 0 else 6)
    for x in range(FRONT0, FRONT1 + 1):
        t.set(x, y, 9 if (x + y) % 4 == 0 else 7)
t.vline(REAR, 0, 31, 9); t.vline(FRONT0, 0, 31, 10); t.vline(FRONT1, 0, 31, 4)
# partition walls between the gun compartments
for wy in ((10, 11), (21, 22)):
    for x in range(REAR + 1, FRONT0):
        t.set(x, wy[0], 8 if x % 4 == 0 else 6)
        t.set(x, wy[1], 7 if x % 4 == 2 else 5)
for cy in GUN_Y:
    # rammer housing (rear), loading tray, breech ring, open chamber, barrel inside the house
    t.rect(5, cy - 3, 12, cy + 3, 5); t.hline(5, 12, cy - 3, 8); t.vline(5, cy - 3, cy + 3, 7)
    t.hline(6, 12, cy + 3, 3); t.vline(12, cy - 2, cy + 3, 3)
    t.rect(7, cy - 1, 10, cy + 1, 3); t.hline(7, 10, cy - 1, 2)                 # sprocket box
    t.set(8, cy, 33); t.set(9, cy, 34)                                           # chain coil
    for x in range(13, 20):                                                     # tray rails
        t.set(x, cy - 2, 7); t.set(x, cy + 2, 4)
    for x in range(14, 20, 2):
        t.set(x, cy - 1, 4); t.set(x, cy + 1, 4)
    for x in range(20, 24):                                                     # breech ring
        for r, col in zip(range(-4, 5), [9, 11, 10, 9, 8, 7, 6, 5, 3]):
            t.set(x, cy + r, step(col, 1 if x == 20 else (-1 if x == 23 else 0)))
    t.rect(21, cy - 2, 22, cy + 2, 2); t.vline(21, cy - 2, cy + 2, 1)            # opening
    for x in range(24, 48):                                                     # chamber, cut open
        t.set(x, cy - 4, 9 if x % 4 == 0 else 7); t.set(x, cy + 4, 5 if x % 4 == 2 else 4)
        for y in range(cy - 3, cy + 4):
            t.set(x, y, 2)
        t.set(x, cy - 3, 1); t.set(x, cy + 3, 3)
        if x % 5 == 0:
            t.set(x, cy, 3)                                                     # chamber floor marks
    t.vline(47, cy - 3, cy + 3, 4)                                              # forcing cone
    for x in range(48, FRONT0):                                                 # barrel inside
        for r, col in zip(range(-3, 4), [9, 11, 10, 8, 7, 5, 4]):
            t.set(x, cy + r, col)
    # gunport with the canvas blast bag
    for x in range(FRONT0, FRONT1 + 1):
        for r, col in zip(range(-3, 4), [8, 10, 9, 9, 8, 6, 4]):
            t.set(x, cy + r, step(col, -1) if (x - FRONT0) % 2 else col)
    # barrel outside: jacket x58..80, chase to x112, muzzle swell x113..116
    for x in range(58, 117):
        if x <= 80:
            rows = [9, 11, 10, 8, 6, 4]
            r0 = -3
        elif x <= 112:
            rows = [9, 11, 8, 6, 4]
            r0 = -2
        else:
            rows = [10, 12, 9, 7, 5]
            r0 = -2
        for i, col in enumerate(rows):
            t.set(x, cy + r0 + i, col)
        if x <= 80:
            t.set(x, cy + 3, 0)
    for x in (66, 80):
        for r in range(-3, 3):
            t.set(x, cy + r, step(t.get(x, cy + r), 1))
    t.vline(116, cy - 1, cy + 1, 2); t.set(116, cy, 1)                          # muzzle
    # lamp socket at the muzzle end (unlit), as on the torpedo launcher
    t.rect(121, cy - 3, 125, cy + 3, 4); t.hline(121, 125, cy - 3, 6)
    t.rect(122, cy - 2, 124, cy + 2, 2); t.set(122, cy - 2, 3)
save("m9_turret_top", "m9_turret_top", t)

for n, cy in enumerate(GUN_Y, 1):
    c = Canvas(128, 32)
    shell(c, SH0, cy - 3)
    save("m9_turret_top", f"m9_turret_shell_{n}", c)
    lm = Canvas(128, 32)
    lm.rect(122, cy - 2, 124, cy + 2, 36); lm.set(122, cy - 2, 12); lm.set(123, cy - 2, 37)
    lm.set(124, cy + 2, 35)
    save("m9_turret_top", f"m9_turret_lamp_{n}", lm)
print("ok")
