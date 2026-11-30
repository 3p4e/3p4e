import cv2,numpy as np,glob,json
fs=sorted(glob.glob("fr/*.png")); med=np.load("med.npy"); H,W=1280,704
T3=json.load(open("track3.json")); C=np.array([r["C"] for r in T3])
yy,xx=np.mgrid[0:H,0:W]; NB=60; S=14
cands=[]; D=[]
for i,f in enumerate(fs):
    cx,cy=C[i]; d=np.abs(cv2.imread(f).astype(np.float32)-med).sum(-1); D.append(d)
    r=np.hypot(xx-cx,yy-cy); th=np.degrees(np.arctan2(yy-cy,xx-cx))%180
    ring=(r>55)&(r<330)&(d>50)
    h=np.bincount((th[ring]/3).astype(int)%NB,weights=r[ring],minlength=NB)
    h=np.convolve(np.r_[h[-2:],h,h[:2]],np.ones(3)/3,"same")[2:-2]; h=h/(h.max()+1e-6)
    pk=[k for k in range(NB) if h[k]>=h[k-1] and h[k]>=h[(k+1)%NB]]; pk=sorted(pk,key=lambda k:-h[k])[:4]
    cands.append([(k*3+1.5,h[k]) for k in pk])
# DP over frames S..end: prefer steady rotation, delta mod 180 in [12,45]
def pen(a,b):
    dd=(b-a)%180
    return 0 if 12<=dd<=45 else min(abs(dd-12),abs(dd-45))/10
n=len(fs); cost=[{j:-c[1] for j,c in enumerate(cands[S])}]; back=[{}]
for t in range(S+1,n):
    cc={}; bb={}
    for j,(a,s) in enumerate(cands[t]):
        best=min(((cost[-1][q]+pen(cands[t-1][q][0],a)),q) for q in cost[-1]); cc[j]=best[0]-s; bb[j]=best[1]
    cost.append(cc); back.append(bb)
j=min(cost[-1],key=cost[-1].get); path=[j]
for t in range(len(cost)-1,0,-1): j=back[t][j]; path.append(j)
path=path[::-1]; ang=[None]*S+[cands[S+t][path[t]][0] for t in range(len(path))]
# extents along the chosen orientation, both directions; smoothed
def ext(d,cx,cy,a):
    best=0; t=np.radians(a)
    for rr in range(55,340,4):
        x,y=int(cx+rr*np.cos(t)),int(cy+rr*np.sin(t))
        if 0<=x<W and 0<=y<H and d[max(0,y-3):y+4,max(0,x-3):x+4].max()>50: best=rr
    return best
E=[(ext(D[i],*C[i],ang[i]),ext(D[i],*C[i],ang[i]+180)) if ang[i] is not None else (0,0) for i in range(n)]
steps=[(ang[t+1]-ang[t])%180 for t in range(S,n-1)]
json.dump(dict(C=C.tolist(),ang=ang,E=E,S=S),open("track4.json","w"))
print("steps deg/frame:",[round(x) for x in steps])
tiles=[]
for i in range(S,n,3):
    im=cv2.imread(fs[i]); c=(int(C[i][0]),int(C[i][1]))
    for a,e,col in ((ang[i],E[i][0],(0,0,255)),(ang[i]+180,E[i][1],(0,255,0))):
        t=np.radians(a); cv2.line(im,c,(int(c[0]+e*np.cos(t)),int(c[1]+e*np.sin(t))),col,5)
    tiles.append(cv2.resize(im,(140,254)))
rows=[np.hstack(tiles[k:k+12]+[np.zeros((254,140,3),np.uint8)]*(12-len(tiles[k:k+12]))) for k in range(0,len(tiles),12)]
cv2.imwrite("dbg4.jpg",np.vstack(rows))
