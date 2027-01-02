# hides a join between two clips in camera overexposure (1 flash, about 0.5 s): flash_join.py A B CUT_A_AT USE_B_UNTIL OUT  (25 fps; any size, A and B the same:
# small takes 512x896 or clips sharpened with SeedVR2, 1088x1904. Until 2 Jan 2027 it took 512x896 only and could scramble other sizes without an error.)
import sys, subprocess, numpy as np
from PIL import Image, ImageFilter
A,B,C,E,O=sys.argv[1],sys.argv[2],float(sys.argv[3]),float(sys.argv[4]),sys.argv[5]; F=25
def size(f): return tuple(map(int,subprocess.run(["ffprobe","-v","error","-select_streams","v:0","-show_entries","stream=width,height","-of","csv=p=0:s=x",f],capture_output=True,text=True,check=True).stdout.strip().split("x")[:2]))
W,H=size(A); S=max(1,round(W/128))   # the glow is made on a picture about 128 wide, so it looks the same at every size
if size(B)!=(W,H): raise SystemExit(f"STOP: {A} is {W}x{H}, {B} is {'x'.join(map(str,size(B)))}: bring both to one size first")
def rd(f,t):
    d=subprocess.run(["ffmpeg","-v","error","-i",f,"-t",str(t),"-vf",f"fps={F}","-f","rawvideo","-pix_fmt","rgb24","-"],capture_output=True,check=True).stdout
    return np.frombuffer(d,np.uint8).reshape(-1,H,W,3)
def hot(x,g,veil):
    l=(x/255.0)**2.2
    small=Image.fromarray(x).resize((W//S,H//S)).filter(ImageFilter.GaussianBlur(14)).resize((W,H),Image.BICUBIC); b=(np.asarray(small)/255.0)**2.2
    l=l*g+b*(g-1)*.8+veil*np.array([1.,.93,.80]); l=np.where(l>.7,.7+.3*(1-np.exp(-(l-.7)/.3)),l)
    return (np.clip(l,0,1)**(1/2.2)*255).astype(np.uint8)
a,b=rd(A,C),rd(B,E); up=[(1.5,0),(3,.02),(8,.15),(25,.8)]; dn=[(60,3.5),(40,2.0),(22,.9),(13,.42),(8,.2),(5.2,.09),(3.6,.04),(2.6,.015),(2,0),(1.6,0),(1.35,0),(1.2,0),(1.08,0)]
p=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(F),"-i","-","-c:v","libx264","-crf","15","-preset","slow","-pix_fmt","yuv420p","-movflags","+faststart",O],stdin=subprocess.PIPE)
for i,x in enumerate(a): k=i-(len(a)-len(up)); p.stdin.write((hot(x,*up[k]) if k>=0 else x).tobytes())
for i,x in enumerate(b): p.stdin.write((hot(x,*dn[i]) if i<len(dn) else x).tobytes())
p.stdin.close(); p.wait(); print(len(a),len(b),(len(a)+len(b))/F)
