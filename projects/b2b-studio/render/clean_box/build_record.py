"""Checks the running ComfyUI against versions.env and writes BUILD_RECORD.json. Called by setup_clean_box.sh."""
import hashlib, importlib.metadata as md, json, platform, re, subprocess, sys, time, urllib.request
from pathlib import Path

here, work, port, rehearsal = Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3], sys.argv[4] == "1"
want = dict(re.findall(r"^(\w+)=(\S+)", (here / "versions.env").read_text(), re.M))
get = lambda p: json.load(urllib.request.urlopen(f"http://127.0.0.1:{port}{p}", timeout=120))
run = lambda *c: subprocess.run(c, capture_output=True, text=True).stdout.strip()
stats, nodes = get("/system_stats"), get("/object_info")

# every node type that ltx_batch.py uses
batch = here.parent / "ltx_batch.py"
used = sorted(set(re.findall(r'"class_type": "(\w+)"', batch.read_text()))) if batch.exists() else []
problems = [f"node missing: {n}" for n in used if n not in nodes]
if not used:
    problems.append("ltx_batch.py not found next to the clean_box folder")
if md.version("torch") != want["TORCH_VERSION"]:
    problems.append(f"torch is {md.version('torch')}, expected {want['TORCH_VERSION']}")
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
record = {
    "made": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "rehearsal": rehearsal, "wanted": want,
    "python": platform.python_version(), "comfyui": stats["system"].get("comfyui_version"),
    "commits": {n: run("git", "-C", str(work / p), "rev-parse", "HEAD") for n, p in (("ComfyUI", "ComfyUI"), ("LTXVideo", "ComfyUI/custom_nodes/ComfyUI-LTXVideo"))},
    "gpu": "" if rehearsal else run("nvidia-smi", "--query-gpu=name,driver_version,memory.total", "--format=csv,noheader"),
    "os": platform.platform(), "ffmpeg": run("ffmpeg", "-version").split("\n")[0],
    "packages": dict(sorted((d.metadata["Name"], d.version) for d in md.distributions())),
    "models": [] if rehearsal else [l.split() for l in (here / "models.lock").read_text().splitlines() if l and l[0] != "#"],
    "script_sha256": {f.name: sha(f) for f in sorted(here.iterdir()) if f.is_file()} | ({"ltx_batch.py": sha(batch)} if used else {}),
    "nodes_checked": used, "problems": problems}
(work / "BUILD_RECORD.json").write_text(json.dumps(record, indent=1))
print(f"ComfyUI {record['comfyui']}, torch {md.version('torch')}, {len(record['packages'])} packages, {len(used)} node types checked")
sys.exit("STOP: " + "; ".join(problems) if problems else 0)
