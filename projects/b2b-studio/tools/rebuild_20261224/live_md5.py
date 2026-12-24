import os,re,glob,hashlib,json
SITE="/opt/stacks/bigdogma-site/site"; PIT="/opt/stacks/ai-studio-pitch/site"
H={}
def md5(p):
    st=os.stat(p)
    if st.st_ino not in H:
        h=hashlib.md5()
        with open(p,"rb") as f:
            for b in iter(lambda:f.read(1<<20),b""): h.update(b)
        H[st.st_ino]=h.hexdigest()
    return H[st.st_ino]
out={};miss=[]
def add(p,where,page):
    if not os.path.exists(p): miss.append(p); return
    m=md5(p); it=out.setdefault(m,{"size":os.path.getsize(p),"names":set(),"studio":None,"pitch":None,"npages":set(),"paths":set()})
    it["names"].add(os.path.basename(p)); it["paths"].add(p); it[where]=it[where] or p
    if where=="pitch": it["npages"].add(page)
txt=""
for p in glob.glob(SITE+"/*.html")+glob.glob(SITE+"/**/*.js",recursive=True)+glob.glob(SITE+"/**/*.json",recursive=True):
    if ".bak" in p or "/dist/" in p: continue
    txt+=open(p,encoding="utf-8",errors="ignore").read()
for r in set(re.findall(r'[A-Za-z0-9_\-./]+\.mp4',txt)):
    r=re.sub(r'^.*?bigdogma\.tech/','',r).lstrip("./")
    add(os.path.join(SITE,r),"studio",None)
for idx in glob.glob(PIT+"/*/index.html"):
    d=os.path.dirname(idx)
    for m in set(re.findall(r'([A-Za-z0-9_\-./]+\.mp4)',open(idx,encoding="utf-8",errors="ignore").read())):
        if "bigdogma.tech/" in m and "pitch.bigdogma.tech" not in m: add(os.path.join(SITE,m.split("bigdogma.tech/")[1]),"studio",None); continue
        add(os.path.normpath(os.path.join(d,m.lstrip("/") if not m.startswith("/") else ".."+m)),"pitch",os.path.basename(d))
for v in out.values():
    v["names"]=sorted(v["names"]); v["npages"]=len(v["npages"]); v["paths"]=sorted(v["paths"])
json.dump(out,open("/opt/bd_work/live_md5.json","w"))
print("unique live contents",len(out),"studio",sum(1 for v in out.values() if v["studio"]),"pitch-only",sum(1 for v in out.values() if not v["studio"]),"GB",sum(v["size"] for v in out.values())/1e9,"missing",len(set(miss)),sorted(set(miss))[:12])
