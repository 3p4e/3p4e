#!/usr/bin/env python3
"""rent_ltx25_v2 — Claude-diagnosed renter. Fixes from FAILURE_LOG_2026_11_23.md:
1. NO template_hash_id (vast ignores it -> boots stock image, onstart never runs).
   Rent with explicit `image` + runtype 'ssh' + short onstart that ensures sshd.
2. NO proxy-IP blacklist: sshN.vast.ai IPs are SHARED Vast proxies, not host IPs.
   Filtering them blocks good boxes. (Old BROKEN_HOSTS logic removed.)
3. Keys: onstart writes authorized_keys AND we POST /instances/{id}/ssh/ after rent
   (Claude: the API attach is what made key injection reliable).
4. Poll SSH up to ~10min: 'running' can precede a finished image pull.
5. Cost printed at every step; two strikes on any one image then stop.
"""
import json, os, sys, time, urllib.request, urllib.error, subprocess

K = os.environ["VASTAI_API"]
H = {"Authorization": "Bearer " + K, "Content-Type": "application/json"}
IMAGE = os.environ.get("IMAGE", "pytorch/pytorch:2.8.0-cuda12.6-cudnn9-devel")
LABEL = os.environ.get("LABEL", "con-demo-v2")
MAXPRICE = float(os.environ.get("MAXPRICE", "0.60"))
MINVRAM = int(os.environ.get("MINVRAM", "40000"))
DISK = int(os.environ.get("DISK", "200"))
SSH_KEY = os.environ.get("SSH_KEY", "/root/.ssh/vast_karsus")
STRIKES_MAX = 2

def req(m, p, b=None):
    r = urllib.request.Request("https://console.vast.ai/api/v0" + p,
                               data=json.dumps(b).encode() if b is not None else None,
                               headers=H, method=m)
    try:
        return json.loads(urllib.request.urlopen(r, timeout=90).read().decode())
    except urllib.error.HTTPError as e:
        return {"http": e.code, "body": e.read().decode()[:400]}

def credit():
    return req("GET", "/users/current/").get("credit", -1)

def t0():
    return time.time()

def cost(ts, rate):
    return (time.time() - ts) / 3600.0 * rate

print(f"[v2] credit ${credit():.3f}")

# ---- offer search ----
q = {"num_gpus": {"eq": 1}, "rentable": {"eq": True}, "rented": {"eq": False},
     "verified": {"eq": True}, "gpu_ram": {"gte": MINVRAM}, "disk_space": {"gte": DISK},
     "reliability2": {"gte": 0.95}, "type": "ondemand", "limit": 300,
     "order": [["dph_total", "asc"]]}
offers = req("POST", "/bundles/", q).get("offers", [])
bad = {"Tesla V100", "Q RTX 8000", "CMP 170HX", "Titan RTX", "Tesla P40", "Tesla P100",
       "Tesla T4", "Tesla K80", "RTX 4000", "RTX A2000", "A4500"}
BLACKWELL = {"GB10", "GB200", "GB300", "B100", "B200", "RTX PRO", "5090", "5080", "5070", "BLACKWELL"}
c = [x for x in offers
     if x["dph_total"] <= MAXPRICE and x["gpu_name"] not in bad
     and not any(b.lower() in (x.get("gpu_name") or "").lower() for b in BLACKWELL)
     and (x.get("compute_cap") or 0) >= 80 and (x.get("compute_cap") or 0) < 1000
     and (x.get("cpu_ram") or 0) / 1024 >= 64
     and (x.get("cpu_cores_effective") or 0) >= 16
     and (x.get("inet_down") or 0) >= 400]
print(f"[v2] candidates: {len(c)}")
for x in c[:6]:
    print(f"  {x['id']} {x['gpu_name']} {x['gpu_ram']/1024:.0f}GB ${x['dph_total']:.3f}/h "
          f"rel={x.get('reliability2'):.2f} down={int(x.get('inet_down') or 0)}Mbps "
          f"{x.get('geolocation')} ip={x.get('public_ipaddr')}")
if not c:
    sys.exit("[v2] no candidate offer matched")

PUB = open(SSH_KEY + ".pub").read().strip()
PUB2 = ""
if os.path.exists("/root/.ssh/vast_rsa.pub"):
    PUB2 = open("/root/.ssh/vast_rsa.pub").read().strip()

ONSTART_PARTS = [
    "#!/bin/bash\n",
    "mkdir -p /root/.ssh /workspace/out\n",
    "chmod 700 /root/.ssh\n",
    "echo '%s' >> /root/.ssh/authorized_keys\n" % PUB,
]
if PUB2:
    ONSTART_PARTS.append("echo '%s' >> /root/.ssh/authorized_keys\n" % PUB2)
ONSTART_PARTS += [
    "chmod 600 /root/.ssh/authorized_keys\n",
    "if ! command -v sshd >/dev/null 2>&1; then apt-get update -qq && DEBIAN_FRONTEND=noninteractive apt-get install -y -qq openssh-server >/dev/null 2>&1; fi\n",
    "sed -i 's/^#*PermitRootLogin.*/PermitRootLogin yes/' /etc/ssh/sshd_config 2>/dev/null\n",
    "sed -i 's/^#*PubkeyAuthentication.*/PubkeyAuthentication yes/' /etc/ssh/sshd_config 2>/dev/null\n",
    "pgrep -x sshd >/dev/null 2>&1 || /usr/sbin/sshd 2>/dev/null\n",
    "date -u > /workspace/BOOTED\n",
]
ONSTART = "".join(ONSTART_PARTS)

def try_ssh(host, port):
    r = subprocess.run(
        ["ssh", "-i", SSH_KEY, "-o", "StrictHostKeyChecking=no", "-o",
         "UserKnownHostsFile=/dev/null", "-o", "BatchMode=yes", "-o", "ConnectTimeout=8",
         "-p", str(port), f"root@{host}", "echo CONNECTED"],
        capture_output=True, text=True, timeout=20)
    return "CONNECTED" in (r.stdout or "")

strikes = 0
for cand in c[:6]:
    if strikes >= STRIKES_MAX:
        print("[v2] two strikes — stopping per rule")
        sys.exit(2)
    ts = t0()
    rate = cand["dph_total"]
    print(f"[v2] renting offer {cand['id']} {cand['gpu_name']} ${rate:.3f}/h ...")
    body = {"image": IMAGE, "disk": DISK, "label": LABEL, "runtype": "ssh", "onstart": ONSTART}
    r = req("PUT", f"/asks/{cand['id']}/", body)
    if not r.get("success") or not r.get("new_contract"):
        print(f"[v2] rent failed: {json.dumps(r)[:300]} — next candidate")
        continue
    cid = r["new_contract"]
    print(f"[v2] contract {cid} — attaching key via API ...")
    req("POST", f"/instances/{cid}/ssh/", {"ssh_key": PUB})
    if PUB2:
        req("POST", f"/instances/{cid}/ssh/", {"ssh_key": PUB2})
    ok = False
    host = port = None
    for i in range(30):  # ~10 min
        time.sleep(20)
        info = req("GET", f"/instances/{cid}/")
        host = info.get("ssh_host"); port = info.get("ssh_port")
        ip = info.get("public_ipaddr")
        st = info.get("actual_status")
        print(f"  [{i}] status={st} proxy={host}:{port} ip={ip} cost=${cost(ts, rate):.3f}", flush=True)
        if not host or not port:
            continue
        if try_ssh(host, port):
            ok = True; break
        if ip and try_ssh(ip, 22):
            ok = True; host, port = ip, 22; break
    if not ok:
        strikes += 1
        print(f"[v2] SSH never came up (${cost(ts, rate):.3f} burned) — destroy, next candidate")
        req("DELETE", f"/instances/{cid}/")
        continue
    print(f"[v2] CONNECTED via {host}:{port} after ${cost(ts, rate):.3f}")
    print(json.dumps({"contract": cid, "ssh_host": host, "ssh_port": port,
                      "label": LABEL, "gpu": cand["gpu_name"], "rate": rate,
                      "image": IMAGE}, indent=2))
    sys.exit(0)

sys.exit("[v2] exhausted candidates")
