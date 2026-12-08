#!/usr/bin/env python3
"""Pull + analyze + strip + name a finished Abracadabra K6 clip, append to delivery index."""
import json, os, re, subprocess, sys

ROOT = "/a0/usr/projects/vast"
BOX = "root@ssh5.vast.ai"
PORT = "35060"
KEY = "/root/.ssh/vast_karsus"
JOBS = os.path.join(ROOT, "tools/vast/jobfiles/abra_k6_jobs_v3.json")
DELIV = os.path.join(ROOT, "media/abracadabra_render/delivery")
ANALYZE = os.path.join(ROOT, "tools/analyze_clip.py")
PY = "/opt/venv/bin/python"

os.makedirs(DELIV, exist_ok=True)


def slug(s):
    s = re.sub(r"[^\w\-]+", "_", s, flags=re.UNICODE)
    return re.sub(r"_+", "_", s).strip("_")[:48]


def sh(cmd):
    return subprocess.run(cmd, shell=True, capture_output=True, text=True)


def pull(idx):
    """Copy the clip home; return local path or None."""
    local = os.path.join(DELIV, f"raw_{idx:02d}.mp4")
    if os.path.exists(local) and os.path.getsize(local) > 10000:
        return local
    sh(f"scp -q -o StrictHostKeyChecking=no -o UserKnownHostsFile=/dev/null "
       f"-o ConnectTimeout=15 -i {KEY} -P {PORT} {BOX}:/workspace/out_k6/abra_k6_{idx:02d}.mp4 {local}")
    if os.path.exists(local) and os.path.getsize(local) > 10000:
        return local
    return None


def analyze(path):
    r = sh(f"{PY} {ANALYZE} {path}")
    try:
        return json.loads(r.stdout)
    except Exception:
        return None


def strip(path, out):
    sh(f"ffmpeg -v error -y -i {path} -vf \"select='eq(n\\,2)+eq(n\\,25)+eq(n\\,48)+eq(n\\,72)+eq(n\\,94)',"
       f"scale=416:-1,tile=5x1\" -frames:v 1 {out}")
    return os.path.exists(out)


def main():
    jobs = json.load(open(JOBS))
    idxs = [int(a) for a in sys.argv[1:]]
    idxfile = os.path.join(DELIV, "INDEX.md")
    lines = []
    for idx in idxs:
        meta = jobs[idx]
        name = meta.get("name", f"job{idx}")
        effect = meta.get("effect", "")
        variant = meta.get("variant", "day" if idx < 35 else "night")
        local = pull(idx)
        if not local:
            lines.append(f"| {idx:02d} | {name} | **not found on box** | — | — |")
            continue
        a = analyze(local)
        stem = f"{idx:02d}_{slug(name)}_{slug(effect)}_{variant}"
        final = os.path.join(DELIV, stem + ".mp4")
        strip_path = os.path.join(DELIV, stem + "_strip.png")
        if os.path.abspath(local) != os.path.abspath(final):
            if os.path.exists(final):
                os.remove(final)
            os.rename(local, final)
        made = strip(final, strip_path)
        if a:
            m = a["motion"]
            lu = a["luma"]
            det = lu.get("detail_std_mean")
            ok_m = "PASS" if m["mean"] >= 2.5 else "FAIL"
            ok_f = "PASS" if m["frozen_pct"] < 5 else "FAIL"
            ok_b = "PASS" if lu["black"] == 0 else "FAIL"
            det_s = f"{det:.2f}" if isinstance(det, (int, float)) else "—"
            lines.append(
                f"| {idx:02d} | {name} | {effect} | {variant} | "
                f"{m['mean']:.2f} ({ok_m}) | frozen {ok_f} | black {ok_b} | "
                f"luma {lu['mean']:.1f}/{lu['std']:.2f} | detail {det_s} | `{final}` |"
            )
        else:
            lines.append(f"| {idx:02d} | {name} | {effect} | {variant} | analysis failed | | | | | `{final}` |")
        print(f"CLIP {final}")
        if made:
            print(f"STRIP {strip_path}")

    header = ("# Abracadabra K6 delivery\n\n"
              "| # | item | effect | variant | motion | frozen | black | luma mean/std | detail | file |\n"
              "|---|---|---|---|---|---|---|---|---|\n")
    existing = ""
    if os.path.exists(idxfile):
        existing = open(idxfile).read()
        existing = "\n".join(existing.split("\n")[4:]).strip("\n")
    rows = existing.split("\n") if existing else []
    rows = [r for r in rows if r.startswith("|") and not r.startswith("| #")]
    rows.extend(lines)
    with open(idxfile, "w") as f:
        f.write(header + "\n".join(rows) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
