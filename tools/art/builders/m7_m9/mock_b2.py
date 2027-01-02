# Plan b, round 2: no fraction. A = "LOADED" + value; B = "TORPEDO"/"SHELL" over "LOADED" + value.
from PIL import Image, ImageDraw, ImageFont
I="E:/MPF/wows/wows-dev/World-of-Warships-pinball/images"
F=ImageFont.truetype("E:/MPF/wows/wows-dev/World-of-Warships-pinball/fonts/Quadrit.ttf",10)
def L(n): return Image.open(f"{I}/{n}.png").convert("RGBA")
def comp(ns):
    b=Image.new("RGBA",(128,32),(0,0,0,0))
    for n in ns: b.alpha_composite(L(n))
    return b
def text_rows(img,x,top,s,col):
    """Draw s so that its glyphs start on row 'top'."""
    m=Image.new("L",(128,64),0); d=ImageDraw.Draw(m); d.fontmode="1"; d.text((x,16),s,font=F,fill=255)
    bb=m.getbbox(); m=m.crop((0,bb[1]-top,128,bb[1]-top+32))
    img.paste(Image.new("RGBA",(128,32),col+(255,)),(0,0),m)
def wid(s):
    m=Image.new("L",(300,40),0); d=ImageDraw.Draw(m); d.fontmode="1"; d.text((0,0),s,font=F,fill=255); return m.getbbox()[2]
full=comp(["m7_launcher_top","m7_launcher_torpedo_1","m7_launcher_torpedo_2","m7_launcher_lamp_1","m7_launcher_lamp_2","m7_launcher_clamps"])
a7=Image.new("RGBA",(128,32),(0,0,0,255)); a7.alpha_composite(full.crop((8,0,16,32)),(0,0)); a7.alpha_composite(full.crop((84,0,128,32)),(8,0))
full9=comp(["m9_turret_top","m9_turret_shell_1","m9_turret_shell_2","m9_turret_lamp_1","m9_turret_lamp_2"])
a9=Image.new("RGBA",(128,32),(0,0,0,255)); a9.alpha_composite(full9.crop((0,0,48,32)),(0,0)); a9.alpha_composite(full9.crop((120,0,128,32)),(46,0))
VAL="30,000,000"; X0=54; W=128-X0
def cx(s): return X0+(W-wid(s))//2
out=[]
for art,word,col in ((a7,"TORPEDO",(0,255,255)),(a9,"SHELL",(255,130,0))):
    im=art.copy(); text_rows(im,cx("LOADED"),5,"LOADED",col); text_rows(im,cx(VAL),20,VAL,(255,255,255)); out.append(im)   # A
    im=art.copy(); text_rows(im,cx(word),0,word,col); text_rows(im,cx("LOADED"),11,"LOADED",col); text_rows(im,cx(VAL),22,VAL,(255,255,255)); out.append(im)   # B
for i,name in enumerate(["merge_m7_a","merge_m7_b","merge_m9_a","merge_m9_b"]):
    out[i].convert("RGB").resize((512,128),Image.NEAREST).save(f"sk/{name}.png")
sc=4; sheet=Image.new("RGB",(2*(128*sc+10)+10,2*(32*sc+24)+10),(28,28,34)); d=ImageDraw.Draw(sheet)
for i,im in enumerate(out):
    x=10+(i%2)*(128*sc+10); y=10+(i//2)*(32*sc+24); d.text((x,y),["mode_7 A: LOADED","mode_7 B: TORPEDO / LOADED","mode_9 A: LOADED","mode_9 B: SHELL / LOADED"][i],fill=(255,255,0))
    sheet.paste(im.convert("RGB").resize((128*sc,32*sc),Image.NEAREST),(x,y+14))
sheet.save("mock_b2.png")
