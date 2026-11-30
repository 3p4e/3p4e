import cv2,numpy as np,glob,json
T=json.load(open("track4.json")); C=np.array(T["C"]); S=T["S"]; fs=sorted(glob.glob("fr/*.png")); n=len(fs)
a=np.array([x if x is not None else np.nan for x in T["ang"]]); E=np.array(T["E"],float)
u=a.copy()
for t in range(S+1,n): u[t]=u[t-1]+((a[t]-a[t-1])%180)      # unwrapped per-frame detections (no integration of smoothed steps)
Us=u.copy()
for t in range(S+1,n-1):                                      # an outlier: far from the midpoint of its neighbours -> replace by it
    mid=(u[t-1]+u[t+1])/2
    if abs(u[t]-mid)>14: Us[t]=mid
def med(x,k): return np.array([np.nanmedian(x[max(S,i-k):i+k+1]) for i in range(n)])
L1=np.clip(med(E[:,0],4),170,320); L2=np.clip(med(E[:,1],4),170,320)
Cs=C.copy()
L1=np.clip(L1+35,200,350); L2=np.clip(L2+35,200,350)
for t in range(1,n-1): Cs[t]=(C[t-1]+2*C[t]+C[t+1])/4
OUT="glow_w"; import os; os.makedirs(OUT,exist_ok=True)
GOLD=np.array([60,185,255],np.float32); CORE=np.array([235,250,255],np.float32)
for t in range(n):
    im=cv2.imread(fs[t]).astype(np.float32)
    if t<S or np.isnan(Us[t]): cv2.imwrite(f"{OUT}/{t:04d}.png",im.astype(np.uint8)); continue
    core=np.zeros(im.shape[:2],np.float32); halo=np.zeros_like(core)
    prev=Us[t-1] if t>S else Us[t]
    for k,w in [(j/32, 1.0 if j==32 else 0.62+0.2*(j/32)) for j in range(33)]:      # motion trail: sub-steps from previous angle
        ang=np.radians(prev+(Us[t]-prev)*k); c=Cs[t]
        for s,L in ((1,L1[t]),(-1,L2[t])):
            d=np.array([np.cos(ang),np.sin(ang)])*s; p0=c+d*42; p1=c+d*L
            tmp=np.zeros_like(core); cv2.line(tmp,tuple(p0.astype(int)),tuple(p1.astype(int)),1.0,7 if k==1 else 9,cv2.LINE_AA); core=np.maximum(core,tmp*w)
    core=np.clip(core,0,1)
    halo=cv2.GaussianBlur(core,(0,0),7)*1.6+cv2.GaussianBlur(core,(0,0),22)*1.2
    spill=np.zeros_like(core); cv2.circle(spill,tuple(Cs[t].astype(int)),230,1,-1); spill=cv2.GaussianBlur(spill,(0,0),90)*0.22
    add=core[...,None]*CORE*1.0+np.clip(halo,0,1.5)[...,None]*GOLD*0.85+spill[...,None]*GOLD*0.5
    out=255-(255-im)*(1-np.clip(add/255,0,1))          # screen blend
    cv2.imwrite(f"{OUT}/{t:04d}.png",np.clip(out,0,255).astype(np.uint8))
print("rendered",n)
