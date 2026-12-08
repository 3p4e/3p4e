#!/usr/bin/env python3
"""Duplicate check before any outreach (README rule 3 + INVENTORY gap #1).

Repo-side (always): checks every company in index.json against
  1. INVENTORY_PITCHED_2026-12-07.md and any other INVENTORY_*.md in this folder
  2. ../outreach/outreach_tracker.csv
Server-side (when run on the outreach machine): also checks the private server list
  3. --server-list recipients.json  (scratchpad email/recipients.json: {key: {to:[...], cc:[...]}})
  4. --sent-log sent.log            (scratchpad email/sent.log: one key per line)

Usage:
  python3 dupcheck.py                                  # repo-side only
  python3 dupcheck.py --server-list /path/recipients.json --sent-log /path/sent.log

Prints one line per company: CLEAN / DUPLICATE (with where). Nothing is written;
no personal data leaves the machine (matches are reported as domain/key only).
"""
import json, re, sys, pathlib

ROOT = pathlib.Path(__file__).resolve().parent

def load_companies():
    idx = json.loads((ROOT / "index.json").read_text())
    out = []
    for r in idx["prospects"] if isinstance(idx, dict) and "prospects" in idx else idx:
        dom = re.sub(r"^https?://(www\.)?", "", r.get("website", "")).split("/")[0]
        out.append((r.get("company", ""), dom, r.get("id", "")))
    return out

def repo_hits(company, dom):
    hits = []
    for inv in ROOT.glob("INVENTORY_*.md"):
        t = inv.read_text(encoding="utf-8").lower()
        if company.lower() in t or (dom and dom.lower() in t):
            hits.append(inv.name)
    tr = ROOT.parent / "outreach" / "outreach_tracker.csv"
    if tr.exists():
        t = tr.read_text(encoding="utf-8").lower()
        if company.lower() in t or (dom and dom.lower() in t):
            hits.append("outreach_tracker.csv")
    return hits

def server_hits(company, dom, server_list, sent_log):
    hits = []
    if server_list:
        try:
            R = json.loads(pathlib.Path(server_list).read_text())
            for k, rc in R.items():
                blob = json.dumps(rc).lower() + k.lower()
                if (dom and dom.lower() in blob) or company.lower() in blob:
                    hits.append(f"recipients.json:{k}")
        except Exception as e:
            hits.append(f"server-list unreadable: {e}")
    if sent_log:
        try:
            t = pathlib.Path(sent_log).read_text().lower()
            if company.lower() in t or (dom and dom.lower() in t):
                hits.append("sent.log")
        except Exception as e:
            hits.append(f"sent-log unreadable: {e}")
    return hits

def main():
    args = sys.argv[1:]
    sl = args[args.index("--server-list") + 1] if "--server-list" in args else None
    lg = args[args.index("--sent-log") + 1] if "--sent-log" in args else None
    companies = load_companies()
    dups = 0
    for company, dom, cid in companies:
        h = repo_hits(company, dom) + (server_hits(company, dom, sl, lg) if (sl or lg) else [])
        if h:
            dups += 1
            print(f"DUPLICATE  {cid:35s} {company:25s} -> {', '.join(h)}")
        else:
            print(f"CLEAN      {cid:35s} {company:25s} ({dom})")
    print(f"\n{len(companies)} companies checked, {dups} duplicate(s). "
          + ("Server list included." if (sl or lg) else "Repo-side only — run with --server-list on the outreach machine before any send."))
    return 1 if dups else 0

if __name__ == "__main__":
    sys.exit(main())
