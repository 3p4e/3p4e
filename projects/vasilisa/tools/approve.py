#!/usr/bin/env python3
"""Record the OWNER's choices; nothing downstream runs without them.
  approve.py sheet yaga 111    candidate -> work/sheets/yaga.png        approve.py kf S20 3220 [free]    candidate -> work/kf/S20.png ("free": the painting left the 3D layout, so the clip runs without the depth film)
  approve.py proof go|stop     opens or closes the full run             approve.py status"""
import json, os, shutil, sys, time
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."); W = os.environ.get("WORK", f"{R}/work"); F = f"{W}/approvals.json"; os.makedirs(W, exist_ok=True)
A = json.load(open(F)) if os.path.exists(F) else {"sheets": {}, "kf": {}, "proof": None}; J = json.load(open(f"{R}/render/jobs.json")); a = sys.argv[1:] or ["status"]
if a[0] in ("sheet", "kf") and len(a) in (3, 4):
    key = "sheets" if a[0] == "sheet" else "kf"; src = f"{W}/cand/{key}/{a[1]}_{a[2]}.png"; dst = f"{W}/{key}/{a[1]}.png"
    if not os.path.exists(src): sys.exit(f"no candidate {src}")
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    if os.path.exists(dst): os.makedirs(f"{W}/backup", exist_ok=True); shutil.copy(dst, f"{W}/backup/{key}_{a[1]}_{int(time.time())}.png")
    shutil.copy(src, dst); A[key][a[1]] = int(a[2])
    if key == "kf": A.setdefault("routes", {})[a[1]] = a[3] if len(a) == 4 else "depth"
elif a[0] == "proof" and a[1:] and a[1] in ("go", "stop"): A["proof"] = a[1]
elif a[0] != "status": sys.exit(__doc__)
json.dump(A, open(F, "w"), indent=1); print(f"sheets {len(A['sheets'])}/{len(J['sheets'])}  first frames {len(A['kf'])}/{len(J['keyframes'])}  proof {A['proof']}")
