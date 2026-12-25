#!/usr/bin/env python3
"""Owner 2026-12-24: shrink pitch-page films above 720p, keeping no larger version on the pitch pages. usage: apply.py [--dry] done.json"""
import json,os,sys,hashlib,collections
DRY="--dry" in sys.argv; D=json.load(open(sys.argv[-1])); N="/opt/bd_work/shr"; c=collections.Counter(); H={}
def h(p,a):
    k=(os.stat(p).st_ino,a)
    if k not in H:
        x=hashlib.new(a)
        with open(p,"rb") as f:
            for b in iter(lambda:f.read(1<<20),b""): x.update(b)
        H[k]=x.hexdigest()
    return H[k]
for md5,v in D.items():
    if "sha256" not in v: c["not shrunk, left as is"]+=1; continue
    new=f"{N}/{md5}.mp4"
    if not os.path.exists(new) or h(new,"sha256")!=v["sha256"]: c["new file missing or wrong"]+=1; continue
    os.chmod(new,0o644)
    for p in v["paths"]:
        if not p.startswith("/opt/stacks/ai-studio-pitch/site/") or not os.path.exists(p): c["path gone or outside"]+=1; continue
        if h(p,"md5")!=md5: c["path changed, left alone"]+=1; continue
        if not DRY: os.link(new,p+".shr"); os.replace(p+".shr",p)
        c["replaced"]+=1
    if not DRY: os.remove(new)
print(dict(c),"DRY" if DRY else "DONE")
