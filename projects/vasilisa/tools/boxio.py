#!/usr/bin/env python3
"""The box over SSH. A cloud session can only send HTTPS, so our relay makes the SSH connection (projects/b2b-studio/tools/VAST_SSH.md, remote.py); on a computer with SSH, plain ssh -p PORT root@IP does the same.
  boxio.py key ID                 attach the relay's public key to a rented box
  boxio.py run 'COMMAND' [sec]    short command on the box (long jobs: setsid nohup ... < /dev/null &)
  boxio.py put LOCAL REMOTE       one file, checked by sha256
  boxio.py pull REMOTE_DIR LOCAL  every finished file under a folder, checked by sha256; only what is new
BOX="IP PORT" names the box."""
import base64, hashlib, os, shlex, sys, time
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, os.path.join(os.path.dirname(os.path.realpath(__file__)), "../../b2b-studio/tools")); import remote as r
K, UP, CH = "/opt/abra-v3/abra_v3_key", "/opt/stacks/_upload", 1_000_000   # the relay cuts answers near 2 MB of base64
def box(): return os.environ["BOX"].split()
def opt(): ip, port = box(); return f"-i {K} -o BatchMode=yes -o StrictHostKeyChecking=accept-new -o UserKnownHostsFile=/tmp/kh_{ip}_{port} -o ConnectTimeout=20 -o ServerAliveInterval=15 -o LogLevel=ERROR"
def run(cmd, t=90): ip, port = box(); b = base64.b64encode(cmd.encode()).decode(); return r.relay(f"echo {b} | base64 -d | ssh {opt()} -p {port} root@{ip} bash 2>&1 | grep -v '^Welcome to vast.ai\\|^Have fun!'", t)


def again(f, n=6):          # reads only: a command that changes something is never repeated blindly
    for i in range(n):
        try: return f()
        except Exception as e: err = e; time.sleep(3 * (i + 1))
    raise SystemExit(f"relay not reachable: {err}")


def put(src, dst):
    d = open(src, "rb").read(); h = hashlib.sha256(d).hexdigest(); t = f"{UP}/vas_{h[:12]}"; ip, port = box()
    with ThreadPoolExecutor(6) as ex: list(ex.map(lambda n: r._post("/file/write", {"path": f"{t}.p/{n:010d}", "content_b64": base64.b64encode(d[n:n + 400_000]).decode(), "mkdir": True}, 120), range(0, len(d), 400_000)))
    print(r.relay(f"cat {t}.p/* > {t}; rm -rf {t}.p; scp {opt()} -P {port} {t} root@{ip}:{shlex.quote(dst)}; rm -f {t}", 600).strip()[-300:], end="")
    if h not in run(f"sha256sum {shlex.quote(dst)}"): raise SystemExit("UPLOAD FAILED " + dst)
    print("sent", dst, len(d))


def fetch(src, dst, h, size):
    def part(off):
        def f():
            n = min(CH, size - off); b = base64.b64decode(run(f"dd if={shlex.quote(src)} bs=1M iflag=skip_bytes,count_bytes skip={off} count={n} status=none | base64 -w0").split()[-1])
            if len(b) != n: raise IOError(f"short piece {len(b)}/{n}")
            return b
        return again(f)
    d = b"".join(map(part, range(0, size, CH)))
    if hashlib.sha256(d).hexdigest() != h: print("SHA_MISMATCH", src); return False
    os.makedirs(os.path.dirname(dst) or ".", exist_ok=True)
    if os.path.exists(dst): os.replace(dst, f"{dst}.{int(time.time())}.bak")
    open(dst + ".part", "wb").write(d); os.replace(dst + ".part", dst); return True


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[:1] == ["key"]:
        import vast_box as v
        pub = r.relay(f"ssh-keygen -y -f {K}").strip(); assert pub.startswith("ssh-"), "relay key not readable"; print("attached" if v.call(f"/instances/{a[1]}/ssh/", {"ssh_key": pub}, "POST").get("success") else "CHECK")
    elif a[:1] == ["run"]: print(run(a[1], int(a[2]) if len(a) > 2 else 90), end="")
    elif a[:1] == ["put"]: put(a[1], a[2])
    elif a[:1] == ["pull"]:
        L = [x.split(" ", 2) for x in again(lambda: run(f"cd {shlex.quote(a[1])} && find . -type f ! -name '*.part*' | while read -r f; do echo \"$(sha256sum < \"$f\" | cut -c1-64) $(stat -c %s \"$f\") $f\"; done")).splitlines() if len(x.split(" ", 2)) == 3 and len(x.split()[0]) == 64]
        new = [(f"{a[1]}/{f[2:]}", f"{a[2]}/{f[2:]}", h, int(s)) for h, s, f in L if not (os.path.exists(f"{a[2]}/{f[2:]}") and hashlib.sha256(open(f"{a[2]}/{f[2:]}", "rb").read()).hexdigest() == h)]
        with ThreadPoolExecutor(4) as ex: ok = list(ex.map(lambda x: fetch(*x), new))
        print(f"PULLED {sum(ok)} new, {len(L)} on the box" + (", ALL VERIFIED" if all(ok) and L else ", CHECK")); sys.exit(0 if all(ok) else 1)
    else: sys.exit(__doc__)
