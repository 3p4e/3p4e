from PIL import Image, ImageDraw, ImageFont
import os
B=os.path.join(os.path.dirname(os.path.abspath(__file__)),"..","brand")+"/"
BG,GOLD,WHITE=(13,13,15),(242,193,78),(242,240,234)
F=lambda n,s: ImageFont.truetype(B+"fonts/"+n,s)
def fit(im,w=None,h=None):
    k=(w/im.width) if w else (h/im.height); return im.resize((round(im.width*k),round(im.height*k)),Image.LANCZOS)
# banner 2560x1440; safe area (all devices) 1546x423 in the centre
W,H=2560,1440
ban=Image.new("RGB",(W,H),BG); d=ImageDraw.Draw(ban)
logo=fit(Image.open(B+"lockup_mark_stack_3000.png"),w=800)
t1=F("Oswald-600.ttf",58); t2=F("RussoOne-400.ttf",40)
lines=[("AI films for every sector.",t1,WHITE),("bigdogma.tech",t2,GOLD)]
th=[d.textbbox((0,0),s,font=f) for s,f,_ in lines]
total=logo.height+30+ (th[0][3]-th[0][1]) +22+(th[1][3]-th[1][1])
y=(H-total)//2; ban.paste(logo,((W-logo.width)//2,y),logo); y+=logo.height+30
for (s,f,c),bb,gap in zip(lines,th,(22,0)):
    d.text(((W-(bb[2]-bb[0]))//2-bb[0],y-bb[1]),s,font=f,fill=c); y+=bb[3]-bb[1]+gap
print("content height",total,"logo",logo.size)
ban.save("youtube_banner_2560x1440.png",optimize=True)
# profile 800x800, shown as a circle
p=Image.new("RGB",(800,800),BG); m=Image.open(B+"mark_bd_M2_P3_gold.png").convert("RGBA"); m=m.crop(m.getbbox()); m=fit(m,w=560)
p.paste(m,((800-m.width)//2,(800-m.height)//2),m); p.save("youtube_profile_800.png",optimize=True)
# preview: safe area box and circle crop
pv=ban.copy(); dv=ImageDraw.Draw(pv); dv.rectangle([(W-1546)//2,(H-423)//2,(W+1546)//2,(H+423)//2],outline=(0,200,255),width=4)
pv=pv.resize((1280,720)); mask=Image.new("L",(800,800),0); ImageDraw.Draw(mask).ellipse([0,0,799,799],fill=255)
c=Image.new("RGB",(800,800),(255,255,255)); c.paste(p,(0,0),mask)
sh=Image.new("RGB",(1280,1040),(80,80,80)); sh.paste(pv,(0,0)); sh.paste(c.resize((300,300)),(490,730)); sh.save("preview.png")
