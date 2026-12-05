#!/usr/bin/env python3
"""Cron (every 30 min): every stashed sent mail (sent_eml/<folder>/*.eml) must be in INBOX.Sent; missing ones are appended with their
original date. Appends one line per repair to reconcile.log. Silent when nothing is missing."""
import sys, os, glob, time, email, email.utils, datetime
sys.path.insert(0, "/opt/bd_work/private")
import sentcopy
E = dict(l.strip().split("=", 1) for l in open("/opt/stacks/offer/.env") if "=" in l and not l.startswith("#"))
files = sorted(glob.glob(sentcopy.EMLROOT + "/*/*.eml"))
if not files: sys.exit(0)
im = sentcopy.connect(E); fixed = bad = 0
for f in files:
    raw = open(f, "rb").read(); m = email.message_from_bytes(raw); mid = m["Message-ID"]
    if not mid or sentcopy.has(im, mid): continue
    try:
        when = email.utils.parsedate_to_datetime(m["Date"]).timestamp()
        ok = sentcopy.append(im, raw, mid, when); fixed += ok; bad += (not ok)
        line = "%s %s %s" % (datetime.datetime.utcnow().strftime("%FT%TZ"), os.path.basename(f), "repaired" if ok else "STILL MISSING")
    except Exception as ex: bad += 1; line = "%s %s ERROR %s" % (datetime.datetime.utcnow().strftime("%FT%TZ"), os.path.basename(f), type(ex).__name__)
    open(sentcopy.EMLROOT + "/reconcile.log", "a").write(line + "\n")
try: im.logout()
except Exception: pass
