# Mock-ups for plan b: status art on the left, text + value on the right (real Quadrit 10 font,
# rendered without antialiasing). Only a sketch: the art is cropped from the current pictures.
from PIL import Image, ImageDraw, ImageFont
I="E:/MPF/wows/wows-dev/World-of-Warships-pinball/images"
F=ImageFont.truetype("E:/MPF/wows/wows-dev/World-of-Warships-pinball/fonts/Quadrit.ttf",10)
def L(n): return Image.open(f"{I}/{n}.png").convert("RGBA")
def comp(ns):
    b=Image.new("RGBA",(128,32),(0,0,0,0))
    for n in ns: b.alpha_composite(L(n))
    return b
def text(img,x,y,s,col):
    m=Image.new("L",(128,32),0); d=ImageDraw.Draw(m); d.fontmode="1"; d.text((x,y),s,font=F,fill=255)
    img.paste(Image.new("RGBA",(128,32),col+(255,)),(0,0),m)
def width(s):
    m=Image.new("L",(300,32),0); d=ImageDraw.Draw(m); d.fontmode="1"; d.text((0,0),s,font=F,fill=255); return m.getbbox()[2]
out=[]
# mode_7: launcher squeezed: breech end x8..15 + muzzle part x88..127
full=comp(["m7_launcher_top","m7_launcher_torpedo_1","m7_launcher_torpedo_2","m7_launcher_lamp_1","m7_launcher_lamp_2","m7_launcher_clamps"])
a=Image.new("RGBA",(128,32),(0,0,0,255)); a.alpha_composite(full.crop((8,0,16,32)),(0,0)); a.alpha_composite(full.crop((84,0,128,32)),(8,0))
for val_on in (True,False):
    im=a.copy(); text(im,55,1,"TORPEDO 2/3",(0,255,255))
    if val_on: text(im,55,17,"30,000,000",(255,255,255))
    out.append(im)
full9=comp(["m9_turret_top","m9_turret_shell_1","m9_turret_shell_2","m9_turret_lamp_1","m9_turret_lamp_2"])
b=Image.new("RGBA",(128,32),(0,0,0,255)); b.alpha_composite(full9.crop((0,0,48,32)),(0,0)); b.alpha_composite(full9.crop((120,0,128,32)),(46,0))
for val_on in (True,False):
    im=b.copy(); text(im,60,1,"SHELL 2/3",(255,130,0))
    if val_on: text(im,60,17,"30,000,000",(255,255,255))
    out.append(im)
print({s:width(s) for s in ["TORPEDO 2/3","LOADED 2/3","SHELL 2/3","30,000,000","300,000,000","SHIP DESTROYED"]})
sc=5; sheet=Image.new("RGB",(2*(128*sc+10)+10,2*(32*sc+10)+10),(28,28,34))
for i,im in enumerate(out):
    sheet.paste(im.convert("RGB").resize((128*sc,32*sc),Image.NEAREST),(10+(i%2)*(128*sc+10),10+(i//2)*(32*sc+10)))
sheet.save("mock_b.png")
