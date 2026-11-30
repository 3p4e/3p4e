import cv2,numpy as np,glob,json
fs=sorted(glob.glob("fr/*.png")); H,W=1280,704; res=[]; prevx=W*0.5
for i,f in enumerate(fs):
    im=cv2.imread(f); g=cv2.GaussianBlur(cv2.cvtColor(im,cv2.COLOR_BGR2GRAY).astype(np.float32),(0,0),2)
    pts=[]
    for y in range(20,H-20,16):
        row=g[y]; lo,hi=int(max(30,prevx-110)),int(min(W-30,prevx+110))
        xs=np.arange(lo,hi); dark=row[lo:hi]; side=np.array([(row[x-28]+row[x+28])/2 for x in xs])
        c=side-dark; k=int(c.argmax())
        if c[k]>18: pts.append((xs[k],y,c[k]))
    P=np.array(pts,float)
    best=None
    for _ in range(200):   # RANSAC line x = a + b*y
        s=P[np.random.choice(len(P),2,replace=False)]
        if s[0,1]==s[1,1]: continue
        b=(s[1,0]-s[0,0])/(s[1,1]-s[0,1]); a=s[0,0]-b*s[0,1]
        inl=np.abs(P[:,0]-(a+b*P[:,1]))<6
        if best is None or inl.sum()>best[0]: best=(inl.sum(),a,b,inl)
    n,a,b,inl=best; A=np.polyfit(P[inl,1],P[inl,0],1); b,a=A[0],A[1]
    # fist band: skin pixels along the line
    ycc=cv2.cvtColor(im,cv2.COLOR_BGR2YCrCb); skin=[]
    for y in range(0,H,4):
        x=int(a+b*y)
        if 0<=x<W:
            p=ycc[y,max(0,x-4):x+5]; skin.append(((p[:,1]>138)&(p[:,1]<178)&(p[:,2]>80)&(p[:,2]<128)).mean()>0.5)
        else: skin.append(False)
    sk=np.array(skin); ys=np.nonzero(sk[int(H*0.35/4):])[0]
    if len(ys): f0=(ys.min()+int(H*0.35/4))*4; f1=(ys.max()+int(H*0.35/4))*4
    else: f0,f1=int(H*.6),int(H*.75)
    res.append(dict(a=float(a),b=float(b),f0=int(f0),f1=int(f1),n=int(n))); prevx=a+b*H/2
json.dump(res,open("line.json","w"))
# smooth
R=res; K=5
for key in ("a","b","f0","f1"):
    v=np.array([r[key] for r in R],float); vs=np.array([np.median(v[max(0,i-K):i+K+1]) for i in range(len(v))])
    for r,x in zip(R,vs): r[key]=float(x)
json.dump(R,open("line_s.json","w"))
print("inliers median",np.median([r["n"] for r in res]),"fist band",R[0]["f0"],R[0]["f1"],"->",R[-1]["f0"],R[-1]["f1"])
