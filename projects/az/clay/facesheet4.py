import cv2,glob,os,numpy as np
H=300; tiles=[]
for f in sorted(glob.glob('/workspace/mt4/kf/*.png')):
    b=os.path.basename(f); a=cv2.imread(f'/workspace/mt3/kf_orig/{b}'); x=cv2.imread(f)
    a=cv2.resize(a,(int(a.shape[1]*H/a.shape[0]),H)); x=cv2.resize(x,(a.shape[1],H)); t=np.vstack([a,x]); cv2.putText(t,b[:-4],(6,24),0,0.7,(0,255,255),2); tiles.append(t)
rows=[];cur=[];w=0
for t in tiles:
    if w+t.shape[1]>2600 and cur: rows.append(cur);cur=[];w=0
    cur.append(t);w+=t.shape[1]
rows.append(cur); W=max(sum(t.shape[1] for t in r) for r in rows)
img=np.vstack([np.hstack(r+([np.zeros((2*H,W-sum(t.shape[1] for t in r),3),np.uint8)] if sum(t.shape[1] for t in r)<W else [])) for r in rows])
ref=cv2.imread('/workspace/soul/front.png'); ref=cv2.resize(ref,(int(ref.shape[1]*2*H/ref.shape[0]),2*H))
img=np.vstack([np.hstack([ref,np.zeros((2*H,W-ref.shape[1],3),np.uint8)]),img]); cv2.imwrite('/workspace/facesheet4.jpg',img,[cv2.IMWRITE_JPEG_QUALITY,80])
# close-up crops sheet: original crop | edited crop (what the face step actually produced)
cs=[]
for f in sorted(glob.glob('/workspace/fc4/edited/*.png'))[:24]:
    b=os.path.basename(f); o=cv2.resize(cv2.imread(f'/workspace/fc4/crops/{b}'),(240,240)); e=cv2.resize(cv2.imread(f),(240,240)); t=np.hstack([o,e]); cv2.putText(t,b[:-4],(4,18),0,0.55,(0,255,255),2); cs.append(t)
if cs:
    rows=[np.hstack(cs[i:i+6]+[np.zeros((240,480,3),np.uint8)]*(6-len(cs[i:i+6]))) for i in range(0,len(cs),6)]
    cv2.imwrite('/workspace/facecrops4.jpg',np.vstack(rows),[cv2.IMWRITE_JPEG_QUALITY,82])
print('sheets ok')
