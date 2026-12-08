#!/usr/bin/env python3
"""Minimal Vast.ai probe: credit + any live instances + full fields for one id.
Usage: VASTAI_API=<key> python3 check_box.py [contract_id]
"""
import json
import os
import sys
import urllib.request
import urllib.error

API_URL = "https://console.vast.ai/api/v0"


def req(method, path, body=None):
    key = os.environ["VASTAI_API"].strip()
    req_obj = urllib.request.Request(
        API_URL + path,
        data=json.dumps(body).encode() if body is not None else None,
        headers={"Authorization": "Bearer " + key, "Content-Type": "application/json"},
        method=method,
    )
    try:
        return json.loads(urllib.request.urlopen(req_obj, timeout=45).read().decode())
    except urllib.error.HTTPError as exc:
        return {"http": exc.code, "body": exc.read().decode()[:300]}
    except Exception as exc:  # noqa: BLE001
        return {"error": str(exc)}


def main():
    cid = int(sys.argv[1]) if len(sys.argv) > 1 else None
    user = req("GET", "/users/current/")
    print("CREDIT:", user.get("credit"))
    insts = req("GET", "/instances/").get("instances", [])
    live = [i for i in insts if i.get("actual_status") == "running" or i.get("status") == "running"]
    print("LIVE_COUNT:", len(live))
    for i in live:
        print("LIVE:", i.get("id"), i.get("label"), i.get("actual_status"),
              i.get("ssh_host"), i.get("ssh_port"), i.get("public_ipaddr"),
              i.get("gpu_name"), str(i.get("dph_total")))
    if cid:
        t = next((x for x in insts if x.get("id") == cid), None)
        if t is None:
            print("TARGET_NOT_FOUND:", cid)
        else:
            for f in ("id", "label", "actual_status", "status_msg", "ssh_host",
                      "ssh_port", "public_ipaddr", "gpu_name", "dph_total",
                      "disk_space", "num_minutes_billed", "fail_reason", "geolocation"):
                print(f"{f}: {t.get(f)}")


if __name__ == "__main__":
    main()
