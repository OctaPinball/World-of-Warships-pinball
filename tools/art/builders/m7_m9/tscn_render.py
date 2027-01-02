# Renders a simple hand-made design scene (Node2D / Sprite2D / ColorRect, one AnimationPlayer with
# discrete value tracks) frame by frame at 25 FPS, without Godot: a preview GIF + a contact sheet.
# usage: tscn_render.py <scene.tscn> <anim name> <out prefix> [scale]
import re, sys, os
from PIL import Image, ImageDraw, ImageFont
FONT = ImageFont.truetype("E:/MPF/wows/wows-dev/World-of-Warships-pinball/fonts/Quadrit.ttf", 10)

ROOT = "E:/MPF/wows/wows-dev/World-of-Warships-pinball"
path, anim_name, out = sys.argv[1], sys.argv[2], sys.argv[3]
SC = int(sys.argv[4]) if len(sys.argv) > 4 else 3
text = open(path, encoding="utf-8").read()
ext = dict(re.findall(r'\[ext_resource type="Texture2D" path="res://([^"]+)" id="([^"]+)"\]', text))
ext = {v: k for k, v in ext.items()}
blocks = re.split(r"\n(?=\[)", text)

nodes = {}          # path -> dict
order = []
anims = {}
for b in blocks:
    h = b.split("\n", 1)[0]
    body = b.split("\n", 1)[1] if "\n" in b else ""
    m = re.match(r'\[node name="([^"]+)" type="([^"]+)"(?: parent="([^"]+)")?', h)
    if m:
        name, typ, parent = m.groups()
        p = name if parent is None else (name if parent == "." else f"{parent}/{name}")
        if parent is None:
            p = "."
        n = dict(type=typ, parent=parent, visible=True, x=0.0, y=0.0, z=0, tex=None, rect=None, col=None, hf=1, frame=0, text=None)
        if re.search(r"^visible = false", body, re.M): n["visible"] = False
        mz = re.search(r"^z_index = (-?\d+)", body, re.M); n["z"] = int(mz.group(1)) if mz else 0
        mp = re.search(r"^position = Vector2\(([-\d.]+), ([-\d.]+)\)", body, re.M)
        if mp: n["x"], n["y"] = float(mp.group(1)), float(mp.group(2))
        mt = re.search(r'^texture = ExtResource\("([^"]+)"\)', body, re.M)
        if mt: n["tex"] = ext[mt.group(1)]
        mh = re.search(r"^hframes = (\d+)", body, re.M)
        if mh: n["hf"] = int(mh.group(1))
        if typ == "Label":
            tx = re.search(r'^text = "([^"]*)"', body, re.M).group(1)
            n["text"] = "120,000,000" if tx.startswith("(") else tx
            g = lambda k, d=0.0: float((re.search(rf"^offset_{k} = ([-\d.]+)", body, re.M) or [0, d])[1])
            n["rect"] = (g("left"), g("top"), g("right"), g("bottom"))
            n["align"] = int((re.search(r"^horizontal_alignment = (\d)", body, re.M) or [0, 1])[1])
            mc = re.search(r"^self_modulate = Color\(([^)]+)\)", body, re.M)
            n["col"] = tuple(int(round(float(v) * 255)) for v in mc.group(1).split(", ")[:3]) if mc else (255, 255, 255)
        if typ == "ColorRect":
            g = lambda k: float((re.search(rf"^offset_{k} = ([-\d.]+)", body, re.M) or [0, 0])[1])
            n["rect"] = (g("left"), g("top"), g("right"), g("bottom"))
            mc = re.search(r"^color = Color\(([^)]+)\)", body, re.M)
            n["col"] = tuple(int(round(float(v) * 255)) for v in (mc.group(1).split(", ") + ["1"])[:4])
        nodes[p] = n; order.append(p)
    m = re.match(r'\[sub_resource type="Animation" id="([^"]+)"\]', h)
    if m:
        tracks = []
        for tm in re.finditer(r'tracks/(\d+)/path = NodePath\("([^"]+)"\).*?"times": PackedFloat32Array\(([^)]*)\).*?"values": \[([^\]]*)\]', body, re.S):
            p, times, vals = tm.group(2), [float(t) for t in tm.group(3).split(", ")], re.findall(r"Vector2\([^)]*\)|Color\([^)]*\)|[^,\s]+", tm.group(4))
            tracks.append((p, times, vals))
        ml = re.search(r"^length = ([\d.]+)", body, re.M)
        anims[m.group(1)] = (float(ml.group(1)), tracks)
lib = re.search(r'&"' + anim_name + r'": SubResource\("([^"]+)"\)', text).group(1)
length, tracks = anims[lib]
tex_cache = {}


def texture(t):
    if t not in tex_cache:
        tex_cache[t] = Image.open(os.path.join(ROOT, t)).convert("RGBA")
    return tex_cache[t]


frames = []
nf = int(round(length / 0.04))
for k in range(nf + 1):
    t = k * 0.04 + 1e-4
    st = {p: dict(n) for p, n in nodes.items()}
    for p, times, vals in tracks:
        node, prop = p.split(":", 1)
        v = None
        for tt, vv in zip(times, vals):
            if tt <= t: v = vv
        if v is None: continue
        s = st[node]
        if prop == "visible": s["visible"] = v == "true"
        elif prop == "position:x": s["x"] = float(v)
        elif prop == "position:y": s["y"] = float(v)
        elif prop == "position":
            a, b = re.match(r"Vector2\(([-\d.]+), ([-\d.]+)\)", v).groups(); s["x"], s["y"] = float(a), float(b)
        elif prop == "frame": s["frame"] = int(v)
        elif prop == "color":
            s["col"] = tuple(int(round(float(c) * 255)) for c in re.match(r"Color\(([^)]*)\)", v).group(1).split(", "))
    img = Image.new("RGBA", (128, 32), (0, 0, 0, 255))
    items = []
    for p in order:
        if p == ".": continue
        s = st[p]; vis = s["visible"]; x, y, z = s["x"], s["y"], s["z"]
        q = s["parent"]
        while q not in (None, "."):
            ps = st[q]; vis = vis and ps["visible"]; x += ps["x"]; y += ps["y"]; z += ps["z"]; q = ps["parent"]
        if vis: items.append((z, order.index(p), s, x, y))
    for z, _, s, x, y in sorted(items, key=lambda i: (i[0], i[1])):
        if s["tex"]:
            t = texture(s["tex"])
            if s["hf"] > 1:
                fw = t.width // s["hf"]; t = t.crop((s["frame"] * fw, 0, s["frame"] * fw + fw, t.height))
            tmp = Image.new("RGBA", (128, 32), (0, 0, 0, 0)); tmp.paste(t, (int(x), int(y))); img.alpha_composite(tmp)
        elif s["text"] is not None:
            l, tp, r, b = s["rect"]
            m = Image.new("L", (300, 64), 0); dd = ImageDraw.Draw(m); dd.fontmode = "1"; dd.text((0, 16), s["text"], font=FONT, fill=255)
            bb = m.getbbox(); gl = m.crop(bb)
            gx = int(l + x + (((r - l) - gl.width) // 2 if s.get("align", 1) == 1 else 0)); gy = int(tp + y + 2)          # Quadrit 10: capitals 2 rows below the box top
            tmp = Image.new("RGBA", (128, 32), (0, 0, 0, 0)); tmp.paste(Image.new("RGBA", gl.size, s["col"] + (255,)), (gx, gy), gl); img.alpha_composite(tmp)
        elif s["rect"]:
            l, tp, r, b = s["rect"]                               # ColorRect, alpha blended
            tmp = Image.new("RGBA", (128, 32), (0, 0, 0, 0)); ImageDraw.Draw(tmp).rectangle(
                (l + x, tp + y, r + x - 1, b + y - 1), fill=tuple(s["col"][:3]) + ((s["col"] + (255,))[3],)); img.alpha_composite(tmp)
    frames.append(img.convert("RGB"))
big = [f.resize((128 * 4, 32 * 4), Image.NEAREST) for f in frames]
if len(sys.argv) > 5:                                   # optional: every frame as a PNG (x4)
    os.makedirs(sys.argv[5], exist_ok=True)
    for i, im in enumerate(big):
        im.save(os.path.join(sys.argv[5], f"f{i:03d}.png"))
big[0].save(out + ".gif", save_all=True, append_images=big[1:] + [big[-1]] * 12, duration=40, loop=0)
cols = 4
sheet = Image.new("RGB", (cols * (128 * SC + 6), ((len(frames) + cols - 1) // cols) * (32 * SC + 14)), (28, 28, 34))
d = ImageDraw.Draw(sheet)
for i, f in enumerate(frames):
    x = (i % cols) * (128 * SC + 6); y = (i // cols) * (32 * SC + 14)
    d.text((x, y), f"{i}  {i * 0.04:.2f}s", fill=(255, 255, 0)); sheet.paste(f.resize((128 * SC, 32 * SC), Image.NEAREST), (x, y + 12))
sheet.save(out + "_sheet.png")
print(len(frames), "frames")
