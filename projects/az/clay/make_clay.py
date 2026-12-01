#!/usr/bin/env python3
"""Reference segment -> grey clay layout (depth only: movement and camera, no face, clothes or graphics).
Depth Anything V2 Small per frame, light temporal smoothing, normals -> lambert grey shading, padded to the target aspect
with an edge-extended clay plate, frames padded to 8k+1 (min 17) by holding the last frame. Output 24 fps.
usage: make_clay.py <ref.mp4> <out_v.mp4> <out_h.mp4>"""
import sys,cv2,numpy as np,torch
from transformers import pipeline
src,ov,oh=sys.argv[1:4]
pipe=getattr(sys.modules[__name__],"_P",None) or pipeline("depth-estimation",model="depth-anything/Depth-Anything-V2-Small-hf",device=0)
cap=cv2.VideoCapture(src); fr=[]
while True:
    ok,f=cap.read()
    if not ok: break
    fr.append(f)
from PIL import Image
D=[]; prev=None
for f in fr:
    d=np.array(pipe(Image.fromarray(cv2.cvtColor(f,cv2.COLOR_BGR2RGB)))["predicted_depth"],np.float32)
    d=cv2.resize(d,(f.shape[1],f.shape[0])); d=(d-d.min())/(np.ptp(d)+1e-6)
    prev=d if prev is None else 0.6*d+0.4*prev; D.append(prev)
def clay(d):
    z=cv2.GaussianBlur(d,(0,0),1.2)*60
    gx=cv2.Sobel(z,cv2.CV_32F,1,0,ksize=3); gy=cv2.Sobel(z,cv2.CV_32F,0,1,ksize=3)
    n=np.dstack([-gx,-gy,np.ones_like(z)]); n/=np.linalg.norm(n,axis=2,keepdims=True)
    L=np.array([-0.45,-0.55,0.7]); L/=np.linalg.norm(L)
    s=np.clip((n*L).sum(2),0,1)*0.75+0.2+0.1*d
    return (np.clip(s,0,1)*235).astype(np.uint8)
C=[clay(d) for d in D]
n=len(C); k=max(2,-(-(n-1)//8)); tgt=8*k+1; C+= [C[-1]]*(tgt-n)
def pad(img,W,H,val=128):
    h,w=img.shape[:2]; s=min(W/w,H/h); im=cv2.resize(img,(int(w*s),int(h*s)),interpolation=cv2.INTER_AREA)
    y=(H-im.shape[0])//2; x=(W-im.shape[1])//2
    return cv2.copyMakeBorder(im,y,H-im.shape[0]-y,x,W-im.shape[1]-x,cv2.BORDER_CONSTANT,value=val)
for out,(W,H) in ((ov,(704,1280)),(oh,(1280,704))):
    vw=cv2.VideoWriter(out+".tmp.mp4",cv2.VideoWriter_fourcc(*"mp4v"),24,(W,H))
    for c in C: vw.write(cv2.cvtColor(pad(c,W,H),cv2.COLOR_GRAY2BGR))
    vw.release()
    import subprocess; subprocess.run(["ffmpeg","-v","error","-y","-i",out+".tmp.mp4","-c:v","libx264","-crf","16","-pix_fmt","yuv420p",out],check=True)
    import os; os.remove(out+".tmp.mp4")
for tag,(W,H) in (("v",(704,1280)),("h",(1280,704))):
    cv2.imwrite(src.replace("ref/","kf_in/").replace(".mp4",f"_{tag}.png"),pad(fr[0],W,H,(128,128,128)))
print(src,n,"->",tgt)
