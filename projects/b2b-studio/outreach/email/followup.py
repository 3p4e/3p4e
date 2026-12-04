#!/usr/bin/env python3
"""Follow-up emails (owner 4 Dec 2026: "Approve follow-up templates"), run on the server, one per company, 5 working days after the
first email. Plain short text in the language of the first email, sent as a reply in the same thread (Re: subject, In-Reply-To the
first email's Message-ID found in INBOX.Sent), with the first email's own signature, AI Act line and opt-out line.
Skipped automatically: anyone who replied for real (any message from their domain that is not an automatic answer), opted out
(optout.txt), bounced (a delivery report naming their address) or is in the manual exclude list.
  followup.py plan  <wave dir> [key ...]        prints what would be sent (no mail)
  followup.py send  <wave dir> [key ...]        sends, 35 s apart, log <wave dir>/email/followup.log (skips logged keys)
Private data (addresses, logs) stays in /opt/bd_work/private. Shares the studio-wide SMTP lock with send_showcase.py."""
import sys, os, re, json, glob, time, ssl, smtplib, imaplib, email, email.utils, fcntl, datetime
from email.message import EmailMessage
from email.header import decode_header, make_header
P = "/opt/bd_work/private"; FU = f"{P}/followup"
E = dict(l.strip().split("=", 1) for l in open("/opt/stacks/offer/.env") if "=" in l and not l.startswith("#"))
T = json.load(open(f"{FU}/followup_templates.json", encoding="utf-8"))
sys.path.insert(0, P); from ai_line import AI
AUTO = re.compile(r"automatic|auto[- ]?reply|automatsk|samodejn|out of office|\booo\b|abwesen|received|zaprimljen|primljen|ticket|request|registered email|"
                  r"potvrda o prijemu|we have received|well received|no-?reply|noreply|do-not-reply", re.I)
BOUNCE = re.compile(r"mailer-daemon|postmaster|undeliver|delivery status|returned to sender|delivery failure", re.I)

def dom(a): return a.split("@")[-1].lower().strip(">")

def inbox_state():
    """(domains that replied for real, set of bounced addresses) from the studio INBOX."""
    replied, bounced = set(), set()
    M = imaplib.IMAP4_SSL(E["SMTP_HOST"].replace("smtp.", "imap."), 993, timeout=60); M.login(E["SMTP_USER"], E["SMTP_PASS"]); M.select("INBOX", readonly=True)
    for i in (M.search(None, "ALL")[1][0] or b"").split():
        msg = email.message_from_bytes(M.fetch(i, "(BODY.PEEK[])")[1][0][1])
        frm = str(make_header(decode_header(msg.get("From", "")))); sub = str(make_header(decode_header(msg.get("Subject", ""))))
        addr = email.utils.parseaddr(frm)[1].lower()
        if BOUNCE.search(frm + " " + sub):
            body = msg.as_string()
            for a in re.findall(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+", body): bounced.add(a.lower())
        elif addr and dom(addr) != "bigdogma.tech" and not AUTO.search(frm + " " + sub): replied.add(dom(addr))
    sent_ids = {}
    M.select("INBOX.Sent", readonly=True)
    for i in (M.search(None, "ALL")[1][0] or b"").split():
        h = email.message_from_bytes(M.fetch(i, "(BODY.PEEK[HEADER.FIELDS (TO MESSAGE-ID SUBJECT)])")[1][0][1])
        for a in email.utils.getaddresses([h.get("To", "")]): sent_ids.setdefault(a[1].lower(), (h.get("Message-ID", "").strip(), str(make_header(decode_header(h.get("Subject", ""))))))
    M.logout(); return replied, bounced, sent_ids

def optouts():
    o = set()
    for f in (f"{P}/optout.txt", f"{FU}/exclude.txt"):
        if os.path.exists(f):
            for l in open(f, encoding="utf-8"):
                if l.strip() and not l.startswith("#"): o.add(l.split()[0].lower())
    return o

def lang_of(meta, to):
    l = meta.get("lang", "en")
    if l == "sr" and dom(to).endswith((".me", ".ba")): l = "sr_ij"
    return l if l in T else "en"

def compose(W, k, to, meta, msgid, subj0):
    txt = open(f"{W}/email_new/email_{k}.txt", encoding="utf-8").read().rstrip("\n").split("\n")
    link = next((m.group(0) for line in txt for m in [re.search(r"https://pitch\.bigdogma\.tech/[\w-]+/", line)] if m), "")
    i = next(n for n, line in enumerate(txt) if line.strip() == "Blagoj N.")     # signature starts at the closing line before the name
    foot = txt[i:]; l = lang_of(meta, to); t = T[l]
    if AI[l if l in AI else "en"] not in "\n".join(foot):                        # first emails sent before 3 Dec evening lack the AI Act line
        foot = foot[:-1] + [AI[l if l in AI else "en"]] + foot[-1:]
    body = "\n".join([t["greeting"], "", t["p1"].format(n=meta.get("name", ""), link=link), "", t["p2"], "", t["closing"]] + foot) + "\n"
    return t["subj"].format(subj=subj0 or meta.get("subject", "")), body, link

def main():
    mode, W, keys = sys.argv[1], sys.argv[2].rstrip("/"), sys.argv[3:]
    R = {}
    for f in glob.glob(f"{W}/email/recipients*.json"): R.update(json.load(open(f)))
    sent = {}
    for f in glob.glob(f"{W}/email/sent*.log"):
        for l in open(f):
            p = l.split()
            if len(p) > 3 and p[3] == "OK": sent[p[1]] = p[0]
    keys = keys or sorted(sent)
    LOG = f"{W}/email/followup.log"
    if mode == "send": _l = open(f"{P}/.smtp.lock", "w"); fcntl.flock(_l, fcntl.LOCK_EX)
    replied, bounced, ids = inbox_state(); opt = optouts(); first = True
    for k in keys:
        if k not in sent or k not in R: print("skip (no first email)", k); continue
        to = R[k]["to"][0].lower(); meta = json.load(open(f"{W}/email_new/email_{k}.json", encoding="utf-8"))
        why = ("replied" if dom(to) in replied else "opted out" if (dom(to) in opt or to in opt or k in opt or any(dom(to).endswith("." + o) for o in opt))
               else "bounced" if to in bounced else "")
        done = open(LOG).read() if os.path.exists(LOG) else ""
        if f" {k} " in done: print("skip (follow-up already sent)", k); continue
        if why: print("skip", k, why); open(LOG, "a").write(f"{datetime.datetime.utcnow():%Y-%m-%dT%H:%M:%SZ} {k} {to} SKIP {why}\n") if mode == "send" else None; continue
        msgid, subj0 = ids.get(to, ("", ""))
        subj, body, link = compose(W, k, to, meta, msgid, subj0 or meta.get("subject"))
        if mode == "plan": print(f"--- {k} <{to}> thread={'yes' if msgid else 'NO'}\nSubject: {subj}\n{body}"); continue
        if not first: time.sleep(35)
        first = False
        m = EmailMessage(); m["Subject"] = subj; m["From"] = email.utils.formataddr(("Blagoj N. | BIG DOGMA", E["SMTP_USER"]))
        m["To"] = to; m["Reply-To"] = E["SMTP_USER"]; m["Date"] = email.utils.formatdate(localtime=False); m["Message-ID"] = email.utils.make_msgid(domain="bigdogma.tech")
        if msgid: m["In-Reply-To"] = msgid; m["References"] = msgid
        m.set_content(body)
        now = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        try:
            with smtplib.SMTP_SSL(E["SMTP_HOST"], int(E.get("SMTP_PORT", 465)), context=ssl.create_default_context(), timeout=60) as s:
                s.login(E["SMTP_USER"], E["SMTP_PASS"]); s.send_message(m)
            line = f"{now} {k} {to} OK"
            try:
                with imaplib.IMAP4_SSL(E["SMTP_HOST"].replace("smtp.", "imap."), 993) as im:
                    im.login(E["SMTP_USER"], E["SMTP_PASS"]); im.append("INBOX.Sent", "\\Seen", imaplib.Time2Internaldate(time.time()), m.as_bytes())
            except Exception as ex: line += f" (no Sent copy: {type(ex).__name__})"
        except Exception as ex: line = f"{now} {k} {to} FAIL {type(ex).__name__}: {str(ex)[:120]}"
        open(LOG, "a").write(line + "\n"); print(line, flush=True)

if __name__ == "__main__": main()
