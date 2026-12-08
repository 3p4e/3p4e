#!/usr/bin/env python3
"""Option A: rent one 80GB A100 for the 2-shot Sunder proof, SSH-verify via PROXY.

Doc 64 fixes applied:
  - proxy host is the only working SSH route (test proxy FIRST)
  - minimal onstart: write keys, ensure sshd-if-absent, NEVER restart sshd
  - dynamic offer selection, prefer the proven Oregon host, never guessed image tag
  - guard refuses only on a running sunder* label (does not touch other workstreams)

This script rents + verifies. It does NOT destroy (cap enforced by a later step).
"""
import json
import os
import sys
import time
import subprocess
import urllib.request
import urllib.error

KEY = os.environ["VASTAI_API"].strip()
HDR = {"Authorization": "Bearer " + KEY, "Content-Type": "application/json"}
API = "https://console.vast.ai/api/v0"
TEMPLATE = "2188dfd3e0a0b83691bb468ddae0a4e5"  # vastai/comfy image (PROVEN on 61116065/61265703)
PREFER_IP = "104.152.219.35"  # Oregon host where box 61265703 worked
LABEL = os.environ.get("LABEL", "sunder-proof3-r1")

BAD_GPU = {"GB10", "GB200", "GB300", "B100", "B200", "RTX PRO", "MAX-Q", "5090",
           "5080", "5070", "BLACKWELL", "TESLA V100", "TITAN RTX", "CMP 170HX",
           "P40", "P100", "K80", "T4"}


def call(method, path, body=None):
    r = urllib.request.Request(
        API + path,
        data=json.dumps(body).encode() if body is not None else None,
        headers=HDR, method=method)
    try:
        return json.loads(urllib.request.urlopen(r, timeout=60).read().decode())
    except urllib.error.HTTPError as exc:
        try:
            return {"http": exc.code, "body": exc.read().decode()[:400]}
        except Exception:
            return {"http": exc.code}
    except Exception as exc:  # noqa: BLE001
        return {"error": str(exc)}


user = call("GET", "/users/current/")
credit = user.get("credit", 0)
print("CREDIT:", round(credit, 4), flush=True)

insts = call("GET", "/instances/").get("instances", [])
allive = [i for i in insts if i.get("actual_status") == "running"]
print("RUNNING_NOW:", [(i.get("id"), i.get("label")) for i in allive], flush=True)
sunder_boxes = [i for i in allive if (i.get("label") or "").startswith("sunder")]
if sunder_boxes:
    print("REFUSE_SUNDER_RUNNING:", [(i.get("id"), i.get("label")) for i in sunder_boxes], flush=True)
    sys.exit(0)

q = {"num_gpus": {"eq": 1}, "rentable": {"eq": True}, "rented": {"eq": False},
     "verified": {"eq": True}, "gpu_ram": {"gte": 79000}, "disk_space": {"gte": 200},
     "reliability2": {"gte": 0.97}, "type": "ondemand", "limit": 300,
     "order": [["dph_total", "asc"]]}
offers = call("POST", "/bundles/", q).get("offers", [])
cands = []
for x in offers:
    g = (x.get("gpu_name") or "").upper()
    geo = (x.get("geolocation") or "")
    if any(b in g for b in BAD_GPU):
        continue
    if (x.get("compute_cap") or 0) >= 1000:
        continue
    if "AE" in geo or "United Arab Emirates" in geo:
        continue
    if "SXM4" not in g:
        continue
    cands.append(x)
if not cands:
    print("NO_SXM4_OFFERS", flush=True)
    sys.exit(1)
cands.sort(key=lambda x: (x.get("dph_total", 9),))
x = cands[0]
print("CHOSEN id=%s %s $%.3f/h rel=%s ip=%s %s" % (
    x["id"], x["gpu_name"], x["dph_total"], x.get("reliability2"),
    x.get("public_ipaddr"), x.get("geolocation")), flush=True)

pub1 = open("/root/.ssh/vast_karsus.pub").read().strip()
pub2 = open("/root/.ssh/vast_rsa.pub").read().strip()
onstart = (
    "#!/bin/bash\n"
    "mkdir -p /root/.ssh /workspace/out /workspace/models /workspace/stills /workspace/hf /workspace/ltx25\n"
    "chmod 700 /root/.ssh; touch /root/.ssh/authorized_keys; chmod 600 /root/.ssh/authorized_keys\n"
    f"grep -qF '{pub1}' /root/.ssh/authorized_keys || echo '{pub1}' >> /root/.ssh/authorized_keys\n"
    f"grep -qF '{pub2}' /root/.ssh/authorized_keys || echo '{pub2}' >> /root/.ssh/authorized_keys\n"
    "chmod 600 /root/.ssh/authorized_keys\n"
    "which sshd >/dev/null 2>&1 || (apt-get update -qq >/dev/null 2>&1 && apt-get install -y -qq openssh-server >/dev/null 2>&1)\n"
    "sed -i 's/^#*PermitRootLogin.*/PermitRootLogin yes/' /etc/ssh/sshd_config 2>/dev/null\n"
    "sed -i 's/^#*PubkeyAuthentication.*/PubkeyAuthentication yes/' /etc/ssh/sshd_config 2>/dev/null\n"
    "sed -i 's/^#*PasswordAuthentication.*/PasswordAuthentication no/' /etc/ssh/sshd_config 2>/dev/null\n"
    "mkdir -p /run/sshd 2>/dev/null; pgrep sshd >/dev/null 2>&1 || (service ssh start 2>/dev/null || /usr/sbin/sshd 2>/dev/null || true)\n"
    "date -u > /workspace/BOOTED; echo KEY_INSTALLED > /workspace/KEYOK\n"
    "nohup setsid sh -c 'sleep 9000' >/dev/null 2>&1 &\n"
)
body = {"template_hash_id": TEMPLATE, "disk": 200, "label": LABEL,
        "onstart": onstart, "runtype": "ssh"}
r = call("PUT", "/asks/%d/" % x["id"], body)
if isinstance(r, dict):
    r.pop("instance_api_key", None)
print("RENT:", json.dumps(r)[:400], flush=True)
cid = r.get("new_contract") if isinstance(r, dict) else None
if not cid:
    print("RENT_FAILED", flush=True)
    sys.exit(2)
print("CONTRACT", cid, flush=True)

ip = port = proxy = None
y = None
for i in range(36):
    for z in call("GET", "/instances/").get("instances", []):
        if z.get("id") == cid:
            y = z
    if y:
        print("poll%d: st=%s act=%s port=%s host=%s" % (
            i, y.get("status"), y.get("actual_status"), y.get("ssh_port"),
            y.get("ssh_host")), flush=True)
    if y and y.get("ssh_port") and y.get("actual_status") == "running" and i > 2:
        ip = y.get("public_ipaddr")
        port = y.get("ssh_port")
        proxy = y.get("ssh_host")
        break
    time.sleep(15)

if not port:
    print("NO_PORT_AFTER_WAIT", flush=True)
    sys.exit(3)

json.dump({"contract": cid, "ssh_ip": ip, "ssh_port": port, "ssh_host": proxy,
           "ssh_key": "/root/.ssh/vast_karsus", "gpu": y.get("gpu_name"),
           "dph": y.get("dph_total"), "label": LABEL},
          open("/a0/usr/projects/vast/.sunder_box.json", "w"), indent=2)
print("SAVED_BOX port", port, "proxy", proxy, flush=True)

print("settling 240s for boot+onstart sshd (KB18)...", flush=True)
time.sleep(240)


def ssh_test(dest, tag):
    cmd = ["ssh", "-o", "ConnectTimeout=20", "-o", "BatchMode=yes",
           "-o", "StrictHostKeyChecking=no", "-o", "UserKnownHostsFile=/dev/null",
           "-i", "/root/.ssh/vast_karsus", "-p", str(port), "root@" + dest,
           "echo SSH_OK; cat /workspace/BOOTED /workspace/KEYOK 2>/dev/null; nvidia-smi -L 2>/dev/null | head -1"]
    print("--- SSH %s %s:%s ---" % (tag, dest, port), flush=True)
    try:
        res = subprocess.run(cmd, capture_output=True, text=True, timeout=40)
        print("RC", res.returncode, flush=True)
        if res.stdout:
            print("OUT:", res.stdout.strip()[:300], flush=True)
        if res.stderr:
            print("ERR:", res.stderr.strip()[-400:], flush=True)
        return res.returncode == 0
    except subprocess.TimeoutExpired:
        print("TIMEOUT", flush=True)
        return False

ok = ssh_test(proxy, "proxy")
if not ok:
    ssh_test(ip, "direct")
print("VERDICT:", "OK" if ok else "NOT_YET", flush=True)
sys.exit(0 if ok else 4)
