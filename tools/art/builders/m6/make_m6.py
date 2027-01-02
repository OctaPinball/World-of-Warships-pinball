# Storyboard placeholder frames for mode_6 (HYDROAC. SEARCH) idea 6A: the hydrophone operator's
# round sonar scope (shots 1-3: a ping ring spreads, the echo comes back from a new contact) and
# the reveal (shot 4: an underwater cross-section, the sonar wave uncovers a submarine and its
# torpedoes, CONTACT -> HYDRO READY). Every frame is one 25 FPS frame (40 ms), so the animatic
# is the real timing. Reuses make.py's helpers (fonts, value page).
import sys, os, math, runpy
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
REPO, OUT = sys.argv[1], sys.argv[2]
sys.argv = ['make.py', REPO, os.path.join(HERE, 'out_tmp')]
sb = runpy.run_path(os.path.join(HERE, 'make.py'))
new, text, small, big = sb['new'], sb['text'], sb['small'], sb['big']
W, H, S = 128, 32, 4
from PIL import ImageFont
tiny = ImageFont.truetype(os.path.join(REPO, 'fonts', 'smallest_pixel-7.ttf'), 10)   # 5 px glyphs
FPS = 25

# palette (art/palette/wows_dmd.gpl): sea teal ramp, lamp greens, steel, fire, greys
T0 = (20, 100, 104, 255); T1 = (37, 160, 160, 255); T2 = (37, 202, 202, 255)
MINT = (0, 245, 146, 255); AQUA = (0, 255, 204, 255); DGREEN = (0, 166, 81, 255)
STEEL0 = (59, 85, 94, 255); STEEL1 = (93, 131, 147, 255)
G2 = (53, 53, 53, 255); G4 = (89, 89, 89, 255); G7 = (147, 147, 147, 255); G9 = (187, 187, 187, 255)
WHITE = (255, 255, 255, 255); RED = (255, 37, 0, 255); ORANGE = (255, 132, 0, 255)

CX, CY, R = 16, 16, 13                       # scope centre (v2: at the left) and face radius (bezel to r 15)
VALUE = '6,250,000'
CONTACTS = [(-8, -5), (7, -7), (-5, 8), (9, 5)]  # offsets from the centre, one per shot
READ = [('315', '2.4'), ('044', '2.6'), ('212', '2.5'), ('121', '2.8')]   # BRG / RNG per contact

def dist(x, y, cx, cy):
    return math.hypot(x - cx, y - cy)

def ring(im, cx, cy, r, col, clip=True):
    """1 px circle of radius r around (cx, cy), only inside the scope face when clip."""
    if r < 0.5: return
    px = im.load()
    for y in range(max(0, int(cy - r - 1)), min(H, int(cy + r + 2))):
        for x in range(max(0, int(cx - r - 1)), min(W, int(cx + r + 2))):
            if abs(dist(x, y, cx, cy) - r) < 0.5 and (not clip or dist(x, y, CX, CY) <= R):
                px[x, y] = col

def blip(im, i, col, big_=False):
    bx, by = CX + CONTACTS[i][0], CY + CONTACTS[i][1]
    d = ImageDraw.Draw(im)
    if big_: d.rectangle((bx - 1, by - 1, bx + 2, by + 2), fill=col)
    else: d.rectangle((bx, by, bx + 1, by + 1), fill=col)

def contacts(n):
    return 'NO CONTACT' if n == 0 else f'{n} CONTACT' + ('S' if n > 1 else '')

def scope(shot, rings=(), echo=None, lit=0, new_col=None, centre=None, count=None, count_col=ORANGE, value=False):
    """The sonar scope in the middle, readouts left and right.
    shot = which contact is new (0..3); rings = [(r, col)] ping rings from the centre;
    echo = (r, col) echo ring around the new contact; lit = contacts already on the scope;
    new_col = colour of the new contact (None = not visible yet); centre = centre dot colour;
    count = the CONTACT n/4 number shown on the right."""
    im = new(); d = ImageDraw.Draw(im)
    # v3: the device housing runs from the bezel to the right edge along the top (y 0..16),
    # with a readout window (BRG / RNG + 4 contact pips); the bottom right stays free for the value
    d.rectangle((24, 0, 127, 17), fill=G4); d.line((24, 0, 127, 0), fill=G9)
    d.line((24, 17, 127, 17), fill=G2); d.line((127, 0, 127, 17), fill=G2)
    for y in (3, 14): px0 = im.load(); px0[124, y] = G7                    # screws
    d.rectangle((34, 1, 121, 16), fill=(0, 0, 0, 255), outline=G2)        # readout window
    d.ellipse((CX - 15, CY - 15, CX + 15, CY + 15), fill=G4)              # bezel
    d.arc((CX - 15, CY - 15, CX + 15, CY + 15), 150, 300, fill=G9)        # lit from top-left
    d.ellipse((CX - 14, CY - 14, CX + 14, CY + 14), fill=G2)
    d.ellipse((CX - R, CY - R, CX + R, CY + R), fill=(0, 0, 0, 255))      # black glass
    px = im.load()
    for rr in (6, 12):                                                    # dotted range rings
        for a in range(0, 360, 15 if rr == 12 else 30):
            x = round(CX + rr * math.cos(math.radians(a))); y = round(CY + rr * math.sin(math.radians(a)))
            px[x, y] = T0
    for k in range(-R + 1, R, 2): px[CX + k, CY] = T0; px[CX, CY + k] = T0  # dotted cross
    for r, col in rings: ring(im, CX, CY, r, col)
    if echo: ring(im, CX + CONTACTS[shot][0], CY + CONTACTS[shot][1], echo[0], echo[1])
    for i in range(lit): blip(im, i, DGREEN)
    if new_col: blip(im, shot, new_col, big_=new_col == WHITE)
    px[CX, CY] = centre or T2
    if centre == WHITE: d.rectangle((CX - 1, CY - 1, CX + 1, CY + 1), fill=WHITE)
    dd = ImageDraw.Draw(im); dd.fontmode = '1'
    n = shot if count is None else count
    b, r = READ[shot] if n > shot else (READ[shot - 1] if shot else ('---', '-.-'))
    dd.text((37, 0), f'BRG {b}  RNG {r}', fill=T2, font=tiny)            # glyphs y 3..7
    dd.text((37, 7), 'CONTACTS', fill=T1, font=tiny)                      # glyphs y 10..14
    for i in range(4):                                                    # contact pips
        x = 80 + 6 * i
        if i < n:
            col = count_col if i == n - 1 and count_col != ORANGE else MINT
            d.rectangle((x, 11, x + 3, 13), fill=col)
        else: d.rectangle((x, 11, x + 3, 13), outline=T0)
    if value:                                                             # the value, bottom right
        w = dd.textlength(VALUE, font=big); dd.text((34 + (94 - w) // 2, 17), VALUE, fill=WHITE, font=big)
    return im

BLINK = lambda k: k % 10 < 6                       # shared blink: 6 frames on, 4 off (0.4 s)
def load_frames(shot):
    """v2: the whole 3.0 s loading scene (75 frames): ping out, echo back; when the echo is home
    the count changes and the value appears, both blink with the new contact, then hold."""
    d_hit = round(math.hypot(*CONTACTS[shot]))      # ring radius that reaches the contact
    out = []
    for f in range(75):
        rings = []
        if 2 <= f <= 16:                            # leading ring 1 px / frame, two fading trails
            r0 = f - 1
            rings = [(r0 - 6, T0), (r0 - 3, T1), (r0, AQUA)]
        hit = 1 + d_hit                             # frame where the ring touches the contact
        echo = None; new_col = None
        if hit <= f < hit + 2: new_col = WHITE      # 2 white frames
        back = hit + d_hit                          # the echo comes back to the centre
        blinking = back <= f < back + 40            # 4 blinks after the echo, then steady
        on = not blinking or BLINK(f - back)
        if f >= hit + 2: new_col = MINT if on else DGREEN
        if hit <= f <= back: echo = (f - hit + 1, MINT if f - hit < 4 else T1)
        centre = WHITE if f < 2 or back <= f < back + 2 else None
        count = shot + 1 if f >= back else shot
        cc = WHITE if back <= f < back + 2 else (MINT if on else DGREEN)
        out.append(scope(shot, rings, echo, shot, new_col, centre, count, cc, value=f >= back and on))
    return out

def slide_in(page, steps=(36, 16, 5, -1)):
    """Text page sliding in from the right, 1 px overshoot."""
    out = []
    for dx in steps:
        im = new()
        if dx >= 0: im.alpha_composite(page.crop((0, 0, W - dx, H)), (dx, 0))
        else: im.alpha_composite(page.crop((-dx, 0, W, H)), (0, 0))
        out.append(im)
    return out

def page(title, col, value='6,250,000', show=True):
    im = new()
    if show: text(im, title, 1, col); text(im, value, 19, WHITE)
    return im

def blink_page(title, col, n):
    return [page(title, col) if f < 12 or (f // 4) % 2 == 0 else page(title, col, show=False) for f in range(n)]

# --- underwater cross-section ------------------------------------------------------------
DOME = (16, 5)                                  # own ship's sonar dome, the wave starts here
def hull_layer():
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.polygon([(0, 0), (34, 0), (30, 3), (20, 4), (0, 4)], fill=G4)      # own keel, top-left
    d.line((0, 4, 20, 4), fill=G7); d.ellipse((13, 3, 19, 7), fill=G7)  # sonar dome under it
    return im

def sub_mask():
    """Placeholder submarine side view (bow to the left) + 3 torpedoes, as a mask image."""
    im = Image.new('L', (W, H), 0); d = ImageDraw.Draw(im)
    d.ellipse((66, 19, 78, 26), fill=255); d.rectangle((72, 19, 114, 26), fill=255)   # hull
    d.polygon([(114, 19), (124, 22), (114, 26)], fill=255)                            # tail
    d.rectangle((86, 14, 96, 19), fill=255); d.rectangle((90, 10, 91, 14), fill=255)   # sail, periscope
    d.rectangle((122, 18, 123, 26), fill=255)                                         # rudder
    return im

def torp_mask(shift):
    im = Image.new('L', (W, H), 0); d = ImageDraw.Draw(im)
    for x, y in ((44, 17), (52, 22), (40, 27)):
        x -= shift; d.rectangle((x + 1, y, x + 7, y + 1), fill=255); d.point((x, y), fill=255)
    return im

def bubbles(im, shift, col):
    px = im.load()
    for x, y in ((44, 17), (52, 22), (40, 27)):
        x -= shift
        for k in range(9, 22, 3):
            xx = x + k; yy = y + (k // 3) % 2
            if xx < 66: px[xx, yy] = col

def outline(im, mask, col, fill=None):
    m = mask.load(); px = im.load()
    for y in range(H):
        for x in range(W):
            if m[x, y]:
                if fill: px[x, y] = fill
            elif any(0 <= x + dx < W and 0 <= y + dy < H and m[x + dx, y + dy]
                     for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                px[x, y] = col

def underwater(R_wave, shift, red=None, label=False):
    """Dark water; the sonar wave (radius R_wave from the dome) reveals what it has passed.
    red: None = revealed in aqua, True = red outline, False = red phase off (dim)."""
    im = new(); d = ImageDraw.Draw(im); px = im.load()
    d.line((0, 1, W - 1, 1), fill=T1)                                      # surface
    rnd = __import__('random').Random(6)                                   # faint particles
    for i in range(36): px[rnd.randrange(W), rnd.randrange(5, H)] = T0
    im.alpha_composite(hull_layer())
    # what the wave has passed (a pixel is revealed once dist(dome) < R_wave)
    m = Image.new('L', (W, H), 0); mp = m.load()
    full = sub_mask(); tm = torp_mask(shift)
    fp, tp = full.load(), tm.load()
    for y in range(H):
        for x in range(W):
            if (fp[x, y] or tp[x, y]) and dist(x, y, *DOME) < R_wave: mp[x, y] = 255
    col = AQUA if red is None else (RED if red else STEEL0)
    outline(im, m, col, fill=STEEL0 if red is None else (0, 0, 0, 255))
    if R_wave > 40: bubbles(im, shift, T1)
    for k, c in ((0, AQUA), (3, T1), (6, T0)):                             # the wave front + trails
        r = R_wave - k
        if r > 0: ring(im, *DOME, r, c, clip=False)
    im.alpha_composite(hull_layer())
    if label:
        dd = ImageDraw.Draw(im); dd.fontmode = '1'
        dd.text((4, 1), VALUE, fill=RED, font=big)
    return im

M6_LOAD_F = load_frames(1)                     # the example is the 2nd shot
M6_LOAD = [
    ('Ping: a hanghullám kimegy', M6_LOAD_F[0:12], 9),
    ('Visszhang: visszaér, 2 CONTACTS + érték', M6_LOAD_F[12:24], 10),
    ('Az új kontaktus és az érték együtt villog', M6_LOAD_F[24:61], 8),
    ('Kitartás', M6_LOAD_F[61:75], 5),
]

RAMP = [1, 2, 3, 4, 5, 6, 7, 7, 8, 8, 9, 9, 9, 10, 10, 10]   # the 4th ping slows down before the hit
def ready_scope():
    out = [scope(3, (), None, 3, None, WHITE, 3) for _ in range(2)]         # centre flash
    for i, r0 in enumerate(RAMP):
        out.append(scope(3, [(r0 - 6, T0), (r0 - 3, T1), (r0, AQUA)], None, 3, None, None, 3))
    for _ in range(2):                                                      # hit: white, then cut
        out.append(scope(3, [(10, AQUA)], None, 3, WHITE, None, 3))
    return out

READY_UW = [underwater(4 * f - 4, f // 3) for f in range(30)]
M6_READY = [
    ('A 4. ping lelassul; vágás, amikor eléri a kontaktust', ready_scope(), 19),
    ('Víz alatti metszet: a hullám felfedi a tengeralattjárót és a torpedókat', READY_UW, 22),
    ('Az érték és a piros körvonal együtt villog, kitartás', [underwater(200, 10 + f // 3, red=f >= 30 or BLINK(f),
                                                  label=f >= 30 or BLINK(f)) for f in range(37)], 0),
]

os.makedirs(OUT, exist_ok=True)
for key, panels in {'m6_load': M6_LOAD, 'm6_ready': M6_READY}.items():
    gif = []; big_ = lambda i: i.convert('RGB').resize((W * S, H * S), Image.NEAREST)
    for n, (label, frames, kf) in enumerate(panels):
        key_frame = frames[kf]                      # the card picture
        big_(key_frame).save(os.path.join(OUT, f'{key}_{n}.png'))
        for f in frames: gif.append(big_(f))
        print(f'  {key}_{n}: {len(frames)} frames = {len(frames) / FPS:.2f} s  {label}')
    gif[0].save(os.path.join(OUT, f'{key}.gif'), save_all=True, append_images=gif[1:],
                duration=1000 // FPS, loop=0)
    print(key, len(gif), 'frames =', len(gif) / FPS, 's')
