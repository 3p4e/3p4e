"""Guaranteed copy in INBOX.Sent for every mail the studio sends over SMTP (5 Dec 2026, owner: "not all sent emails list on the
inbox: fix that in the future"). Used by send_showcase.py / send_p41.py / followup.py:
  stash(m, log)   before sending: keeps the exact message as <sent_eml>/<send folder>/<Message-ID>.eml
  save(m, E, log) after sending: appends to INBOX.Sent unless a message with that Message-ID is already there, then VERIFIES it is
                  there (4 tries with a growing pause); returns "sentcopy=ok" or "sentcopy=MISSING(<reason>)" for the log line
  reconcile.py    every 30 min (cron): appends from the stashed .eml any message whose copy is missing, and logs it."""
import imaplib, time, os, re
EMLROOT = "/opt/bd_work/private/sent_eml"
def _dir(log):
    d = os.path.join(EMLROOT, os.path.basename(os.path.dirname(os.path.dirname(os.path.abspath(log))))); os.makedirs(d, exist_ok=True); return d
def stash(m, log):
    try: open(os.path.join(_dir(log), re.sub(r"[^A-Za-z0-9_.-]", "_", str(m["Message-ID"])) + ".eml"), "wb").write(m.as_bytes())
    except Exception: pass
def connect(E):
    im = imaplib.IMAP4_SSL(E["SMTP_HOST"].replace("smtp.", "imap."), 993, timeout=60); im.login(E["SMTP_USER"], E["SMTP_PASS"]); return im
def has(im, mid):
    im.select("INBOX.Sent", readonly=True); typ, d = im.search(None, "HEADER", "Message-ID", '"%s"' % str(mid).strip())
    return bool(d and d[0] and d[0].split())
def append(im, raw, mid, when=None):
    if has(im, mid): return True
    im.append("INBOX.Sent", "\\Seen", imaplib.Time2Internaldate(when or time.time()), raw); return has(im, mid)
def save(m, E, log):
    last = ""
    for a in range(4):
        try:
            im = connect(E)
            try:
                if append(im, m.as_bytes(), m["Message-ID"]): return "sentcopy=ok"
            finally:
                try: im.logout()
                except Exception: pass
        except Exception as ex: last = type(ex).__name__
        time.sleep(4 * (a + 1))
    return "sentcopy=MISSING(%s)" % (last or "not found after append")
