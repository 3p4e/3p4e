#!/usr/bin/env python3
"""Vast.ai GPU box for the showcase renders (5 Dec 2026). Rules: no boxes in the EU, UK, US, KR (or CN); reliability >= 0.95; direct SSH.
  vast_box.py scan [min_gpu_gb]                 cheapest suitable on-demand offers
  vast_box.py create <offer_id> <onstart.sh> [disk_gb] [bid $/h]   rent it (bid also from $VAST_BID) (image tag exact, ssh_direct), wait for running, print id ip port;
                                                with a bid price the box is interruptible (owner 5 Dec: ~3x cheaper; the pipeline resumes)
  vast_box.py show <id> | destroy <id> | credit
Key from $VASTAI_API (never printed)."""
import os, sys, json, time, urllib.request
H = {"Authorization": "Bearer " + os.environ["VASTAI_API"], "Content-Type": "application/json"}
API = "https://console.vast.ai/api/v0"
IMAGE = "vastai/pytorch:2.8.0-cuda-12.8.1-py312-24.04-2026-11-20"   # exact tag (tools/VAST_SSH.md)
BAD = {"US", "GB", "UK", "KR", "CN", "DE", "FR", "NL", "PL", "SE", "FI", "ES", "IT", "BE", "AT", "CZ", "PT", "IE", "DK", "RO", "BG", "HU", "GR",
       "SK", "SI", "HR", "LT", "LV", "EE", "LU", "CY", "MT"}


def call(path, data=None, method=None):
    r = urllib.request.Request(API + path, data=json.dumps(data).encode() if data is not None else None, headers=H, method=method)
    return json.load(urllib.request.urlopen(r, timeout=60))


def scan(gb=46):
    q = {"gpu_ram": {"gte": gb * 1000}, "num_gpus": {"eq": 1}, "rentable": {"eq": True}, "reliability2": {"gte": 0.95}, "inet_down": {"gte": 300},
         "disk_space": {"gte": 200}, "cpu_ram": {"gte": 64000}, "cuda_max_good": {"gte": 12.8}, "direct_port_count": {"gte": 1},
         "type": "on-demand", "order": [["dph_total", "asc"]], "limit": 300}
    o = call("/bundles/", q, "POST")["offers"]
    return [x for x in o if (x.get("geolocation") or "")[-2:] not in BAD and "GB10" not in x["gpu_name"]]


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[0] == "credit": print("credit", round(call("/users/current/").get("credit", 0), 2))
    elif a[0] == "scan":
        for x in scan(int(a[1]) if len(a) > 1 else 46)[:12]:
            print(f'{x["id"]:>9} ${x["dph_total"]:.3f}/h {x["gpu_name"]:18} {int(x["gpu_ram"]/1000)}GB {str(x.get("geolocation"))[:22]:22} net {int(x.get("inet_down",0)):>5} '
                  f'rel {x.get("reliability2",0):.3f} disk {int(x.get("disk_space",0))} ram {int(x["cpu_ram"]/1000)}')
    elif a[0] == "create":
        oid, onstart = a[1], open(a[2]).read(); disk = int(a[3]) if len(a) > 3 else 160
        body = {"client_id": "me", "image": IMAGE, "disk": disk, "runtype": "ssh_direct", "onstart": onstart, "label": "bd-showcase"}
        bid = a[4] if len(a) > 4 else os.environ.get("VAST_BID")
        if bid: body["price"] = float(bid)   # interruptible: GPU bid in $/h (disk is billed on top); arg or $VAST_BID
        r = call(f"/asks/{oid}/", body, "PUT")
        iid = r.get("new_contract"); print("instance", iid, flush=True)
        for _ in range(90):
            i = call(f"/instances/{iid}/").get("instances") or {}
            st = i.get("actual_status")
            if st == "running":
                p = (i.get("ports") or {}).get("22/tcp") or [{}]
                print("running", iid, i.get("public_ipaddr"), p[0].get("HostPort"), f'${i.get("dph_total",0):.3f}/h', i.get("geolocation")); break
            if st in ("offline",) or "error" in str(i.get("status_msg", "")).lower(): print("FAILED", st, i.get("status_msg")); break
            if st == "exited" and not bid: print("FAILED", st, i.get("status_msg")); break   # an outbid interruptible box waits in "exited"
            time.sleep(10)
    elif a[0] == "show": i = call(f"/instances/{a[1]}/").get("instances") or {}; print(i.get("actual_status"), i.get("public_ipaddr"), (i.get("ports") or {}).get("22/tcp"), i.get("dph_total"))
    elif a[0] == "destroy": print(call(f"/instances/{a[1]}/", None, "DELETE"))
