import json,glob,subprocess,os,multiprocessing as mp,numpy as np
exec(open("fp.py").read().split("with cf.")[0])   # A, av, fp(), imports
B=json.load(open("build.json")); order=json.load(open("order.json"))
R={}
for f in glob.glob("res_*.json"): R.update(json.load(open(f)))
def parse(s): return [tuple(map(float,x.strip().rstrip("s").split("-"))) for x in s.split(",") if x.strip()]
V={}
for i,m in enumerate(order):
    r=R[f"F{i:03d}"]; V[m]={"v":r["v"],"keep":parse(r.get("keep","")) if r["v"]=="CUT" else None,"why":r.get("why",""),"num":f"F{i:03d}"}
def secs(m):   # per-second descriptors incl. dark frames, index = second
    raw=subprocess.run(["ffmpeg","-v","error","-threads","1","-t",str(B[m]["body"]),"-i",f"films/{m}.mp4","-vf","fps=1,scale=16:16,format=gray","-f","rawvideo","-"],capture_output=True).stdout
    a=np.frombuffer(raw,np.uint8).reshape(-1,256).astype(np.float32)
    return (a-a.mean(1,keepdims=True))/(a.std(1,keepdims=True)+1e-6)
def bad_mask(m,n):
    v=V[m]
    if v["v"]=="CLEAN": return np.zeros(n,bool)
    if v["v"]=="REMOVE": return np.ones(n,bool)
    return np.array([not any(a<=t<=b for a,b in v["keep"]) for t in range(n)])
def runs(good):
    out=[];s=None
    for t,g in enumerate(list(good)+[False]):
        if g and s is None: s=t
        if not g and s is not None: out.append((float(s),float(t-1))); s=None
    return out
S={m:secs(m) for m in av}
pool=np.vstack([S[m] for m in order]); pbad=np.concatenate([bad_mask(m,len(S[m])) for m in order])
for m in av:
    if m in V: continue
    sim=S[m]@pool.T/256; j=sim.argmax(1); matched=sim.max(1)>=0.93
    good=matched&~pbad[j]; unmatched=int((~matched).sum())
    if good.all(): V[m]={"v":"CLEAN","keep":None,"why":"same footage as reviewed films"}
    else:
        k=[(a,b) for a,b in runs(good) if b-a>=1]
        V[m]={"v":"CUT" if sum(b-a+1 for a,b in k)>=8 else "REMOVE","keep":k or None,"why":f"same footage as reviewed films; {int((~good).sum())} s bad or unmatched ({unmatched} unmatched)"}
def bounds(p,d):
    raw=subprocess.run(["ffmpeg","-v","error","-threads","1","-t",str(d),"-i",p,"-vf","fps=12,scale=48:27,format=gray","-f","rawvideo","-"],capture_output=True).stdout
    a=np.frombuffer(raw,np.uint8).reshape(-1,48*27).astype(float)
    if len(a)<8: return []
    d6=np.array([np.abs(a[min(len(a)-1,i+3)]-a[max(0,i-3)]).mean() for i in range(len(a))])
    th=max(14.0,2.2*np.median(d6)); out=[];i=0
    while i<len(d6):
        if d6[i]>th:
            j=i
            while j<len(d6) and d6[j]>th: j+=1
            out.append((i+j-1)/2/12); i=j
        else: i+=1
    return out
def segments(m):
    body=B[m]["body"]; bs=bounds(f"films/{m}.mp4",body); out=[]
    for a,b in V[m]["keep"]:
        if a<=0.5: s=0.0
        else:
            c=[x for x in bs if a-1.3<=x<=a+0.7]; s=(min(c,key=lambda x:abs(x-(a-0.3)))+0.3) if c else a+0.1
        if b>=body-1.6: e=body
        else:
            c=[x for x in bs if b-0.2<=x<=b+1.6]; e=(min(c,key=lambda x:abs(x-(b+0.6)))-0.3) if c else b+0.2
        e=min(e,body)
        if e-s>=1.5:
            if out and s-out[-1][1]<0.3: out[-1]=(out[-1][0],e)
            else: out.append((round(s,2),round(e,2)))
    return out
def one(m):
    segs=segments(m); port=A[m]["h"]>A[m]["w"]; W,H=A[m]["w"]//2*2,A[m]["h"]//2*2
    if min(W,H)<720: k=720/min(W,H); W,H=int(W*k)//2*2,int(H*k)//2*2
    X=0.4
    if sum(b-a for a,b in segs)-X*(len(segs)-1)<7.5: return m,{"segs":segs,"short":True}
    n=len(segs); fc=[f"[0:v]split={n}"+"".join(f"[s{i}]" for i in range(n))]
    for i,(a,b) in enumerate(segs): fc.append(f"[s{i}]trim={a}:{b},setpts=PTS-STARTPTS,scale={W}:{H}:flags=lanczos,setsar=1,fps=24,format=yuv420p,settb=AVTB[v{i}]")
    cur="v0"; tl=segs[0][1]-segs[0][0]
    for i in range(1,n):
        fc.append(f"[{cur}][v{i}]xfade=transition=fade:duration={X}:offset={tl-X:.3f}[x{i}]"); cur=f"x{i}"; tl+=segs[i][1]-segs[i][0]-X
    total=tl-0.6+6.0
    fc.append(f"[1:v]scale={W}:{H}:force_original_aspect_ratio=decrease,pad={W}:{H}:(ow-iw)/2:(oh-ih)/2:color=0x0D0D0F,setsar=1,fps=24,format=yuv420p,settb=AVTB[o]")
    fc.append(f"[{cur}][o]xfade=transition=fade:duration=0.6:offset={tl-0.6:.3f}[v]")
    fc.append(f"[2:a]atrim=0:{total:.3f},loudnorm=I=-16:TP=-1.5:LRA=7,afade=t=in:d=0.6,afade=t=out:st={total-1.6:.3f}:d=1.6[a]")
    out=f"new/{m}.mp4"; tmp=out+".c.mp4"
    r=subprocess.run(["ffmpeg","-y","-v","error","-i",f"films/{m}.mp4","-i","outro_9x16.mp4" if port else "outro_16x9.mp4","-stream_loop","-1","-i","bed.wav",
        "-filter_complex",";".join(fc),"-map","[v]","-map","[a]","-t",f"{total:.3f}","-c:v","libx264","-threads","2","-crf","21","-preset","fast","-pix_fmt","yuv420p",
        "-c:a","aac","-b:a","128k","-ar","48000","-movflags","+faststart",tmp],capture_output=True)
    if r.returncode: return m,{"segs":segs,"error":r.stderr.decode()[-200:]}
    os.rename(tmp,out); return m,{"segs":segs,"body":round(tl,2),"total":round(total,2)}
if __name__=="__main__":
    cuts=[m for m in av if V[m]["v"]=="CUT"]
    with mp.Pool(3) as P: C=dict(P.map(one,cuts))
    for m,r in C.items():
        if r.get("short"): V[m]["v"]="REMOVE"; V[m]["why"]+=" | too little clean footage after snapping cuts"
    json.dump(V,open("verdicts.json","w")); json.dump(C,open("cut.json","w"))
    import collections
    print(collections.Counter(v["v"] for v in V.values()),"errors",[r["error"] for r in C.values() if "error" in r][:2])
