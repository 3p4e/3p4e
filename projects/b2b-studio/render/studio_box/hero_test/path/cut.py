import cv2, numpy as np
def cut(f,x0,y0,x1,y1,dark,out):
    im=cv2.imread(f); s=im.shape[1]/2000; c=im[int(y0*s):int(y1*s),int(x0*s):int(x1*s)]; k=1000/c.shape[1]; q=cv2.resize(c,None,fx=k,fy=k,interpolation=cv2.INTER_AREA)
    g=cv2.GaussianBlur(q,(0,0),2); m=np.full(q.shape[:2],cv2.GC_PR_BGD,np.uint8); m[g.max(2)<dark]=cv2.GC_PR_FGD
    m[:6]=m[-6:]=0; m[:,:6]=m[:,-6:]=0
    a,b=np.zeros((1,65)),np.zeros((1,65)); cv2.grabCut(q,m,None,a,b,8,cv2.GC_INIT_WITH_MASK)
    r=((m==1)|(m==3)).astype(np.uint8)*255; r=cv2.morphologyEx(r,cv2.MORPH_OPEN,np.ones((3,3),np.uint8)); n,l,st,_=cv2.connectedComponentsWithStats(r); r=(l==1+st[1:,4].argmax()).astype(np.uint8)*255
    r=cv2.resize(r,(c.shape[1],c.shape[0]),interpolation=cv2.INTER_CUBIC); r=cv2.GaussianBlur(r,(0,0),1.2)
    cv2.imwrite(out,np.dstack([c,r])); v=c*(r[...,None]/255.)+np.array([80,200,80])*(1-r[...,None]/255.); cv2.imwrite("v"+out,cv2.resize(v.astype(np.uint8),None,fx=1000/c.shape[1],fy=1000/c.shape[1]))
cut("K1.jpg",1270,190,1715,345,85,"d1.png"); cut("K2.jpg",995,205,1800,675,95,"d2.png")
