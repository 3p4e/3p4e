#!/usr/bin/env python3
"""Cron job (every 10 min, server): sends each company's follow-up 7 days after its first email (= 5 working days, same local
morning a week later), via followup.py. Late by up to 2 days is still sent (e.g. after a server restart); older ones are left for a
person to decide. Never before 9 Dec 2026 (owner approval 4 Dec). One run at a time.
    */10 * * * * python3 /opt/bd_work/private/followup/followup_due.py >> /opt/bd_work/private/followup/due.log 2>&1"""
import os, sys, glob, time, fcntl, datetime, subprocess
P = "/opt/bd_work/private"; WAVES = ["sc", "p27", "w2", "w3", "tb", "w4", "p41"]; START = datetime.datetime(2026, 12, 9, tzinfo=datetime.timezone.utc).timestamp()
_l = open(f"{P}/followup/.due.lock", "w")
try: fcntl.flock(_l, fcntl.LOCK_EX | fcntl.LOCK_NB)
except OSError: sys.exit(0)
now = time.time()
if now < START: sys.exit(0)
for w in WAVES:
    W = f"{P}/{w}_send"; sent = {}
    for f in glob.glob(f"{W}/email/sent*.log"):
        for l in open(f):
            p = l.split()
            if len(p) > 3 and p[3] == "OK":
                t = datetime.datetime.fromisoformat(p[0].replace("Z", "+00:00")).timestamp(); sent[p[1]] = min(sent.get(p[1], t), t)
    done = open(f"{W}/email/followup.log").read() if os.path.exists(f"{W}/email/followup.log") else ""
    due = [k for k, t in sorted(sent.items(), key=lambda x: x[1]) if t + 7 * 86400 <= now <= t + 9 * 86400 and f" {k} " not in done]
    if due:
        print(datetime.datetime.utcnow().strftime("%FT%TZ"), w, "due", len(due), flush=True)
        subprocess.run([sys.executable, f"{P}/followup/followup.py", "send", W] + due)
