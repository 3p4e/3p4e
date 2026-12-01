#!/usr/bin/env python3
"""Rent the AZ GPU box on Vast (owner rules: no EU, UK, US or South Korea machines; 96 GB GPU; LTX-2.5 work).
usage: rent.py search | rent <offer_id>   (env: IMAGE, ONSTART; PRICE=<$/h> rents an interruptible offer as a bid)   (VASTAI_API in the environment; never printed)"""
import os, sys, json, urllib.request
H = {"Authorization": "Bearer " + os.environ["VASTAI_API"], "Content-Type": "application/json"}
BAD = {"US","GB","UK","KR","DE","FR","NL","PL","SE","FI","ES","IT","BE","AT","CZ","PT","IE","DK","RO","BG","HU","GR","SK","SI","HR","LT","LV","EE","LU","CY","MT"}
def api(m, path, body=None):
    r = urllib.request.Request("https://console.vast.ai/api/v0/" + path, data=json.dumps(body).encode() if body is not None else None, headers=H, method=m)
    return json.load(urllib.request.urlopen(r, timeout=60))
if sys.argv[1] == "search":
    q = {"gpu_ram": {"gte": 90000}, "num_gpus": {"eq": 1}, "rentable": {"eq": True}, "verified": {"eq": True}, "reliability2": {"gte": 0.97},
         "inet_down": {"gte": 500}, "disk_space": {"gte": 320}, "cuda_max_good": {"gte": 12.8}, "type": "on-demand", "order": [["dph_total", "asc"]], "limit": 100}
    for o in api("POST", "bundles/", q)["offers"]:
        cc = (o.get("geolocation") or "")[-2:]
        if cc in BAD: continue
        print(o["id"], o["gpu_name"], round(o["dph_total"], 2), o.get("geolocation"), int(o.get("inet_down", 0)), round(o.get("reliability2", 0), 3), int(o.get("disk_space", 0)))
else:
    onstart = open(os.path.join(os.path.dirname(__file__), os.environ.get("ONSTART", "onstart_v3.sh"))).read()
    r = api("PUT", f"asks/{sys.argv[2]}/", {"client_id": "me", "image": os.environ.get("IMAGE", "pytorch/pytorch:2.8.0-cuda12.8-cudnn9-devel"), "disk": 330, "runtype": "ssh_direct", "onstart": onstart, **({"price": float(os.environ["PRICE"])} if os.environ.get("PRICE") else {})}); print({k: v for k, v in r.items() if "key" not in k})
