import cv2,json,numpy as np,glob,math
R=json.load(open("line_s.json")); fs=sorted(glob.glob("fr/*.png")); H,W=1280,704
GOLD=np.array([60,185,255],np.float32); CORE=np.array([235,250,255],np.float32); T0, GROW = 20, 8
for i,f in enumerate(fs):
    im=cv2.imread(f).astype(np.float32); r=R[i]
    k=(i-T0)/GROW
    if k<=0: cv2.imwrite(f"out/{i:04d}.png",im.astype(np.uint8)); continue
    e=1-(1-min(1,k))**3                                  # ease-out growth
    flick=1.0 if k>1.6 else (0.75+0.25*math.sin(i*2.7))  # brief flicker while it ignites
    up_end=r["f0"]-6-(r["f0"]-6)*e; lo_end=r["f1"]+6+(H-r["f1"]-6)*e
    X=lambda y:int(r["a"]+r["b"]*y)
    core=np.zeros((H,W),np.float32); wdt=int(max(22,0.24*(r["f1"]-r["f0"])))
    cv2.line(core,(X(r["f0"]-6),int(r["f0"]-6)),(X(up_end),int(up_end)),1.0,wdt,cv2.LINE_AA)
    cv2.line(core,(X(r["f1"]+6),int(r["f1"]+6)),(X(lo_end),int(lo_end)),1.0,wdt,cv2.LINE_AA)
    halo=cv2.GaussianBlur(core,(0,0),12)*2.0+cv2.GaussianBlur(core,(0,0),45)*1.6
    spill=cv2.GaussianBlur(core,(0,0),140)*3.2
    add=(core[...,None]*CORE+np.clip(halo,0,1.5)[...,None]*GOLD*0.85+np.clip(spill,0,1)[...,None]*GOLD*0.55)*flick
    out=255-(255-im)*(1-np.clip(add/255,0,1))
    cv2.imwrite(f"out/{i:04d}.png",np.clip(out,0,255).astype(np.uint8))
