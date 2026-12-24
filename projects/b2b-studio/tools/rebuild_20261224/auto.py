import os,sys,json,re,subprocess,multiprocessing as mp
os.environ["OMP_NUM_THREADS"]="1"
Q="/home/user/3p4e/projects/b2b-studio/tools/qa_gate.py"
def load():
    src=open(Q).read().replace('"/tmp/_qa_last.png"',f'"/tmp/claude-0/s/218897741334/scratchpad/all/_last_{os.getpid()}.png"')
    ns={"__name__":"qg","__file__":Q}; exec(compile(src,Q,"exec"),ns); return ns
def one(m):
    ns=load() if "NS" not in globals() else globals()["NS"]; globals()["NS"]=ns
    import torch; torch.set_num_threads(1)
    p=f"films/{m}.mp4"
    try:
        res=ns["auto_checks"](p,"publish")
        r=subprocess.run(["ffmpeg","-nostats","-hide_banner","-i",p,"-vn","-af","ebur128","-f","null","-"],capture_output=True,text=True).stderr
        I=re.findall(r"I:\s+(-?[\d.]+) LUFS",r)
        subprocess.run(["ffmpeg","-v","error","-y","-sseof","-0.3","-i",p,"-frames:v","1","-vf","scale=480:-1",f"last/{m}.png"],capture_output=True)
        pr=ns["probe"](p)
        return m,{"checks":[[n,ok,d] for n,ok,d in res],"lufs":float(I[-1]) if I else None,"dur":pr["dur"],"w":pr["video"]["width"] if pr["video"] else 0,"h":pr["video"]["height"] if pr["video"] else 0}
    except Exception as e:
        return m,{"error":str(e)[:200]}
if __name__=="__main__":
    os.makedirs("last",exist_ok=True)
    L=json.load(open("live_md5.json")); done=json.load(open("auto.json")) if os.path.exists("auto.json") else {}
    todo=[m for m in L if m not in done]
    with mp.Pool(4) as P:
        for i,(m,r) in enumerate(P.imap_unordered(one,todo)):
            done[m]=r
            if i%25==24: json.dump(done,open("auto.json","w")); print(i+1,len(todo),flush=True)
    json.dump(done,open("auto.json","w")); print("done",len(done))
