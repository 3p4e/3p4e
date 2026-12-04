"""Supervise current box; on failure destroy + re-research market + rent next cheapest suitable; max 4 attempts."""
import os,json,time,urllib.request
K=os.environ["VASTAI_API"];A="https://console.vast.ai/api/v0";H={"Authorization":"Bearer "+K,"Content-Type":"application/json"}
D=os.path.dirname(os.path.abspath(__file__))
CLIPS=open(D+"/slots8_pub.txt").read().split()[:2]
ON="mkdir -p /workspace/bundle && cd /workspace/bundle && curl -sL https://d2ol7oe51mr4n9.cloudfront.net/user_3ICRWrtvpPxtZ4ZVzLAhLo7LK8T/79f3d1cb-bb6e-4923-8808-6f0a6f557f8e.tar | tar xz && (setsid nohup bash run.sh > /dev/null 2>&1 < /dev/null &)"
BAD_MACHINES=set()
def api(p,m="GET",b=None): return json.load(urllib.request.urlopen(urllib.request.Request(A+p,data=json.dumps(b).encode() if b else None,headers=H,method=m),timeout=60))
def log(*a): print(time.strftime("%H:%M:%S"),*a,flush=True)
def clips():
    n=0
    for u in CLIPS:
        try: urllib.request.urlopen(urllib.request.Request(u,method="HEAD"),timeout=20); n+=1
        except Exception: pass
    return n
def research():
    q={"verified":{"eq":True},"rentable":{"eq":True},"rented":{"eq":False},"reliability2":{"gte":0.98},"gpu_name":{"in":["RTX A6000","L40S","L40","RTX 6000Ada","A100 SXM4","A100 PCIE","H100 PCIE"]},"gpu_ram":{"gte":46000},"cpu_ram":{"gte":64000},"inet_down":{"gte":800},"disk_space":{"gte":100},"dph_total":{"lte":1.0},"num_gpus":{"eq":1},"type":"on-demand","limit":40}
    offs=api("/bundles/","POST",q)["offers"]
    offs=[o for o in offs if o.get("machine_id") not in BAD_MACHINES]
    for o in offs: o["est"]=o["dph_total"]*0.6+o.get("inet_down_cost",0)*40
    offs.sort(key=lambda o:o["est"])
    for o in offs[:5]: log("OFFER",o["id"],o["gpu_name"],o.get("geolocation"),f"${o['dph_total']:.3f}/h dl${o.get('inet_down_cost',0)*40:.2f} est${o['est']:.2f} rel{o['reliability2']:.3f}")
    return offs
def rent(offs):
    for o in offs[:6]:
        try:
            r=api(f"/asks/{o['id']}/","PUT",{"template_hash_id":"2188dfd3e0a0b83691bb468ddae0a4e5","disk":100,"label":"park-a2v-fix","onstart":ON})
            if r.get("success"): log("RENTED",o["id"],"contract",r["new_contract"]); return r["new_contract"]
        except Exception as e: log("RENT_FAIL",o["id"],e)
    return None
cur=None; attempt=0; t0=time.time(); seen_running=None; last=0
while True:
    if cur is None:
        attempt+=1; cur=rent(research()); t0=time.time(); seen_running=None
        if not cur: log("NO_RENT, retry 60s"); time.sleep(60); continue
    try: ins=[i for i in api("/instances/")["instances"] if i["id"]==cur]
    except Exception as e: log("API",e); time.sleep(20); continue
    st=ins[0].get("actual_status") if ins else "gone"; mid=ins[0].get("machine_id") if ins else None
    n=clips()
    if n!=last: log("CLIPS",n,"/2"); last=n
    if n==2: log("ALL_DONE"); break
    el=time.time()-t0
    if st=="running" and seen_running is None: seen_running=time.time(); log("RUNNING after",int(el),"s")
    fail=None
    if st=="gone" and n<2: fail="gone (self-destroyed: proof failed or hard stop)"
    elif st in ("exited","offline","stopped"): fail=st
    elif st!="running" and el>720: fail="stuck "+str(st)+" >12min"
    elif seen_running and n==0 and time.time()-seen_running>2400: fail="no clip 40min after running"
    if fail:
        log("FAIL",cur,fail)
        if mid: BAD_MACHINES.add(mid)
        if ins:
            try: api(f"/instances/{cur}/","DELETE"); log("DESTROYED",cur)
            except Exception as e: log("DEL_ERR",e)
        if n>0 or attempt>=4: log("STOP: clips so far",n,"attempts",attempt); break
        attempt+=1; time.sleep(10)
        new=rent(research())
        if not new: log("NO_RENT, retry in 60s"); time.sleep(60); continue
        cur=new; t0=time.time(); seen_running=None
    time.sleep(30)
try: log("CREDIT",api("/users/current/")["credit"])
except Exception: pass
