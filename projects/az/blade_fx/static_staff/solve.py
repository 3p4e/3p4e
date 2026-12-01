import json,numpy as np,cv2
R=json.load(open("trk.json")); N=len(R)
P=np.array([r["p"] for r in R]); D=np.array([r["d"] for r in R])
ang=np.degrees(np.arctan2(D[:,1],D[:,0]))
tip=np.array([ (P[i]+D[i]*R[i]["tipt"]) if R[i]["tipt"] is not None else [np.nan,np.nan] for i in range(N)])
fist=[]
for i,r in enumerate(R):
    sk=[(t,s) for t,s in r["skin"] if s>0.35]
    # cluster = skin runs; take the run with the largest t (lower-right hand)
    if sk:
        ts=np.array([t for t,_ in sk]); runs=np.split(ts,np.nonzero(np.diff(ts)>12)[0]+1)
        runs=[x for x in runs if len(x)>=3]
        fist.append(P[i]+D[i]*runs[-1].mean() if runs else [np.nan,np.nan])
    else: fist.append([np.nan,np.nan])
fist=np.array(fist,float)
def sm(a,K=6):
    a=a.copy()
    for j in range(a.shape[1]):
        v=a[:,j]; ok=~np.isnan(v); v[~ok]=np.interp(np.nonzero(~ok)[0],np.nonzero(ok)[0],v[ok]); a[:,j]=v
        a[:,j]=[np.median(v[max(0,i-K):i+K+1]) for i in range(len(v))]
    return a
tip=sm(tip); fist=sm(fist); angs=sm(ang[:,None])[:,0]
# smooth again with a box filter for jitter
k=np.ones(5)/5
for a in (tip,fist):
    for j in range(2): a[:,j]=np.convolve(np.pad(a[:,j],2,mode='edge'),k,'valid')
angs=np.convolve(np.pad(angs,2,mode='edge'),k,'valid')
out=[dict(tip=tip[i].tolist(),fist=fist[i].tolist(),ang=float(angs[i])) for i in range(N)]
json.dump(out,open("solve.json","w"))
for i in (0,30,60,90,120): print(i,[round(x) for x in tip[i]],[round(x) for x in fist[i]],round(angs[i],1))
