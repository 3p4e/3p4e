import json,numpy as np,cv2,glob,sys
R=json.load(open("trk.json")); S=json.load(open("solve.json")); N=len(S); H,W=1280,704
L=np.full(N,np.nan)
for i,(r,s) in enumerate(zip(R,S)):
    if r["tipt"] is not None:
        tip=np.array(r["p"])+np.array(r["d"])*r["tipt"]; L[i]=np.hypot(*(np.array(s["fist"])-tip))
L[1:20]=np.nan; ok=~np.isnan(L); L=np.interp(np.arange(N),np.nonzero(ok)[0],L[ok])
L=np.convolve(np.pad(L,3,mode='edge'),np.ones(7)/7,'valid')
GOLD=np.array([60,185,255],np.float32); CORE=np.array([235,250,255],np.float32)
dbg="dbg" in sys.argv; fs=sorted(glob.glob("fr/*.png"))
for i,f in enumerate(fs):
    if dbg and i not in (0,10,40,80,120): continue
    im=cv2.imread(f).astype(np.float32); s=S[i]; a=np.radians(s["ang"]); d=np.array([np.cos(a),np.sin(a)])
    F=np.array(s["fist"]); T=F-d*L[i]
    up0,up1=T, T+d*240; lo0,lo1=F+d*34, F+d*420
    core=np.zeros((H,W),np.float32); w=13
    for A,B in ((up0,up1),(lo0,lo1)): cv2.line(core,tuple(int(v) for v in A),tuple(int(v) for v in B),1.0,w,cv2.LINE_AA)
    core=cv2.GaussianBlur(core,(0,0),1.2)
    hum=1.0+0.04*np.sin(i*1.9)
    halo=cv2.GaussianBlur(core,(0,0),10)*2.2+cv2.GaussianBlur(core,(0,0),36)*1.8
    spill=cv2.GaussianBlur(core,(0,0),130)*4.0
    add=(core[...,None]*CORE+np.clip(halo,0,1.5)[...,None]*GOLD*0.85+np.clip(spill,0,1)[...,None]*GOLD*0.5)*hum
    out=np.clip(255-(255-im)*(1-np.clip(add/255,0,1)),0,255).astype(np.uint8)
    cv2.imwrite(f"out/{i:04d}.png" if not dbg else f"dbg_{i}.png",out)
