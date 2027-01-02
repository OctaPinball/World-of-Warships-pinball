# A tiny renderer for the hand-made design scenes written by build_m1.py: parses the .tscn (Sprite2D,
# ColorRect, Label, Node2D, MPFConditionalChildren, one AnimationPlayer with discrete value tracks)
# and draws every 25 FPS frame from the exported images, so a scene can be checked without Godot.
#   python preview_tscn.py <repo> <scene.tscn> <out.gif> [m1shotmade] [keyframe,keyframe,...]
import os, re, sys
from PIL import Image, ImageDraw, ImageFont

REPO, SCENE, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
SHOT = sys.argv[4] if len(sys.argv) > 4 else "1"
KEYS = [int(k) for k in sys.argv[5].split(",")] if len(sys.argv) > 5 else []
VARS = {"m1value": "1,550,000", "m1shotmade": SHOT}
W, H, S = 128, 32, 4
text = open(SCENE, encoding="utf-8").read()
ext = dict(re.findall(r'\[ext_resource type="\w+" path="res://([^"]+)" id="([^"]+)"\]', text)[i][::-1]
           for i in range(len(re.findall(r'\[ext_resource', text))))

def val(s):
    s = s.strip()
    if s in ("true", "false"): return s == "true"
    m = re.match(r"Vector2\(([-\d.]+), ([-\d.]+)\)", s)
    if m: return (float(m.group(1)), float(m.group(2)))
    m = re.match(r"Color\(([-\d.e]+), ([-\d.e]+), ([-\d.e]+), ([-\d.e]+)\)", s)
    if m: return tuple(float(m.group(i)) for i in range(1, 5))
    m = re.match(r'ExtResource\("([^"]+)"\)', s)
    if m: return ("ext", ext[m.group(1)])
    m = re.match(r'SubResource\("([^"]+)"\)', s)
    if m: return ("sub", m.group(1))
    if s.startswith('"'): return s.strip('"')
    try: return float(s)
    except ValueError: return s

# ---- nodes
nodes, order = {}, []
for block in re.split(r"\n(?=\[node )", text):
    m = re.match(r'\[node name="([^"]+)" type="(\w+)"(?: parent="([^"]*)")?\]', block)
    if not m: continue
    name, typ, parent = m.group(1), m.group(2), m.group(3)
    path = "." if parent is None else (name if parent == "." else f"{parent}/{name}")
    props = {}
    for line in block.split("\n")[1:]:
        if " = " in line and not line.startswith("["):
            k, v = line.split(" = ", 1); props[k.strip()] = val(v)
    nodes[path] = dict(name=name, type=typ, parent=None if parent is None else ("." if parent == "." else parent), props=props)
    order.append(path)

# ---- tracks
tracks = []
for m in re.finditer(r'tracks/(\d+)/path = NodePath\("([^"]+)"\).*?"times": PackedFloat32Array\(([^)]*)\).*?"values": \[(.*?)\]\n\}', text, re.S):
    path, prop = m.group(2).rsplit(":", 1)
    times = [float(t) for t in m.group(3).split(",")]
    vals = [val(v) for v in re.findall(r'Vector2\([^)]*\)|Color\([^)]*\)|true|false|[-\d.]+', m.group(4))]
    tracks.append((path, prop, times, vals))
length = float(re.search(r"length = ([\d.]+)", text).group(1))
DT = float(os.environ.get('DT', '0.05'))   # the scene's key step (build_m1.py DT)
N = int(round(length / DT))

imgs = {}
def image(p):
    if p not in imgs: imgs[p] = Image.open(os.path.join(REPO, p)).convert("RGBA")
    return imgs[p]
fonts = {"fonts/font_5px.tres": ImageFont.truetype(os.path.join(REPO, "fonts", "smallest_pixel-7.ttf"), 10)}
QUAD = ImageFont.truetype(os.path.join(REPO, "fonts", "Quadrit.ttf"), 10)

def state(f):
    t = f * DT + 1e-6
    st = {p: dict(n["props"]) for p, n in nodes.items()}
    for path, prop, times, vals in tracks:
        k = max(i for i, tt in enumerate(times) if tt <= t) if times[0] <= t else None
        if k is not None: st[path][prop] = vals[k]
    return st

def render(f):
    st = state(f); items = []
    def walk(p, ox, oy, z, vis):
        n = nodes[p]; pr = st[p]
        if pr.get("visible", True) is False: return
        parent = n["parent"]
        if parent and parent != "." and nodes[parent]["props"].get("script") == ("ext", "addons/mpf-gmc/classes/mpf_conditional_children.gd"):
            if n["name"] != VARS.get(nodes[parent]["props"].get("variable_name"), ""): return
        pos = pr.get("position", (0, 0)); z += int(pr.get("z_index", 0))
        x, y = ox + pos[0], oy + pos[1]
        items.append((z, len(items), p, x, y, pr))
        for c in order:
            if nodes[c]["parent"] == (p if p != "." else "."):
                if c != p: walk(c, x, y, z, vis)
    walk(".", 0, 0, 0, True)
    im = Image.new("RGBA", (W, H), (0, 0, 0, 255))
    for z, _, p, x, y, pr in sorted(items, key=lambda i: (i[0], i[1])):
        typ = nodes[p]["type"]
        mod = pr.get("self_modulate", (1, 1, 1, 1))
        if typ == "Sprite2D":
            tex = image(pr["texture"][1]); hf = int(pr.get("hframes", 1) or 1); fr = int(pr.get("frame", 0))
            fw = tex.size[0] // hf; part = tex.crop((fr * fw, 0, fr * fw + fw, tex.size[1]))
            if mod != (1, 1, 1, 1):
                px = part.load()
                for yy in range(part.size[1]):
                    for xx in range(part.size[0]):
                        r, g, b, a = px[xx, yy]
                        px[xx, yy] = (int(r * mod[0]), int(g * mod[1]), int(b * mod[2]), int(a * mod[3]))
            tmp = Image.new("RGBA", (W, H), (0, 0, 0, 0)); tmp.paste(part, (int(x), int(y)), part); im.alpha_composite(tmp)
        elif typ == "ColorRect":
            c = pr.get("color", (0, 0, 0, 1))
            x0 = x + pr.get("offset_left", 0); y0 = y + pr.get("offset_top", 0)
            x1 = x + pr.get("offset_right", 0) - 1; y1 = y + pr.get("offset_bottom", 0) - 1
            if x1 >= x0 and y1 >= y0:
                ImageDraw.Draw(im).rectangle((x0, y0, x1, y1), fill=tuple(int(v * 255) for v in c[:3]) + (255,))
        elif typ == "Label" and mod[3] > 0:
            s = pr.get("text", "")
            if pr.get("script") == ("ext", "addons/mpf-gmc/classes/mpf_variable.gd"): s = VARS.get(pr.get("variable_name"), s)
            ls = pr.get("label_settings"); font = fonts.get(ls[1], QUAD) if ls and ls[0] == "ext" else QUAD
            outline = ls == ("sub", "ls_outline")
            d = ImageDraw.Draw(im); d.fontmode = "1"
            l, r_ = x + pr.get("offset_left", 0), x + pr.get("offset_right", 0)
            w = d.textlength(s, font=font); al = int(pr.get("horizontal_alignment", 0))
            tx = l if al == 0 else (l + r_ - w) // 2 if al == 1 else r_ - w
            ty = y + pr.get("offset_top", 0); colr = tuple(int(v * 255) for v in mod[:3])
            if outline:
                for dx in (-1, 0, 1):
                    for dy in (-1, 0, 1): d.text((tx + dx, ty + dy), s, fill=(0, 0, 0), font=font)
            d.text((tx, ty), s, fill=colr, font=font)
    return im

# PANEL=1: show what the PIN2DMD shows (C7 curve ^1.25, MPF's gamma table to 6 bits, LED brightness
# linear in level; re-encoded for a monitor with gamma 2.2), so dim tones look as dim as on the panel
PANEL = os.environ.get("PANEL") == "1"
if PANEL:
    sys.path.insert(0, r"E:\MPF\wows\venv\mpf\Lib\site-packages")
    from mpf.platforms.pin2dmd import GAMMA_TABLE
    LUT = [int(round(255 * (GAMMA_TABLE[int(255 * (v / 255) ** 1.25)] / 63) ** (1 / 2.2))) for v in range(256)]
def out(im):
    im = im.convert("RGB")
    if PANEL: im = im.point(LUT * 3)
    return im.resize((W * S, H * S), Image.NEAREST)
frames = [out(render(f)) for f in range(N)]
frames[0].save(OUT, save_all=True, append_images=frames[1:], duration=int(DT * 1000), loop=0, disposal=1)
if KEYS:
    sh = Image.new("RGB", (W * S * 2 + 12, ((len(KEYS) + 1) // 2) * (H * S + 6)), (60, 0, 60))
    for i, k in enumerate(KEYS): sh.paste(frames[k], ((i % 2) * (W * S + 12), (i // 2) * (H * S + 6)))
    sh.save(OUT.replace(".gif", "_keys.png"))
print(OUT, N, "frames")
