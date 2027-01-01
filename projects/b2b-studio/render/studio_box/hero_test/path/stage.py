import cv2, numpy as np
K={i:cv2.imread(f"K{i}.jpg").astype(np.float32) for i in (1,2,3,4)}; H,W=K[1].shape[:2]; s=W/2000
def full(f,x0,y0):
    a=cv2.imread(f,-1)[...,3]; m=np.zeros((H,W),np.uint8); y,x=int(y0*s),int(x0*s); m[y:y+a.shape[0],x:x+a.shape[1]]=a; return m
m1=cv2.dilate(full("d1.png",1270,190),np.ones((25,25),np.uint8))>40; m2=cv2.dilate(full("d2.png",995,205),np.ones((25,25),np.uint8))>40
P=K[1].copy()
hole=np.zeros((H,W),np.uint8); hole[m1]=255; use=m1&~m2
A=cv2.GaussianBlur(use.astype(np.float32),(0,0),6)[...,None]; A=np.where(m2[...,None],0,A); P=P*(1-A)+K[2]*A
left=(m1&m2); print("still open",left.sum()); P=cv2.inpaint(P.astype(np.uint8),left.astype(np.uint8)*255,9,cv2.INPAINT_TELEA).astype(np.float32)
# undamaged wall top from picture 2 (without the small shadow in the back)
w=np.zeros((H,W),np.float32); cv2.fillPoly(w,[(np.array([[985,800],[1230,790],[1560,850],[2000,1010],[2000,1125],[1240,1125],[1010,940]])*s).astype(int)],1); w=cv2.GaussianBlur(w,(0,0),14)[...,None]; P=P*(1-w)+K[2]*w
cv2.imwrite("plate.png",P.astype(np.uint8))
def put(f,cx,cy,k,o,blur=0):
    d=cv2.imread(f,-1).astype(np.float32); a=d[...,3:]/255; pm=np.dstack([d[...,:3]*a,a]); pm=cv2.resize(pm,None,fx=k,fy=k,interpolation=cv2.INTER_AREA)
    if blur: pm=cv2.GaussianBlur(pm,(0,0),blur)
    h,w=pm.shape[:2]; x,y=int(cx*s-w/2),int(cy*s-h/2); Q=P.copy(); r=Q[y:y+h,x:x+w]; haze=np.array([150,130,115],np.float32)
    c=pm[...,:3]*(1-.12*(1-k)*2)+haze*pm[...,3:]*.12*(1-k)*2; Q[y:y+h,x:x+w]=r*(1-pm[...,3:])+c; cv2.imwrite(o,Q.clip(0,255).astype(np.uint8))
put("d1.png",880,215,.45,"far.png",.6); put("d2.png",1000,565,.55,"low.png",.4)
for a,b in (("far","far"),("low","low"),("K3","flare"),("K4","land")):
    i=cv2.imread(a+(".png" if a in("far","low") else ".jpg")); i=cv2.resize(i,(1935,1088),interpolation=cv2.INTER_AREA)[:,7:1927]; cv2.imwrite("f_"+b+".jpg",i,[1,96])
