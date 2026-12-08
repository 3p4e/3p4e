#!/usr/bin/env python3
"""Rent ONE cheap Ampere+ GPU for the Abracadabra K6 render, pinning the PROVEN ssh image.

Why v2: the first abra-k6 box (Q RTX 6000, cc 7.5) came up on the
`cuda-13.2-py312/jupyter` image variant, which has NO sshd -> every ssh died at
kex_exchange_identification and ComfyUI HTTP was unreachable. Turing also has no
native bf16, which the K6 pipeline needs. So: require cc>=800 and pass the exact
working image uuid explicitly instead of letting the host choose.
"""
import json, os, sys, time, urllib.request, urllib.error

K = os.environ["VASTAI_API"]
H = {"Authorization": "Bearer " + K, "Content-Type": "application/json"}
TEMPLATE = "2188dfd3e0a0b83691bb468ddae0a4e5"
# proven working ssh image, taken from the A100 box that we have ssh'd into all day
IMAGE = os.environ.get("IMAGE", "vastai/comfy:v0.44.0-cuda-12.9-py312")
LABEL = os.environ.get("LABEL", "abra-k6b")
MAXPRICE = float(os.environ.get("MAXPRICE", "0.45"))
MINVRAM = int(os.environ.get("MINVRAM", "23000"))
MINCC = int(os.environ.get("MINCC", "800"))
DISK = int(os.environ.get("DISK", "120"))
DESTROY = os.environ.get("DESTROY", "")

def req(m, p, b=None):
    r = urllib.request.Request("https://console.vast.ai/api/v0" + p,
                               data=json.dumps(b).encode() if b is not None else None,
                               headers=H, method=m)
    try:
        return json.loads(urllib.request.urlopen(r, timeout=90).read().decode())
    except urllib.error.HTTPError as e:
        return {"http": e.code, "body": e.read().decode()[:400]}

if DESTROY:
    for cid in DESTROY.split(","):
        print(f"destroy {cid} ->", req("DELETE", f"/instances/{cid}/"))

credit = req("GET", "/users/current/")["credit"]
insts = req("GET", "/instances/").get("instances", [])
print(f"credit ${credit:.3f} | instances {len(insts)}")
for z in insts:
    print(f"  existing {z.get('id')} {z.get('gpu_name')} ${z.get('dph_total', 0):.3f}/h {z.get('label')} {z.get('actual_status')}")
if any(z.get("label") == LABEL for z in insts):
    sys.exit(f"refusing: {LABEL} exists")

q = {"num_gpus": {"eq": 1}, "rentable": {"eq": True}, "rented": {"eq": False},
     "verified": {"eq": True}, "gpu_ram": {"gte": MINVRAM}, "disk_space": {"gte": DISK},
     "compute_cap": {"gte": MINCC}, "reliability2": {"gte": 0.94},
     "type": "ondemand", "limit": 400, "order": [["dph_total", "asc"]]}
offers = req("POST", "/bundles/", q).get("offers", [])
print(f"raw offers: {len(offers)}")

BROKEN_HOSTS = {"32.196.117.67"}
bad = {"Tesla V100", "Q RTX 8000", "CMP 170HX", "Titan RTX", "Tesla P40", "Tesla P100", "Tesla T4", "Tesla K80"}
BLACKWELL = {"GB10", "GB200", "GB300", "B100", "B200", "RTX PRO", "MAX-Q", "5090", "5080", "5070", "BLACKWELL"}
c = [x for x in offers
     if x["dph_total"] <= MAXPRICE and x["gpu_name"] not in bad
     and (x.get("compute_cap") or 0) >= MINCC and (x.get("compute_cap") or 0) < 1000
     and not any(b.lower() in (x.get("gpu_name") or "").lower() for b in BLACKWELL)
     and (x.get("cpu_ram") or 0) / 1024 >= 24
     and (x.get("cpu_cores_effective") or 0) >= 8
     and (x.get("inet_down") or 0) >= 300
     and str(x.get("ssh_host") or x.get("public_ipaddr") or "") not in BROKEN_HOSTS
     and "AE" not in (x.get("geolocation") or "")]

print(f"Ampere+ candidates under ${MAXPRICE}/h: {len(c)}")
for x in c[:10]:
    print(f"  {x['id']} {x['gpu_name']} cc={x.get('compute_cap')} {x['gpu_ram']/1024:.0f}GB "
          f"${x['dph_total']:.3f}/h rel={x.get('reliability2'):.2f} {x.get('geolocation')}")
if not c:
    sys.exit("no Ampere+ candidate under cap")

x = c[0]
PUB = open("/root/.ssh/vast_karsus.pub").read().strip()
PUB2 = open("/root/.ssh/vast_rsa.pub").read().strip()
onstart = (
    "#!/bin/bash\n"
    "mkdir -p /root/.ssh /workspace/out /workspace/abra_k6\n"
    "chmod 700 /root/.ssh\n"
    f"echo '{PUB}' > /root/.ssh/authorized_keys\n"
    f"echo '{PUB2}' >> /root/.ssh/authorized_keys\n"
    "chmod 600 /root/.ssh/authorized_keys\n"
    "sed -i 's/^#*PermitRootLogin.*/PermitRootLogin yes/' /etc/ssh/sshd_config 2>/dev/null\n"
    "sed -i 's/^#*PubkeyAuthentication.*/PubkeyAuthentication yes/' /etc/ssh/sshd_config 2>/dev/null\n"
    "pkill -HUP sshd 2>/dev/null || (service ssh restart 2>/dev/null || /usr/sbin/sshd 2>/dev/null)\n"
    "date -u > /workspace/BOOTED\n"
    "nohup setsid bash -c 'sleep 20000' >/dev/null 2>&1 &\n"
)
body = {"template_hash_id": TEMPLATE, "disk": DISK, "label": LABEL,
        "onstart": onstart, "image": IMAGE}
r = req("PUT", f"/asks/{x['id']}/", body)
r.pop("instance_api_key", None)
print("rent:", json.dumps(r)[:400])
if not r.get("success") or not r.get("new_contract"):
    sys.exit(f"RENT FAILED: {r}")
cid = r["new_contract"]
print(f"contract {cid} at ${x['dph_total']:.3f}/h (cap ${MAXPRICE})")

info = {}
for _ in range(36):
    time.sleep(10)
    insts = req("GET", "/instances/").get("instances", [])
    m = [z for z in insts if z.get("id") == cid]
    if m:
        info = m[0]
        print(f"  {info.get('actual_status')} host={info.get('ssh_host')} port={info.get('ssh_port')}")
        if info.get("actual_status") == "running":
            break

out = {"contract": cid, "gpu": x["gpu_name"], "cc": x.get("compute_cap"),
       "rate": x["dph_total"], "image": IMAGE,
       "ssh_host": info.get("ssh_host"), "ssh_port": info.get("ssh_port"),
       "ports": info.get("ports"), "status": info.get("actual_status")}
json.dump(out, open("/a0/usr/projects/vast/.abra_k6b_box.json", "w"), indent=2)
print(json.dumps(out, indent=2))
