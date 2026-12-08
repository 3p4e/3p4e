#!/usr/bin/env python3
"""Submit every I2V jobfile in /workspace/i2v_jobs to a local ComfyUI.

Run this ON the Vast box. Prints one line per job: OK <prompt_id> <file> or
FAIL <file> <error>, and a final summary. Never silently swallows a rejection
(the earlier 720-divisibility failure was silent until the clip was missing).
"""
import glob
import json
import os
import time
from pathlib import Path
import urllib.error
import urllib.request

BASE = "http://127.0.0.1:8188"
JOBS = "/workspace/i2v_jobs"


def post_prompt(graph):
    body = json.dumps({"prompt": graph, "client_id": "abra_i2v_batch"}).encode()
    req = urllib.request.Request(
        BASE + "/prompt", data=body, headers={"Content-Type": "application/json"}
    )
    with urllib.request.urlopen(req, timeout=120) as r:
        return json.load(r)


def main():
    files = sorted(glob.glob(os.path.join(JOBS, "job_*.json")))
    print(f"jobfiles found: {len(files)}", flush=True)
    ok = 0
    fail = 0
    for p in files:
        name = Path(p).name
        try:
            graph = json.load(open(p))
            res = post_prompt(graph)
            pid = res.get("prompt_id")
            if pid:
                ok += 1
                print(f"OK   {pid}  {name}", flush=True)
            else:
                fail += 1
                print(f"FAIL {name}  no prompt_id: {res}", flush=True)
        except urllib.error.HTTPError as e:
            fail += 1
            detail = e.read().decode(errors="replace")[:400]
            print(f"FAIL {name}  HTTP {e.code}: {detail}", flush=True)
        except Exception as e:  # noqa: BLE001
            fail += 1
            print(f"FAIL {name}  {type(e).__name__}: {e}", flush=True)
        time.sleep(0.4)

    print(f"\nSUBMITTED ok={ok} fail={fail} total={len(files)}", flush=True)


if __name__ == "__main__":
    main()
