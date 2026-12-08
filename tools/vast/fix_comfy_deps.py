import subprocess, sys, zipfile, glob, os, site

SP = site.getsitepackages()[0] if site.getsitepackages() else "/opt/conda/lib/python3.11/site-packages"
print("site-packages:", SP, flush=True)

# 1. fetch wheel only (download, bypass pip's broken install machinery)
r = subprocess.run(
    [sys.executable, "-m", "pip", "download", "--no-deps", "comfy-kitchen==0.2.41", "-d", "/tmp/kitchen"],
    capture_output=True, text=True
)
print("download rc:", r.returncode, flush=True)
whls = sorted(glob.glob("/tmp/kitchen/comfy_kitchen*.whl"))
if not whls:
    print("NO WHEEL", r.stdout[-400:], r.stderr[-400:])
    sys.exit(1)
whl = whls[0]
print("wheel:", whl.split("/")[-1], "size:", os.path.getsize(whl), flush=True)

# 2. extract directly into site-packages
with zipfile.ZipFile(whl) as z:
    for n in z.namelist():
        if n.endswith("/"):
            continue
        if ".dist-info" in n or n.endswith(".data"):
            continue
        dest = os.path.join(SP, n)
        os.makedirs(os.path.dirname(dest), exist_ok=True)
        with z.open(n) as src, open(dest, "wb") as f:
            f.write(src.read())
print("extracted", flush=True)

# 3. verify
import comfy_kitchen as ck
print("KITCHEN_OK", getattr(ck, "__version__", "?"), flush=True)
