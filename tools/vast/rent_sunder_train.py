import json, os, sys, time, urllib.request, urllib.error

tok = os.environ["VKEY"]
PUB = os.environ["VPUB"].strip()
PUB2 = os.environ["VPUB2"].strip()
BASE = "https://console.vast.ai/api/v0"
HDR = {"Authorization": "Bearer " + tok, "Content-Type": "application/json"}

def req(method, path, body=None, t=30):
    r = urllib.request.Request(BASE + path,
        data=(json.dumps(body).encode() if body is not None else None),
        method=method, headers=HDR)
    return json.loads(urllib.request.urlopen(r, timeout=t).read().decode())

try:
    cu = req("GET", "/users/current/")
    print("credit $%.4f" % cu.get("balance", cu.get("credit", 0)))
except Exception as e:
    print("credit read fail:", e)

q = {"gpu_ram": {"gte": 45000}, "order": [["dph_total", "asc"]], "limit": 12, "type": "on-demand"}
try:
    d = req("POST", "/bundles/", q)
except urllib.error.HTTPError as e:
    print("search HTTP", e.code, e.read().decode()[:200]); sys.exit(1)
offers = d.get("offers", [])
print("offers:", len(offers))
for o in offers:
    print("  %s %s %sMB $%s/h" % (o.get("id"), o.get("gpu_name"), o.get("gpu_ram"), o.get("dph_total")))
if not offers:
    print("NO OFFERS"); sys.exit(1)

onstart = (
    "#!/bin/bash\n"
    "mkdir -p /root/.ssh /workspace\n"
    "chmod 700 /root/.ssh\n"
    "echo '" + PUB + "' > /root/.ssh/authorized_keys\n"
    "echo '" + PUB2 + "' >> /root/.ssh/authorized_keys\n"
    "chmod 600 /root/.ssh/authorized_keys\n"
    "date -u > /workspace/BOOTED\n"
)
body = {"disk": 120, "label": "sunder-train2", "onstart": onstart,
        "image": "pytorch/pytorch:2.6.0-cuda12.4-cudnn9-devel", "runtype": "ssh"}

cid = None
for o in offers:
    oid = o["id"]
    try:
        r = req("PUT", "/asks/%s/" % oid, body)
        if r.get("success") and r.get("new_contract"):
            cid = r["new_contract"]
            print("RENTED offer %s -> contract %s at $%s/h (%s)" % (oid, cid, o.get("dph_total"), o.get("gpu_name")))
            break
        else:
            print("  offer %s rent fail: %s" % (oid, str(r)[:120]))
    except urllib.error.HTTPError as e:
        print("  offer %s HTTP %s: %s" % (oid, e.code, e.read().decode()[:120]))

if not cid:
    print("ALL RENTS FAILED"); sys.exit(1)

info = {}
for _ in range(40):
    time.sleep(10)
    try:
        insts = req("GET", "/instances/").get("instances", [])
    except Exception:
        continue
    m = [z for z in insts if z.get("id") == cid]
    if m:
        info = m[0]
        st = info.get("actual_status")
        print("  %s ssh=%s:%s" % (st, info.get("ssh_host"), info.get("ssh_port")))
        if st == "running" and info.get("ssh_host") and info.get("ssh_port"):
            break

out = {"contract": cid, "gpu": info.get("gpu_name"), "rate": info.get("dph_total"),
       "image": body["image"], "ssh_host": info.get("ssh_host"), "ssh_port": info.get("ssh_port"),
       "status": info.get("actual_status")}
json.dump(out, open("/a0/usr/projects/vast/.sunder_train2_box.json", "w"), indent=2)
print(json.dumps(out, indent=2))
