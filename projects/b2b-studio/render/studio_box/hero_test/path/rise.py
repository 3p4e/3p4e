import cv2, numpy as np
im=cv2.imread("K3.jpg"); P=cv2.imread("plate.png"); H,W=im.shape[:2]; s=W/2000; x0,y0,x1,y1=[int(v*s) for v in (560,55,1660,775)]
c=im[y0:y1,x0:x1]; p=P[y0:y1,x0:x1]; k=1100/c.shape[1]; q=cv2.resize(c,None,fx=k,fy=k,interpolation=cv2.INTER_AREA); b=cv2.resize(p,None,fx=k,fy=k,interpolation=cv2.INTER_AREA)
g=cv2.GaussianBlur(q,(0,0),2); d=cv2.GaussianBlur(np.abs(q.astype(float)-b).max(2),(0,0),2)
m=np.full(q.shape[:2],cv2.GC_PR_BGD,np.uint8); m[d<9]=cv2.GC_BGD; m[(d>30)&(g.max(2)<140)]=cv2.GC_PR_FGD
yy,xx=np.mgrid[0:q.shape[0],0:q.shape[1]]; m[yy>712]=0; m[(xx<112)&(yy>158)]=0            # wall below the claws, flag
m[(xx>590)&(xx<725)&(yy>350)&(yy<500)&(d>14)]=1; m[(yy>575)&(xx>370)&(xx<720)&(g.max(2)>112)]=0; m[(yy>540)&(xx>720)&(g.max(2)>135)]=0
a,z=np.zeros((1,65)),np.zeros((1,65)); cv2.grabCut(q,m,None,a,z,8,cv2.GC_INIT_WITH_MASK)
r=((m==1)|(m==3)).astype(np.uint8)*255; r=cv2.morphologyEx(r,cv2.MORPH_OPEN,np.ones((3,3),np.uint8)); n,l,st,_=cv2.connectedComponentsWithStats(r); r=np.isin(l,[i for i in range(1,n) if st[i,4]>2500]).astype(np.uint8)*255; r[540:,780:]=0
r=cv2.GaussianBlur(cv2.resize(r,(c.shape[1],c.shape[0]),interpolation=cv2.INTER_CUBIC),(0,0),1.2); cv2.imwrite("d3.png",np.dstack([c,r]))
v=c*(r[...,None]/255.)+np.array([80,200,80])*(1-r[...,None]/255.); cv2.imwrite("vd3.png",cv2.resize(v.astype(np.uint8),None,fx=k,fy=k))
src=open("stage.py").read(); exec(src[src.index("def put"):src.index('put("d1')].replace("Q=P.copy()","Q=P.astype(np.float32).copy()"))
put("d3.png",1005,535,.42,"rise1.png",.4); put("d3.png",1050,455,.68,"rise2.png")
w=np.zeros((H,W),np.float32); cv2.fillPoly(w,[(np.array([[985,800],[1230,790],[1560,850],[2000,1010],[2000,1125],[1240,1125],[1010,940]])*s).astype(int)],1); w=cv2.GaussianBlur(w,(0,0),14)[...,None]
cv2.imwrite("flare2.png",(im*(1-w)+P*w).astype(np.uint8))
for n in ("rise1","rise2","flare2"): cv2.imwrite(f"f_{n}.jpg",cv2.resize(cv2.imread(n+".png"),(1935,1088),interpolation=cv2.INTER_AREA)[:,7:1927],[1,96])
