import cv2,numpy as np,glob,json
fs=sorted(glob.glob("fr/*.png")); out=[]; prev=np.array([283,549.])
for i,f in enumerate(fs):
    im=cv2.imread(f); ycc=cv2.cvtColor(im,cv2.COLOR_BGR2YCrCb)
    sk=((ycc[...,1]>140)&(ycc[...,1]<175)&(ycc[...,2]>85)&(ycc[...,2]<125)&(ycc[...,0]>70)).astype(np.uint8)
    sk[:380]=0; sk[700:]=0; sk[:, 390:]=0; sk[:, :120]=0
    sk=cv2.morphologyEx(sk,cv2.MORPH_OPEN,np.ones((5,5),np.uint8))
    n,lab,st,cen=cv2.connectedComponentsWithStats(sk); c=prev
    if n>1:
        cand=[(st[k,cv2.CC_STAT_AREA]-0.5*np.hypot(*(cen[k]-prev)),k) for k in range(1,n) if st[k,cv2.CC_STAT_AREA]>150]
        if cand: k=max(cand)[1]; c=cen[k]
    c=0.6*np.array(c)+0.4*prev if i else np.array(c); out.append([float(c[0]),float(c[1])]); prev=np.array(c)
json.dump(out,open("fist.json","w"))
tiles=[]
for i in range(0,121,6):
    im=cv2.imread(fs[i]); cv2.circle(im,(int(out[i][0]),int(out[i][1])),12,(255,0,0),-1); tiles.append(cv2.resize(im,(176,320)))
rows=[np.hstack(tiles[k:k+11]+[np.zeros((320,176,3),np.uint8)]*(11-len(tiles[k:k+11]))) for k in range(0,len(tiles),11)]
cv2.imwrite("dbg_fist.jpg",np.vstack(rows)); print(out[::10])
