#!/usr/bin/env python3
"""Send a finished .eml (built by build_email.py) through the studio mailbox. DRY RUN unless --send is given.
NEVER run with --send without the owner's explicit approval of this exact message (standing rule: no emails without owner approval).
  send_eml.py <email.eml>            show who it would go to, size, parts (no network)
  send_eml.py --check                log in to the SMTP server and quit, no message sent (tests the credentials)
  send_eml.py <email.eml> --draft    save it in INBOX.Drafts over IMAP (nothing is sent)
  send_eml.py <email.eml> --send     send it, then file a copy in INBOX.Sent over IMAP
Credentials come from the environment (BD_EMAIL_USER, BD_EMAIL_PASS), are never printed. Hostinger: SMTP 465 SSL, IMAP 993 SSL."""
import email, email.policy, email.utils, imaplib, os, smtplib, sys, time

HOST_SMTP, HOST_IMAP = "smtp.hostinger.com", "imap.hostinger.com"

def creds():
    u, p = os.environ.get("BD_EMAIL_USER"), os.environ.get("BD_EMAIL_PASS")
    if not (u and p): sys.exit("BD_EMAIL_USER / BD_EMAIL_PASS are not set in this environment")
    return u, p

def main():
    a = sys.argv[1:]
    if "--check" in a:
        u, p = creds()
        with smtplib.SMTP_SSL(HOST_SMTP, 465, timeout=30) as s: s.login(u, p)
        print("SMTP login OK (no message sent)"); return
    if not a: sys.exit(__doc__)
    raw = open(a[0], "rb").read(); m = email.message_from_bytes(raw, policy=email.policy.default)
    rcpt = [x[1] for x in email.utils.getaddresses([m["To"] or "", m["Cc"] or "", m["Bcc"] or ""])]
    kinds = [p.get_content_type() for p in m.walk() if not p.is_multipart()]
    print(f"From: {m['From']}\nTo: {m['To']}\nCc: {m['Cc']}\nSubject: {m['Subject']}\nSize: {len(raw) / 1e6:.1f} MB; parts: {len(kinds)} ({', '.join(sorted(set(kinds)))})")
    if "--draft" in a:
        u, p = creds()
        with imaplib.IMAP4_SSL(HOST_IMAP, 993) as im:
            im.login(u, p); im.append("INBOX.Drafts", "\\Draft", imaplib.Time2Internaldate(time.time()), raw)
        print("saved in INBOX.Drafts; nothing sent"); return
    if "--send" not in a:
        print("DRY RUN: nothing sent. Add --send only after the owner approved this exact message."); return
    u, p = creds()
    with smtplib.SMTP_SSL(HOST_SMTP, 465, timeout=60) as s:
        s.login(u, p); s.send_message(m, from_addr=u, to_addrs=rcpt)
    print("sent to", ", ".join(rcpt))
    try:
        with imaplib.IMAP4_SSL(HOST_IMAP, 993) as im:
            im.login(u, p); im.append("INBOX.Sent", "\\Seen", imaplib.Time2Internaldate(time.time()), raw); print("copy filed in INBOX.Sent")
    except Exception as e:
        print("sent, but could not file the copy in Sent:", type(e).__name__)

if __name__ == "__main__":
    main()
