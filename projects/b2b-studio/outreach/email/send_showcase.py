#!/usr/bin/env python3
"""Send prepared showcase emails from the studio mailbox over SMTP, on the server (owner 2 Dec 2026: "Send all them", at the
recipients' local morning). Reads <draft dir>/email_<key>.{json,html,txt} and the private recipients file; SMTP settings from
/opt/stacks/offer/.env (never printed). Skips keys already in the sent log, waits 35 s between mails, appends
"<UTC time> <key> <to> OK|FAIL <detail>" to the log and saves a copy of each sent mail to INBOX.Sent over IMAP.
  send_showcase.py <draft dir> <recipients.json> <sent.log> key [key ...]"""
import sys, json, time, smtplib, imaplib, ssl, datetime, email.utils
from email.message import EmailMessage
D, RF, LOG, KEYS = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4:]
sys.path.insert(0, "/opt/bd_work/private"); import sentcopy
E = dict(l.strip().split("=", 1) for l in open("/opt/stacks/offer/.env") if "=" in l and not l.startswith("#"))
R = json.load(open(RF)); done = open(LOG).read() if __import__("os").path.exists(LOG) else ""
first = True
for k in KEYS:
    to = R[k]["to"]
    if f" {k} " in done: print("skip (already sent)", k); continue
    if not first: time.sleep(35)
    first = False
    j = json.load(open(f"{D}/email_{k}.json"))
    m = EmailMessage(); m["Subject"] = j["subject"]; m["From"] = email.utils.formataddr(("Blagoj N. | BIG DOGMA", E["SMTP_USER"]))
    m["To"] = ", ".join(to); m["Reply-To"] = E["SMTP_USER"]; m["Date"] = email.utils.formatdate(localtime=False)
    m["Message-ID"] = email.utils.make_msgid(domain="bigdogma.tech")
    m.set_content(open(f"{D}/email_{k}.txt", encoding="utf-8").read())
    m.add_alternative(open(f"{D}/email_{k}.html", encoding="utf-8").read(), subtype="html")
    sentcopy.stash(m, LOG)
    now = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    try:
        with smtplib.SMTP_SSL(E["SMTP_HOST"], int(E.get("SMTP_PORT", 465)), context=ssl.create_default_context(), timeout=60) as s:
            s.login(E["SMTP_USER"], E["SMTP_PASS"]); s.send_message(m)
        line = f"{now} {k} {','.join(to)} OK"
        line += " " + sentcopy.save(m, E, LOG)
    except Exception as ex:
        line = f"{now} {k} {','.join(to)} FAIL {type(ex).__name__}: {str(ex)[:120]}"
    open(LOG, "a").write(line + "\n"); print(line, flush=True)
