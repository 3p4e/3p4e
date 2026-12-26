#!/usr/bin/env python3
"""Talk to a rented studio box through our relay (SSH runs on the relay, because a cloud session cannot open it directly; see docs/AGENT_DEPLOY_GUIDE_KVM4.md and tools/VAST_SSH.md).
Rent with tools/vast_box.py create OFFER render/studio_box/onstart.sh 180, then:
  box.py key ID                     attach the relay's public key to the box
  box.py run IP PORT 'COMMAND'      short command on the box (long jobs: setsid nohup ... &)
  box.py put IP PORT LOCAL REMOTE   small file to the box
  box.py get IP PORT REMOTE LOCAL   file from the box, checked by sha256
Not for H3 material: the relay is in Germany."""
import base64, hashlib, os, shlex, shutil, sys, time
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../tools")); import remote as r
K = "/opt/abra-v3/abra_v3_key"; UP = "/opt/stacks/_upload"; CH = 1_000_000


def opt(ip, port): return f"-i {K} -o BatchMode=yes -o StrictHostKeyChecking=accept-new -o UserKnownHostsFile=/tmp/kh_{ip}_{port} -o ConnectTimeout=20 -o ServerAliveInterval=15"
def run(ip, port, cmd, t=70): b = base64.b64encode(cmd.encode()).decode(); return r.relay(f"echo {b} | base64 -d | ssh {opt(ip, port)} -o LogLevel=ERROR -p {port} root@{ip} bash 2>&1 | grep -v '^Welcome to vast.ai\\|^Have fun!'", t)


def again(f, ok=bool, n=20):
    for i in range(n):
        try:
            if ok(o := f()): return o
        except Exception as e: err = e
        time.sleep(4)
    raise SystemExit("relay not reachable; run the same command again to continue")


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[0] == "key":
        import vast_box as v
        pub = r.relay(f"ssh-keygen -y -f {K}").strip(); assert pub.startswith("ssh-"); print("attached" if v.call(f"/instances/{a[1]}/ssh/", {"ssh_key": pub}, "POST").get("success") else "CHECK")
    elif a[0] == "run": print(run(a[1], a[2], a[3]), end="")
    elif a[0] == "put":
        ip, port, src, dst = a[1:]; d = open(src, "rb").read(); h = hashlib.sha256(d).hexdigest(); assert len(d) < 5_000_000; t = f"{UP}/studio_{h[:12]}"
        for n in range(0, len(d), 130_000): r._post("/file/write", {"path": f"{t}.p/{n:09d}", "content_b64": base64.b64encode(d[n:n + 130_000]).decode(), "mkdir": True}, 60)
        r.relay(f"cat {t}.p/* > {t}; rm -rf {t}.p; scp {opt(ip, port)} -P {port} {t} root@{ip}:{shlex.quote(dst)}; rm -f {t}", 70); assert h in run(ip, port, f"sha256sum {shlex.quote(dst)}"); print("sent", dst)
    elif a[0] == "get":                                               # reads only, so every step may repeat; finished pieces stay in LOCAL.parts
        ip, port, src, dst = a[1:]; q = shlex.quote(src); h, size = again(lambda: run(ip, port, f"sha256sum {q}; stat -c %s {q}")).split()[0::2][:2]; size = int(size); D = f"{dst}.parts/{h[:12]}"; os.makedirs(D, exist_ok=True)
        for off in range(0, size, CH):
            f = f"{D}/{off:012d}"; n = min(CH, size - off)
            if os.path.exists(f): continue
            d = again(lambda: base64.b64decode(run(ip, port, f"dd if={q} bs=1M iflag=skip_bytes,count_bytes skip={off} count={n} status=none | base64 -w0").split()[-1]), lambda d: len(d) == n)
            open(f + ".t", "wb").write(d); os.replace(f + ".t", f)
        data = b"".join(open(f"{D}/{x}", "rb").read() for x in sorted(os.listdir(D))); assert hashlib.sha256(data).hexdigest() == h, "checksum"; open(dst, "wb").write(data); shutil.rmtree(dst + ".parts"); print("got", dst, size)
