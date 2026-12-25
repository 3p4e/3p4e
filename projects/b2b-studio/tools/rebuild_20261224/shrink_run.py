import json,hashlib,os,subprocess,concurrent.futures as cf,random,urllib.request,urllib.parse,sys,re
S="/tmp/claude-0/s/218897741334/scratchpad/shr"; R="/home/user/3p4e/projects/b2b-studio/tools/remote.py"
inv=json.load(open(S+"/inv.json")); U={}
for x in inv:
    if x["p"].startswith("/opt/stacks/ai-studio-pitch/site/"): U.setdefault(x["md5"],{"paths":[],"size":x["size"]})["paths"].append(x["p"])
os.makedirs(S+"/src",exist_ok=True); os.makedirs(S+"/out",exist_ok=True)
done=json.load(open(S+"/done.json")) if os.path.exists(S+"/done.json") else {}
def md5(p):
    h=hashlib.md5()
    with open(p,"rb") as f:
        for b in iter(lambda:f.read(1<<20),b""): h.update(b)
    return h.hexdigest()
def probe(p):
    j=json.loads(subprocess.run(["ffprobe","-v","error","-count_packets","-select_streams","v:0","-show_entries","stream=width,height,nb_read_packets:format=duration","-of","json",p],capture_output=True,text=True).stdout)
    s=j["streams"][0]; return s["width"],s["height"],int(s["nb_read_packets"]),float(j["format"]["duration"])
def one(m):
    src=f"{S}/src/{m}.mp4"; out=f"{S}/out/{m}.mp4"
    try:
        url="https://pitch.bigdogma.tech/"+urllib.parse.quote(U[m]["paths"][0].split("/ai-studio-pitch/site/")[1])+f"?v={random.randrange(10**9)}"
        try: urllib.request.urlretrieve(url,src)
        except Exception: pass
        if not os.path.exists(src) or md5(src)!=m:
            subprocess.run(["python3","-c",f"import sys;sys.path.insert(0,{os.path.dirname(R)!r});import remote,shlex;remote.get(shlex.quote({U[m]['paths'][0]!r}),{src!r})"],check=True,capture_output=True,timeout=1800)
        if md5(src)!=m: return m,{"error":"download mismatch"}
        w,h,n,d=probe(src)
        vf="scale=1280:720:flags=lanczos" if (w,h)==(1920,1080) else "scale=720:1280:flags=lanczos" if (w,h)==(1080,1920) else None
        if not vf: return m,{"error":f"odd size {w}x{h}"}
        subprocess.run(["ffmpeg","-y","-v","error","-i",src,"-map","0:v:0","-map","0:a:0?","-vf",vf,"-c:v","libx264","-preset","fast","-crf","21","-pix_fmt","yuv420p","-threads","2","-c:a","copy","-movflags","+faststart",out],check=True,capture_output=True)
        w2,h2,n2,d2=probe(out)
        r=subprocess.run(["ffmpeg","-hide_banner","-i",out,"-i",src,"-lavfi",f"[1:v]{vf}[r];[0:v][r]ssim","-f","null","-"],capture_output=True,text=True).stderr
        ss=float(re.search(r"All:([\d.]+)",r).group(1))
        if not (min(w2,h2)==720 and n2==n and abs(d2-d)<0.15 and ss>=0.95): return m,{"error":f"check failed {w2}x{h2} frames {n}->{n2} dur {d:.2f}->{d2:.2f} ssim {ss}"}
        os.remove(src)
        sha=hashlib.sha256(open(out,"rb").read()).hexdigest()
        for a in range(3):
            if subprocess.run(["python3",R,"put",out,f"/opt/bd_work/shr/{m}.mp4"],capture_output=True,timeout=1800).returncode==0: break
        else: return m,{"error":"upload failed"}
        return m,{"sha256":sha,"size_old":U[m]["size"],"size_new":os.path.getsize(out),"ssim":ss,"paths":U[m]["paths"]}
    except Exception as e: return m,{"error":str(getattr(e,"stderr",b"") or e)[-200:]}
if __name__=="__main__":
    todo=[m for m in U if "sha256" not in done.get(m,{})]; print("unique",len(U),"todo",len(todo),flush=True)
    with cf.ThreadPoolExecutor(3) as ex:
        for i,f in enumerate(cf.as_completed([ex.submit(one,m) for m in todo])):
            m,r=f.result(); done[m]=r; json.dump(done,open(S+"/done.json","w"))
            if i%20==19: print(i+1,len(todo),flush=True)
    err=[r["error"] for r in done.values() if "error" in r]
    print("done",len(done)-len(err),"errors",len(err),err[:3])
