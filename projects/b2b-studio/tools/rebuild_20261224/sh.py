import json,subprocess,os,math,concurrent.futures as cf
from PIL import Image,ImageDraw
import io
A=json.load(open("auto.json")); R=json.load(open("reps.json"))["reps"]
def card_body(m):
    B=json.load(open("build.json"))
    return B.get(m,{}).get("body")
order=sorted(R,key=lambda m:(A[m]["h"]>A[m]["w"],m))
json.dump(order,open("order.json","w"))
def one(i):
    m=order[i]; port=A[m]["h"]>A[m]["w"]
    body=card_body(m) or A[m]["dur"]-3
    tw,cols,rows=(230,7,2) if port else (384,4,4)
    raw=subprocess.run(["ffmpeg","-v","error","-threads","1","-t",f"{body}","-i",f"films/{m}.mp4","-vf",f"fps=1,scale={tw}:-2","-f","image2pipe","-vcodec","bmp","-"],capture_output=True).stdout
    ims=[];o=0
    while o<len(raw):
        n=int.from_bytes(raw[o+2:o+6],"little"); ims.append(Image.open(io.BytesIO(raw[o:o+n])).convert("RGB")); o+=n
    per=cols*rows;out=[]
    for k in range(0,len(ims),per):
        ch=ims[k:k+per]; w,h=ch[0].size; s=Image.new("RGB",(w*cols,h*math.ceil(len(ch)/cols)),(60,0,60)); d=ImageDraw.Draw(s)
        for j,im in enumerate(ch):
            x,y=(j%cols)*w,(j//cols)*h; s.paste(im,(x,y)); d.rectangle([x,y+h-14,x+70,y+h],fill=(255,255,0)); d.text((x+3,y+h-12),f"F{i:03d} {k+j}s",fill=(0,0,0))
        p=f"vs/F{i:03d}_{k//per+1}.png"; s.save(p); out.append(p)
    return i,out
os.makedirs("vs",exist_ok=True)
with cf.ThreadPoolExecutor(2) as ex: S=dict(ex.map(one,range(len(order))))
G=8; groups=[[] for _ in range(G)]; load=[0]*G
for i in sorted(S,key=lambda i:-len(S[i])):
    g=load.index(min(load)); groups[g].append(i); load[g]+=len(S[i])
for g in range(G): open(f"group_{g}.txt","w").write("\n".join(p for i in sorted(groups[g]) for p in S[i])+"\n")
print("sheets",sum(load),load)
