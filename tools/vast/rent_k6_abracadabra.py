#!/usr/bin/env python3
"""Rent exactly ONE cheap GPU for the Abracadabra K6 (Kandinsky-6 Lite distill) render.
K6 Lite fits ~10-12GB with cpu offload, so a 24GB consumer/pro card is enough.
Refuses to double-rent. Injects both SSH keys via onstart.
Cap is enforced by MAXPRICE (default $0.50/hr).
"""
import json, os, sys, time, urllib.request, urllib.error

K = os.environ["VASTAI_API"]
H = {"Authorization": "Bearer " + K, "Content-Type": "application/json"}
TEMPLATE = "2188dfd3e0a0b83691bb468ddae0a4e5"
LABEL = os.environ.get("LABEL", "abra-k6")
MAXPRICE = float(os.environ.get("MAXPRICE", "0.50"))
MINVRAM = int(os.environ.get("MINVRAM", "23000"))
DISK = int(os.environ.get("DISK", "120"))

def req(m, p, b=None):
    r = urllib.request.Request("https://console.vast.ai/api/v0" + p,
                               data=json.dumps(b).encode() if b is not None else None,
                               headers=H, method=m)
    try:
        return json.loads(urllib.request.urlopen(r, timeout=90).read().decode())
    except urllib.error.HTTPError as e:
        return {"http": e.code, "body": e.read().decode()[:500]}

credit = req("GET", "/users/current/")["credit"]
insts = req("GET", "/instances/").get("instances", [])
print(f"credit ${credit:.3f} | instances {len(insts)}")
for z in insts:
    print(f"  existing: {z.get('id')} {z.get('gpu_name')} ${z.get('dph_total', 0):.3f}/h label={z.get('label')} status={z.get('actual_status')}")
if any(z.get("label") == LABEL for z in insts):
    sys.exit(f"refusing: label {LABEL} already exists -> {[z['id'] for z in insts if z.get('label')==LABEL]}")

q = {"num_gpus": {"eq": 1}, "rentable": {"eq": True}, "rented": {"eq": False},
     "verified": {"eq": True}, "gpu_ram": {"gte": MINVRAM}, "disk_space": {"gte": DISK},
     "reliability2": {"gte": 0.94}, "type": "ondemand", "limit": 400,
     "order": [["dph_total", "asc"]]}
offers = req("POST", "/bundles/", q).get("offers", [])
print(f"raw offers: {len(offers)}")

BROKEN_HOSTS = {"32.196.117.67", "3.87.100.167", "23.158.136.85", "32.200.23.213", "54.82.210.84"}
bad = {"Tesla V100", "Q RTX 8000", "CMP 170HX", "Titan RTX", "Tesla P40", "Tesla P100", "Tesla T4", "Tesla K80"}
BLACKWELL_NAMES = {"GB10", "GB200", "GB300", "B100", "B200", "RTX PRO", "MAX-Q", "5090", "5080", "5070", "BLACKWELL"}
c = [x for x in offers
     if x["dph_total"] <= MAXPRICE and x["gpu_name"] not in bad
     and (x.get("compute_cap") or 0) < 1000
     and not any(b.lower() in (x.get("gpu_name") or "").lower() for b in BLACKWELL_NAMES)
     and (x.get("cpu_ram") or 0) / 1024 >= 24
     and (x.get("cpu_cores_effective") or 0) >= 8
     and (x.get("inet_down") or 0) >= 300
     and str(x.get("ssh_host") or x.get("public_ipaddr") or "") not in BROKEN_HOSTS
     and "AE" not in (x.get("geolocation") or "")
     and "United Arab Emirates" not in (x.get("geolocation") or "")]

print(f"candidates under ${MAXPRICE}/h: {len(c)}")
for x in c[:10]:
    print(f"  {x['id']} {x['gpu_name']} {x['gpu_ram']/1024:.0f}GB ${x['dph_total']:.3f}/h "
          f"rel={x.get('reliability2'):.2f} down={int(x.get('inet_down') or 0)}Mbps {x.get('geolocation')}")
if not c:
    sys.exit(f"no candidate under ${MAXPRICE}/h with >={MINVRAM}MB VRAM")

x = c[0]
PUB = open("/root/.ssh/vast_karsus.pub").read().strip()
PUB2 = open("/root/.ssh/vast_rsa.pub").read().strip()
onstart = (
    "#!/bin/bash\n"
    "mkdir -p /root/.ssh /workspace/out /workspace/abra_k6 /workspace/stills\n"
    "chmod 700 /root/.ssh\n"
    f"echo '{PUB}' > /root/.ssh/authorized_keys\n"
    f"echo '{PUB2}' >> /root/.ssh/authorized_keys\n"
    "chmod 600 /root/.ssh/authorized_keys\n"
    "sed -i 's/^#*PermitRootLogin.*/PermitRootLogin yes/' /etc/ssh/sshd_config 2>/dev/null\n"
    "sed -i 's/^#*PubkeyAuthentication.*/PubkeyAuthentication yes/' /etc/ssh/sshd_config 2>/dev/null\n"
    "sed -i 's/^#*PasswordAuthentication.*/PasswordAuthentication no/' /etc/ssh/sshd_config 2>/dev/null\n"
    "pkill -HUP sshd 2>/dev/null || (service ssh restart 2>/dev/null || /usr/sbin/sshd 2>/dev/null)\n"
    "date -u > /workspace/BOOTED\n"
    "echo KEY_INSTALLED > /workspace/KEYOK\n"
    "nohup setsid bash -c 'sleep 20000' >/dev/null 2>&1 &\n"
)
r = req("PUT", f"/asks/{x['id']}/", {"template_hash_id": TEMPLATE, "disk": DISK,
                                      "label": LABEL, "onstart": onstart})
r.pop("instance_api_key", None)
print("rent:", json.dumps(r)[:500])
if not r.get("success") or not r.get("new_contract"):
    sys.exit(f"RENT FAILED: {r}")
cid = r["new_contract"]
print(f"contract {cid} at ${x['dph_total']:.3f}/h  (cap ${MAXPRICE}/h)")

info = None
for _ in range(40):
    time.sleep(10)
    info = req("GET", f"/instances/{cid}/")
    st = info.get("actual_status")
    print(f"  status={st} host={info.get('ssh_host')} port={info.get('ssh_port')}")
    if info.get("ssh_host") and info.get("ssh_port") and st == "running":
        break

out = {"contract": cid, "ssh_host": info.get("ssh_host"), "ssh_port": info.get("ssh_port"),
       "label": LABEL, "gpu": x["gpu_name"], "gpu_ram_gb": x["gpu_ram"] / 1024,
       "rate_per_hour": x["dph_total"], "status": info.get("actual_status"),
       "credit_before": credit}
json.dump(out, open("/a0/usr/projects/vast/.abra_k6_box.json", "w"), indent=2)
print(json.dumps(out, indent=2))
