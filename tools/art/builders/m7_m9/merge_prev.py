# Timed preview of the merged status pictures (shot 2): 25 FPS GIF + sheet. Labels drawn with the
# real Quadrit 10 font, centred in their 72 px box like horizontal_alignment = center.
from PIL import Image, ImageDraw, ImageFont
I="E:/MPF/wows/wows-dev/World-of-Warships-pinball/images"
F=ImageFont.truetype("E:/MPF/wows/wows-dev/World-of-Warships-pinball/fonts/Quadrit.ttf",10)
def L(n): return Image.open(f"{I}/{n}.png").convert("RGBA")
def label(img,x,top_row,s,col,w=72):
    m=Image.new("L",(256,64),0); d=ImageDraw.Draw(m); d.fontmode="1"; d.text((0,16),s,font=F,fill=255)
    bb=m.getbbox(); g=m.crop((bb[0],bb[1],bb[2],bb[3]))
    gx=int(x+(w-g.width)//2); t=Image.new("RGBA",(128,32),(0,0,0,0)); t.paste(Image.new("RGBA",g.size,col+(255,)),(gx,top_row),g); img.alpha_composite(t)
SLIDE={0.6:80,0.64:68,0.68:60,0.72:55,0.76:56}
def frame(base,old,new,lamps_old,lamp_new,t,col,blink):
    im=Image.new("RGBA",(128,32),(0,0,0,255)); im.alpha_composite(L(base))
    for o in old: im.alpha_composite(L(o))
    for o in lamps_old: im.alpha_composite(L(o))
    on = t>=0.6 or int(t/0.15)%2==0
    if on: im.alpha_composite(L(new)); im.alpha_composite(L(lamp_new))
    if t>=0.6:
        x=[v for k,v in sorted(SLIDE.items()) if k<=t+1e-6][-1]; label(im,x,5,"LOADED",col)
    if t>=0.72 and (not blink or int((t)/0.1)%2==0): label(im,56,20,"30,000,000",(255,255,255))
    return im.convert("RGB")
out=[]
for name,args in (("m7",("m7_launcher_short",["m7_launcher_short_torpedo_1"],"m7_launcher_short_torpedo_2",["m7_launcher_short_lamp_1"],"m7_launcher_short_lamp_2",(0,255,255))),
                  ("m9",("m9_turret_short",["m9_turret_short_shell_1"],"m9_turret_short_shell_2",["m9_turret_short_lamp_1"],"m9_turret_short_lamp_2",(255,130,0)))):
    fr=[frame(args[0],args[1],args[2],args[3],args[4],k*0.04,args[5],True) for k in range(50)]
    big=[f.resize((512,128),Image.NEAREST) for f in fr]; big[0].save(f"merge_{name}.gif",save_all=True,append_images=big[1:],duration=40,loop=0)
    out+= [frame(args[0],args[1],args[2],args[3],args[4],t,args[5],False) for t in (0.2,0.64,0.72,1.2)]
sh=Image.new("RGB",(4*(384+6),2*(96+6)),(28,28,34))
for i,f in enumerate(out): sh.paste(f.resize((384,96),Image.NEAREST),((i%4)*390,(i//4)*102))
sh.save("merge_sheet.png")
