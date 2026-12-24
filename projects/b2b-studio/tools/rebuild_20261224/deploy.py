#!/usr/bin/env python3
"""Put the rebuilt films live. usage: deploy.py [--dry] manifest.json  (old-md5 -> {paths, sha of new file}).
Originals are kept as hardlinks in /opt/bd_work/orig_20261224/<md5>.mp4 (no extra space). The streaming copy (hls/<name>) of each replaced film is
removed, so the player falls back to the new MP4 until hls_build.sh rebuilds it."""
import json,os,sys,hashlib,shutil,collections
DRY="--dry" in sys.argv; M=json.load(open(sys.argv[-1])); N="/opt/bd_work/new_20261224"; O="/opt/bd_work/orig_20261224"; os.makedirs(O,exist_ok=True)
H={}
def h(p,a):
    k=(os.stat(p).st_ino,a)
    if k not in H:
        x=hashlib.new(a)
        with open(p,"rb") as f:
            for b in iter(lambda:f.read(1<<20),b""): x.update(b)
        H[k]=x.hexdigest()
    return H[k]
c=collections.Counter(); hls=[]
for md5,v in M.items():
    new=f"{N}/{md5}.mp4"
    if not os.path.exists(new) or h(new,"sha256")!=v["sha"]: c["new file missing or wrong"]+=1; continue
    os.chmod(new,0o644)
    for p in v["paths"]:
        if not os.path.exists(p): c["path gone"]+=1; continue
        if h(p,"md5")!=md5: c["path changed since review, left alone"]+=1; continue
        if not DRY:
            if not os.path.exists(f"{O}/{md5}.mp4"): os.link(p,f"{O}/{md5}.mp4")
            t=p+".deploy"; os.link(new,t); os.replace(t,p)
        c["replaced"]+=1
        d=os.path.join(os.path.dirname(p),"hls",os.path.basename(p)[:-4])
        if os.path.isdir(d): hls.append(p); (None if DRY else shutil.rmtree(d))
if not DRY: open("/opt/bd_work/hls_rebuild.lst","w").write("\n".join(sorted(set(hls)))+"\n")
print(dict(c),"| streaming copies removed",len(hls),"| DRY" if DRY else "| DONE")
