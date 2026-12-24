import csv,json,hashlib,subprocess,concurrent.futures as cf,os,sys
L=json.load(open("live_md5.json"))
rows=list(csv.DictReader(open("/home/user/3p4e/projects/b2b-studio/qa/FULL_REVIEW_2026-12-24.csv")))
bysha={hashlib.sha256(open(f"new/{m}.mp4","rb").read()).hexdigest():m for m in L if os.path.exists(f"new/{m}.mp4")}
ready=[(bysha[r["sha256_of_rebuilt_file"]],r["sha256_of_rebuilt_file"]) for r in rows if r["status"]=="READY"]
man={m:{"paths":L[m]["paths"],"sha":s} for m,s in ready}
json.dump(man,open("manifest.json","w")); done=set(json.load(open("uploaded.json"))) if os.path.exists("uploaded.json") else set()
R="/home/user/3p4e/projects/b2b-studio/tools/remote.py"
def up(m):
    for a in range(3):
        r=subprocess.run(["python3",R,"put",f"new/{m}.mp4",f"/opt/bd_work/new_20261224/{m}.mp4"],capture_output=True,text=True,timeout=1200)
        if r.returncode==0: return m,True
    return m,False
todo=[m for m in man if m not in done]; bad=[]
with cf.ThreadPoolExecutor(3) as ex:
    for i,f in enumerate(cf.as_completed([ex.submit(up,m) for m in todo])):
        try: m,ok=f.result()
        except Exception as e: bad.append(str(e)[:100]); continue
        (done.add if ok else bad.append)(m); json.dump(sorted(done),open("uploaded.json","w"))
        if i%25==24: print(i+1,len(todo),flush=True)
print("upload done",len(done),"of",len(man),"failed",len(bad),bad[:2])
