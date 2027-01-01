# hides a join between two clips in camera overexposure (1 flash, about 0.5 s): flash_join.py A B CUT_A_AT USE_B_UNTIL OUT  (512x896, 25 fps)
import sys, subprocess, numpy as np
from PIL import Image, ImageFilter
A,B,C,E,O=sys.argv[1],sys.argv[2],float(sys.argv[3]),float(sys.argv[4]),sys.argv[5]; W,H,F=512,896,25
def rd(f,t):
    d=subprocess.run(["ffmpeg","-v","error","-i",f,"-t",str(t),"-vf",f"fps={F}","-f","rawvideo","-pix_fmt","rgb24","-"],capture_output=True,check=True).stdout
    return np.frombuffer(d,np.uint8).reshape(-1,H,W,3)
def hot(x,g,veil):
    l=(x/255.0)**2.2
    small=Image.fromarray(x).resize((W//4,H//4)).filter(ImageFilter.GaussianBlur(14)).resize((W,H),Image.BICUBIC); b=(np.asarray(small)/255.0)**2.2
    l=l*g+b*(g-1)*.8+veil*np.array([1.,.93,.80]); l=np.where(l>.7,.7+.3*(1-np.exp(-(l-.7)/.3)),l)
    return (np.clip(l,0,1)**(1/2.2)*255).astype(np.uint8)
a,b=rd(A,C),rd(B,E); up=[(1.5,0),(3,.02),(8,.15),(25,.8)]; dn=[(60,3.5),(40,2.0),(22,.9),(13,.42),(8,.2),(5.2,.09),(3.6,.04),(2.6,.015),(2,0),(1.6,0),(1.35,0),(1.2,0),(1.08,0)]
p=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(F),"-i","-","-c:v","libx264","-crf","15","-preset","slow","-pix_fmt","yuv420p","-movflags","+faststart",O],stdin=subprocess.PIPE)
for i,x in enumerate(a): k=i-(len(a)-len(up)); p.stdin.write((hot(x,*up[k]) if k>=0 else x).tobytes())
for i,x in enumerate(b): p.stdin.write((hot(x,*dn[i]) if i<len(dn) else x).tobytes())
p.stdin.close(); p.wait(); print(len(a),len(b),(len(a)+len(b))/F)
