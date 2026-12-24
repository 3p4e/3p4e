import json,subprocess,numpy as np,concurrent.futures as cf,os
A=json.load(open("auto.json")); av=json.load(open("av.json"))
def fp(m):
    d=json.load(open("build.json")) if False else None
    raw=subprocess.run(["ffmpeg","-v","error","-threads","1","-i",f"films/{m}.mp4","-vf","fps=1,scale=16:16,format=gray","-f","rawvideo","-"],capture_output=True).stdout
    a=np.frombuffer(raw,np.uint8).reshape(-1,256).astype(float)
    keep=[f for f in a if f.std()>12 and np.median(f)>12]   # drop dark cards
    return m,[((f-f.mean())/(f.std()+1e-6)).astype(np.float32) for f in keep]
with cf.ThreadPoolExecutor(2) as ex: F=dict(ex.map(fp,av))
names=sorted(av,key=lambda m:-len(F[m]))
reps=[];cover={}
pool=np.zeros((0,256),np.float32)
for m in names:
    X=np.array(F[m]) if F[m] else np.zeros((0,256),np.float32)
    if len(X)==0: reps.append((m,0)); continue
    port=A[m]["h"]>A[m]["w"]
    new=len(X) if len(pool)==0 else int((( X@pool.T/256).max(axis=1)<0.93).sum())
    if new<=max(1,0.1*len(X)): cover[m]=True; continue
    reps.append((m,new)); pool=np.vstack([pool,X])
json.dump({"reps":[r[0] for r in reps],"covered":list(cover)},open("reps.json","w"))
print("films",len(av),"to review",len(reps),"covered by others",len(cover),"new seconds",sum(r[1] for r in reps),"all seconds",sum(len(v) for v in F.values()))
