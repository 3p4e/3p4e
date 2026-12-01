#!/usr/bin/env python3
"""Send the rebuilt outreach drafts (rebuild_drafts.py output) from the studio mailbox by SMTP, on the Mumbai server.
Owner 2026-11-29: all drafts go out, but not before Monday morning; China first (09:30 Beijing), then everyone else (08:30 Skopje).
Credentials come from the offer service's env file (SMTP_HOST/PORT/USER/PASS/FROM), never from the repo. Nothing private is in here.
  send_drafts.py check <drafts dir> [--wave china|rest|all]            list what would be sent, no network
  send_drafts.py send  <drafts dir> --wave china|rest|all [--keys k1,k2]  sends; 30 s apart; sent log <drafts dir>/sent.log
Each message: HTML + plain text, From "Blagoj N. | BIG DOGMA", Reply-To the mailbox, List-Unsubscribe (mailto), a copy saved to the
mailbox's Sent folder over IMAP (best effort). Keys already in the sent log are skipped; a failed key is logged as FAIL and not retried.
"""
import json, os, sys, time, smtplib, ssl, imaplib, datetime, email.utils
from email.message import EmailMessage
ENV = os.environ.get("SMTP_ENV", "/opt/stacks/offer/.env"); NOT_BEFORE = datetime.datetime(2026, 11, 30, 1, 0, tzinfo=datetime.timezone.utc)
CN = {"China"}
a = sys.argv[1:]; mode, D = a[0], a[1]; opt = lambda k, d=None: a[a.index(k) + 1] if k in a else d
wave = opt("--wave", "all"); only = set(opt("--keys", "").split(",")) - {""}
X = json.load(open(f"{D}/index.json")); LOG = f"{D}/sent.log"
done = {l.split()[1] for l in open(LOG) if l.startswith("SENT ")} if os.path.exists(LOG) else set()
def in_wave(r): return wave == "all" or (wave == "china") == (r.get("country") in CN or r["kind"] in ("led", "foton"))
todo = [r for r in X if in_wave(r) and (not only or r["key"] in only) and r["key"] not in done]
if mode == "check":
    for r in todo: print(r["key"].ljust(28), r["country"][:14].ljust(14), r["lang"], r["to"], ("cc " + ",".join(r["cc"])) if r["cc"] else "", "|", r["subject"][:70])
    print(len(todo), "to send in wave", wave, "|", len(done), "already sent"); sys.exit()
now = datetime.datetime.now(datetime.timezone.utc)
if now < NOT_BEFORE: sys.exit(f"refusing: not before {NOT_BEFORE.isoformat()} (now {now.isoformat(timespec='minutes')})")
E = dict(l.split("=", 1) for l in open(ENV).read().splitlines() if "=" in l and not l.startswith("#"))
USER = E["SMTP_USER"]; FROM = email.utils.formataddr(("Blagoj N. | BIG DOGMA", USER))
def imap_sent(msg):
    try:
        M = imaplib.IMAP4_SSL(E["SMTP_HOST"].replace("smtp.", "imap."), 993); M.login(USER, E["SMTP_PASS"])
        box = next((l.decode().split(' "/" ')[-1].strip('"') for l in M.list()[1] if b"\\Sent" in l), "INBOX.Sent")
        M.append(f'"{box}"', "\\Seen", imaplib.Time2Internaldate(time.time()), msg.as_bytes()); M.logout(); return "sent-folder ok"
    except Exception as e: return f"sent-folder copy failed: {type(e).__name__}"
S = smtplib.SMTP_SSL(E["SMTP_HOST"], int(E.get("SMTP_PORT", 465)), context=ssl.create_default_context(), timeout=60); S.login(USER, E["SMTP_PASS"])
for i, r in enumerate(todo):
    k = r["key"]
    m = EmailMessage(); m["From"] = FROM; m["To"] = r["to"]
    if r["cc"]: m["Cc"] = ", ".join(r["cc"])
    m["Subject"] = r["subject"]; m["Reply-To"] = USER; m["Date"] = email.utils.formatdate(localtime=False)
    m["Message-ID"] = email.utils.make_msgid(domain=USER.split("@")[1]); m["List-Unsubscribe"] = f"<mailto:{USER}?subject=unsubscribe>"
    txt = open(f"{D}/{k}.txt", encoding="utf-8").read().split("\n", 2)[-1]   # line 1 of the .txt is the subject
    m.set_content(txt); m.add_alternative(open(f"{D}/{k}.html", encoding="utf-8").read(), subtype="html")
    try:
        try: S.noop()
        except Exception: S = smtplib.SMTP_SSL(E["SMTP_HOST"], int(E.get("SMTP_PORT", 465)), context=ssl.create_default_context(), timeout=60); S.login(USER, E["SMTP_PASS"])
        S.send_message(m); note = imap_sent(m); st = "SENT"
    except Exception as e: st, note = "FAIL", f"{type(e).__name__} {str(e)[:120]}"
    line = f"{st} {k} {datetime.datetime.now(datetime.timezone.utc).isoformat(timespec='seconds')} to={r['to']} cc={','.join(r['cc'])} {note}"
    open(LOG, "a").write(line + "\n"); print(line, flush=True)
    if i < len(todo) - 1: time.sleep(30)
S.quit(); print("done", len(todo))
