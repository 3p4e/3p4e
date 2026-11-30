import cv2,numpy as np,glob,json
fs=sorted(glob.glob("fr/*.png")); H,W=1280,704
# line as point p (on staff) + unit dir d (pointing down-right)
p=np.array([42.,440.]); d=np.array([np.cos(np.radians(31)),np.sin(np.radians(31))])
res=[]
for i,f in enumerate(fs):
    im=cv2.imread(f); g=cv2.cvtColor(im,cv2.COLOR_BGR2GRAY)
    e=cv2.Canny(cv2.GaussianBlur(g,(3,3),0),20,60)
    L=cv2.HoughLinesP(e,1,np.pi/720,30,minLineLength=50,maxLineGap=15)
    L=L.reshape(-1,4).astype(float) if L is not None else np.zeros((0,4))
    n=np.array([-d[1],d[0]]); pts=[];wts=[]
    for x1,y1,x2,y2 in L:
        v=np.array([x2-x1,y2-y1]); ln=np.hypot(*v); u=v/ln
        if abs(u@d)<np.cos(np.radians(5)): continue
        if max(abs((np.array([x1,y1])-p)@n),abs((np.array([x2,y2])-p)@n))>14: continue
        pts+= [(x1,y1),(x2,y2)]; wts+=[ln,ln]
    if len(pts)>=4:
        P=np.array(pts); w=np.array(wts); c=(P*w[:,None]).sum(0)/w.sum()
        C=np.cov((P-c).T,aweights=w); ev,evec=np.linalg.eigh(C); dn=evec[:,1]
        if dn[0]<0: dn=-dn
        t=(P-c)@dn; tip=c+dn*t.min()
        d=dn; p=c
    else: tip=None
    # tip estimate: project along line from c; use previous if missing
    tipt=float(((tip-p)@d)) if tip is not None else None
    # right fist: skin samples along the line, lower-right half
    ycc=cv2.cvtColor(im,cv2.COLOR_BGR2YCrCb); sk=[]
    for t in range(-600,800,4):
        x,y=(p+d*t).astype(int)
        if 0<=x<W and 0<=y<H:
            q=ycc[max(0,y-6):y+7,max(0,x-6):x+7].reshape(-1,3)
            sk.append((t,((q[:,1]>135)&(q[:,1]<180)&(q[:,2]>78)&(q[:,2]<130)).mean()))
    res.append(dict(p=p.tolist(),d=d.tolist(),tipt=tipt,skin=sk,n=len(pts)))
json.dump(res,open("trk.json","w")); print("frames",len(res),"segs median",np.median([r["n"] for r in res]),"missing tip",sum(r["tipt"] is None for r in res))
