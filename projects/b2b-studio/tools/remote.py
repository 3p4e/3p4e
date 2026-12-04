#!/usr/bin/env python3
"""Remote helpers (no secrets in here: everything comes from the environment).
The cloud container has no outbound SSH, so commands go through the KVM4 runner (RUNNER_URL / RUNNER_TOKEN, or KVM4_RUNNER_*);
the Mumbai VPS (bigdogma.tech) is reached from the relay with its deploy key.
  remote.py relay  '<cmd>' [timeout]          shell on the relay
  remote.py india  '<cmd>' [timeout]          shell on the Mumbai VPS (via the relay)
  remote.py put    <local file> <india path>  chunked upload (checksummed) relay:/opt/stacks/_upload -> Mumbai path
  remote.py get    <india path> <local file>  download a Mumbai file (base64 chunks through the relay)
  remote.py rget   <relay path> <local file>  download a relay file
"""
import socket, ssl, urllib.error, os, sys, json, base64, hashlib, time, urllib.request
from concurrent.futures import ThreadPoolExecutor
URL = (os.environ.get("RUNNER_URL") or os.environ["KVM4_RUNNER_URL"]).rstrip("/")
TOK = os.environ.get("RUNNER_TOKEN") or os.environ["KVM4_RUNNER_TOKEN"]
H = {"Authorization": "Bearer " + TOK, "Content-Type": "application/json"}
INDIA = "root@189.72.149.20"; KEY = "/opt/abra-v3/bd_deploy_key"
SSH = f"ssh -i {KEY} -o BatchMode=yes -o StrictHostKeyChecking=accept-new -o ConnectTimeout=15 -o ServerAliveInterval=15 {INDIA}"

def _post(path, body, timeout):
    # 4 Dec 2026: a /shell call whose connection dropped AFTER the command had started was retried, so a send script ran twice
    # and mailed 5 companies twice. Shell commands are retried only when the relay was never reached (connection refused,
    # DNS, TLS handshake); a timeout or a dropped connection raises instead, and the caller checks the server state.
    for a in range(4):
        try:
            return json.loads(urllib.request.urlopen(urllib.request.Request(URL + path, data=json.dumps(body).encode(), headers=H), timeout=timeout + 60).read() or b"{}")
        except Exception as e:
            r = getattr(e, "reason", e)
            never_reached = isinstance(r, (ConnectionRefusedError, socket.gaierror, ssl.SSLError)) or (isinstance(e, urllib.error.HTTPError) and e.code in (502, 503))
            if a == 3 or (path == "/shell" and not never_reached): raise
            time.sleep(2 * (a + 1))

def relay(cmd, timeout=300):
    o = _post("/shell", {"cmd": cmd, "timeout": timeout}, timeout); return o.get("stdout", "") + o.get("stderr", "")

def india(cmd, timeout=300):
    b = base64.b64encode(cmd.encode()).decode()
    return relay(f"echo {b} | base64 -d | {SSH} bash", timeout)

def put(local, dst):
    data = open(local, "rb").read(); CH = 130_000; name = os.path.basename(dst) + f".{os.getpid()}"
    parts = [data[i:i + CH] for i in range(0, len(data), CH)] or [b""]
    def send(n):
        _post("/file/write", {"path": f"/opt/stacks/_upload/parts_{name}/p{n:05d}", "content_b64": base64.b64encode(parts[n]).decode(), "mkdir": True}, 120); return n
    with ThreadPoolExecutor(6) as ex: list(ex.map(send, range(len(parts))))
    h = hashlib.sha256(data).hexdigest(); up = f"/opt/stacks/_upload/{name}"
    out = relay(f"cd /opt/stacks/_upload/parts_{name} && cat p* > {up} && rm -rf /opt/stacks/_upload/parts_{name} && sha256sum {up} && "
                f"scp -i {KEY} -o BatchMode=yes {up} {INDIA}:{dst} && rm -f {up} && echo SENT", 900)
    if h not in out or "SENT" not in out: raise SystemExit("upload failed: " + out[-300:])
    return dst

def get(src, local):
    size = int(india(f"stat -c %s {src}").strip().split()[-1]); CH = 1_000_000; buf = bytearray()
    for off in range(0, size, CH):
        o = india(f"dd if={src} bs=1M iflag=skip_bytes,count_bytes skip={off} count={min(CH, size - off)} status=none | base64 -w0", 300)
        buf += base64.b64decode(o.strip().split()[-1] if o.strip() else "")
    if len(buf) != size: raise SystemExit(f"short read {len(buf)}/{size}")
    open(local, "wb").write(buf); return local

def rget(src, local):
    """download a relay file (base64 chunks)"""
    size = int(relay(f"stat -c %s {src}").strip().split()[-1]); CH = 1_000_000; buf = bytearray()
    for off in range(0, size, CH):
        o = relay(f"dd if={src} bs=1M iflag=skip_bytes,count_bytes skip={off} count={min(CH, size - off)} status=none | base64 -w0", 300)
        buf += base64.b64decode(o.strip().split()[-1] if o.strip() else "")
    if len(buf) != size: raise SystemExit(f"short read {len(buf)}/{size}")
    open(local, "wb").write(buf); return local

if __name__ == "__main__":
    a = sys.argv[1:]
    if a[0] in ("relay", "india"): print((relay if a[0] == "relay" else india)(a[1], int(a[2]) if len(a) > 2 else 300), end="")
    elif a[0] == "put": print(put(a[1], a[2]))
    elif a[0] == "get": print(get(a[1], a[2]))
    elif a[0] == "rget": print(rget(a[1], a[2]))
