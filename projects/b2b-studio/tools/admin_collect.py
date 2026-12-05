#!/usr/bin/env python3
"""Studio dashboard collector (owner 2026-12-04). Runs on the Mumbai host from cron every 15 min, as root:
    */15 * * * * python3 /opt/bd_work/admin/admin_collect.py >> /opt/bd_work/admin/collect.log 2>&1
Writes /opt/stacks/offer/data/admin/snapshot.json, which the offer service serves ONLY to admin accounts (GET /api/offer/admin/dashboard).
Sources (all on the host, nothing leaves it):
  - pitch pages: /opt/stacks/ai-studio-pitch/site/<token>/index.html (title, language, films, build time)
  - outreach: /opt/bd_work/private/<wave>_send/ (recipients, sent logs, plans, drafts -> page token), leads_*.py (country, sector), optout.txt
  - traffic: `docker logs` of the pitch and site nginx containers, read incrementally. IPs are never stored: visitors are counted as
    salted hashes, countries come from the offline DB-IP file. Bots, scanners and our own checks are filtered out.
  - inbox: IMAP counts and the latest subjects (studio mailbox, credentials from /opt/stacks/offer/.env)
  - server: disk, memory, load, containers
No addresses of recipients go into the snapshot: only company names, countries, sectors and statuses."""
import os, re, sys, json, time, glob, gzip, runpy, hashlib, secrets, shutil, imaplib, email, subprocess, datetime, collections
from email.header import decode_header, make_header

PITCH = "/opt/stacks/ai-studio-pitch/site"; SITE = "/opt/stacks/bigdogma-site/site"; PRIV = "/opt/bd_work/private"
OUT = "/opt/stacks/offer/data/admin"; WORK = "/opt/bd_work/admin"; AGG = f"{WORK}/agg.json"
ENVF = "/opt/stacks/offer/.env"; GEO_CSV = "/opt/stacks/offer/data/dbip-country-lite.csv.gz"
WAVES = {"sc": "Showcase (2 Dec)", "p27": "First 27 (3 Dec)", "w2": "Wave 2 (3 Dec)", "w3": "Wave 3 (4 Dec)", "tb": "Tier B (7 Dec)", "w4": "Wave 4", "p41": "Dongfeng, branded, held (5 Dec)"}
BOT = re.compile(r"bot|crawl|spider|slurp|preview|headless|python|curl|wget|go-http|java/|okhttp|scrapy|httpclient|libwww|facebookexternalhit|whatsapp|telegram|"
                 r"slack|discord|linkedin|monitor|uptime|feed|zgrab|masscan|nmap|censys|expanse|l9explore|ahrefs|semrush|dataprovider|getdomaindata|bd-check|"
                 r"playwright|lighthouse|pingdom|statuscake|cloudflare|nuclei|sqlmap|nikto|wpscan", re.I)
LINE = re.compile(r'^(\S+) \S+ \S+ \[([^\]]+)\] "(\S+) (\S+) [^"]*" (\d{3}) (\d+|-) "([^"]*)" "([^"]*)"')
TOK = r"[A-Za-z0-9_-]{8,}"
sys.path.insert(0, "/opt/stacks/offer/app"); os.environ.setdefault("GEO_CSV", GEO_CSV)
try: import geo
except Exception: geo = None

def jload(p, d):
    try: return json.load(open(p, encoding="utf-8"))
    except Exception: return d

def env():
    e = {}
    for l in open(ENVF, encoding="utf-8") if os.path.exists(ENVF) else []:
        if "=" in l and not l.startswith("#"): k, v = l.rstrip("\n").split("=", 1); e[k.strip()] = v.strip().strip('"')
    return e

# ------------------------------------------------------------------ traffic (incremental)
def logs(container, since):
    r = subprocess.run(["docker", "logs", "--since", since, container], capture_output=True, text=True, errors="replace", timeout=300)
    return (r.stdout + r.stderr).splitlines()

def tstamp(s):
    try: return datetime.datetime.strptime(s, "%d/%b/%Y:%H:%M:%S %z").timestamp()
    except ValueError: return 0

def traffic(A):
    salt = A.setdefault("salt", secrets.token_hex(16)); selfips = set()
    for l in open(f"{WORK}/self_ips.txt") if os.path.exists(f"{WORK}/self_ips.txt") else []:
        if l.strip() and " " not in l.strip(): selfips.add(l.strip())
    pre = tuple(x for x in selfips if x.endswith((".", ":")))      # "160.79.106." = a whole range of our own checkers
    mine = lambda ip: ip in selfips or (pre and ip.startswith(pre))
    vh = lambda ip, day: hashlib.sha256((salt + ip + day).encode()).hexdigest()[:10]
    cc = lambda ip: (geo.country(ip) if geo else "") or "??"
    now = time.time(); first = "720h" if not A.get("cursor") else datetime.datetime.utcfromtimestamp(A["cursor"] - 60).strftime("%Y-%m-%dT%H:%M:%SZ")
    seen = A.setdefault("seen", {})          # last processed timestamp per container (logs overlap by 60 s)
    prev = dict(seen)                        # lines up to the previous run's last timestamp were counted already
    # pitch pages
    P = A.setdefault("pitch", {})
    for l in logs("ai-studio-pitch", first):
        m = LINE.match(l)
        if not m: continue
        ip, ts, meth, path, st, _, ref, ua = m.groups(); t = tstamp(ts)
        if t <= prev.get("pitch", 0): continue
        seen["pitch"] = max(seen.get("pitch", 0), t)
        if meth not in ("GET", "HEAD") or mine(ip): continue
        mt = re.match(rf"^/({TOK})/(.*)$", path.split("?")[0])
        if not mt: continue
        tok, rest = mt.groups(); st = int(st); day = time.strftime("%Y-%m-%d", time.gmtime(t)); d = P.setdefault(tok, {})
        pd = A.setdefault("pdays", {}).setdefault(day, {"views": 0, "opens": 0, "plays": 0})
        if rest.startswith("email/") and st in (200, 206, 304):                   # e-mail images: the message was opened (approx.)
            if re.search(r"curl|python|headless|bd-check|playwright", ua, re.I): continue
            k = vh(ip, day)
            if k not in d.setdefault("ok", []): d["ok"].append(k); d.setdefault("okt", []).append(round(t)); pd["opens"] += 1
            continue
        if BOT.search(ua) or ua in ("", "-", "Mozilla/5.0") or st not in (200, 206, 304): continue
        k = vh(ip, day)
        if rest in ("", "index.html"):
            d["views"] = d.get("views", 0) + 1; pd["views"] += 1; d["first"] = d.get("first") or t; d["last"] = max(d.get("last", 0), t)
            if k not in d.setdefault("uv", []): d["uv"].append(k); d.setdefault("uvt", []).append([round(t), cc(ip)])
        elif rest.endswith(".mp4") or ".m3u8" in rest:
            pk = k + rest.split("/")[0][:24]
            if pk not in d.setdefault("pv", []): d["pv"].append(pk); d["plays"] = d.get("plays", 0) + 1; pd["plays"] += 1
        elif rest.endswith("offer.pdf"): d["pdf"] = d.get("pdf", 0) + 1
    # public site
    S = A.setdefault("site", {}); days = S.setdefault("days", {}); pages = S.setdefault("pages", {}); refs = S.setdefault("refs", {})
    ccs = S.setdefault("cc", {}); films = S.setdefault("films", {}); fv = S.setdefault("fv", {})
    for l in logs("bigdogma-site", first):
        m = LINE.match(l)
        if not m: continue
        ip, ts, meth, path, st, _, ref, ua = m.groups(); t = tstamp(ts)
        if t <= prev.get("site", 0) or mine(ip): continue
        seen["site"] = max(seen.get("site", 0), t); st = int(st); day = time.strftime("%Y-%m-%d", time.gmtime(t)); p = path.split("?")[0]
        D = days.setdefault(day, {"pv": 0, "uv": [], "bots": 0, "probes": 0, "plays": 0})
        if p.startswith("/h3"): continue                                           # never reported
        if BOT.search(ua) or ua in ("", "-"): D["bots"] += 1; continue
        if st == 404: D["probes"] += 1; continue
        mf = re.match(r"^/films/hls/([\w-]+)/.*\.m3u8$", p)
        if mf and st in (200, 304):
            k = vh(ip, day) + mf.group(1)
            if k not in fv.setdefault(day, []): fv[day].append(k); films[mf.group(1)] = films.get(mf.group(1), 0) + 1; D["plays"] += 1
            continue
        if meth != "GET" or st not in (200, 304) or not (p == "/" or p.endswith(".html") or "." not in p.rsplit("/", 1)[-1]): continue
        D["pv"] += 1; pages[p] = pages.get(p, 0) + 1; k = vh(ip, day)
        if k not in D["uv"]: D["uv"].append(k); c = cc(ip); ccs[c] = ccs.get(c, 0) + 1
        h = re.match(r"https?://([^/]+)", ref or "")
        if h and not h.group(1).endswith("bigdogma.tech"): refs[h.group(1)] = refs.get(h.group(1), 0) + 1
    for k in list(days)[:-60]: days.pop(k, None)                                  # keep 60 days
    for k in list(fv)[:-3]: fv.pop(k, None)
    A["cursor"] = now

# ------------------------------------------------------------------ outreach + pitch pages
def leads():
    L = {}
    for f in glob.glob(f"{PRIV}/**/leads_*.py", recursive=True) + glob.glob(f"{PRIV}/leads_*.py"):
        try: d = runpy.run_path(f).get("L") or {}
        except Exception: continue
        for k, r in d.items():
            if isinstance(r, (tuple, list)) and len(r) >= 7: L[k] = dict(name=r[0], cc=r[1], sector=r[6])
    return L

def pages(L):
    out = {}
    for d in glob.glob(f"{PITCH}/*/index.html"):
        tok = d.split("/")[-2]
        if not re.fullmatch(TOK, tok): continue
        h = open(d, encoding="utf-8", errors="replace").read(4000)
        t = re.search(r"<title>(.*?)</title>", h, re.S); lang = re.search(r'<html lang="(\w+)', h)
        name = re.sub(r"^BIG DOGMA\s*[×x·|-]\s*", "", (t.group(1) if t else tok)).strip()
        out[tok] = dict(tok=tok, name=name, lang=lang.group(1) if lang else "", built=os.path.getmtime(d),
                        films=len(glob.glob(f"{PITCH}/{tok}/*_film.mp4")) or len(glob.glob(f"{PITCH}/{tok}/*.mp4")))
    return out

def outreach(P, L):
    optout = {l.strip().lower() for l in open(f"{PRIV}/optout.txt")} if os.path.exists(f"{PRIV}/optout.txt") else set()
    waves = []; now = time.time()
    for w in WAVES:
        dd = f"{PRIV}/{w}_send"
        if not os.path.isdir(dd): continue
        rec = {}
        for f in glob.glob(f"{dd}/email/recipients*.json"): rec.update(jload(f, {}))
        sent = {}
        for f in glob.glob(f"{dd}/email/sent*.log"):
            for l in open(f, encoding="utf-8", errors="replace"):
                p = l.split()
                if len(p) >= 4:
                    try: t = datetime.datetime.fromisoformat(p[0].replace("Z", "+00:00")).timestamp()
                    except ValueError: continue
                    v = (p[3] == "OK", t); sent[p[1]] = max(sent.get(p[1], v), v)   # an OK beats a FAIL, then the latest
        plan = {}
        for f in glob.glob(f"{dd}/*plan*.txt"):
            for l in open(f):
                p = l.split()
                if len(p) >= 3 and p[0].isdigit():
                    for k in p[2:]: plan[k] = int(p[0])
        W = dict(id=w, name=WAVES[w], recipients=len(rec), sent=0, failed=0, scheduled=0, next=None, first=None, last=None, opened=0, viewed=0)
        for k, r in rec.items():
            dr = f"{dd}/email_new/email_{k}"; meta = jload(dr + ".json", {})
            tok = None
            try: m = re.search(rf"pitch\.bigdogma\.tech/({TOK})/", open(dr + ".html", encoding="utf-8", errors="replace").read()); tok = m.group(1) if m else None
            except Exception: pass
            dom = (r.get("to") or [""])[0].split("@")[-1].lower()
            s = sent.get(k); s = (s[1], s[0]) if s else None; st = "sent" if s and s[1] else "failed" if s else "scheduled" if k in plan else "not sent"
            if any(dom == o or dom.endswith("." + o) or o == (r.get("to") or [""])[0].lower() for o in optout): st = "opted out" if s and s[1] else st
            if st in ("sent", "opted out"): W["sent"] += 1; W["first"] = min(W["first"] or s[0], s[0]); W["last"] = max(W["last"] or 0, s[0])
            elif st == "failed": W["failed"] += 1
            elif st == "scheduled":
                W["scheduled"] += 1; W["next"] = min(W["next"] or plan[k], plan[k]) if plan[k] > now else W["next"]
            ld = L.get(k, {})
            if tok:
                pg = P.setdefault(tok, dict(tok=tok, name=meta.get("name") or ld.get("name") or k, lang=meta.get("lang", ""), built=0, films=0))
                pg.update(key=k, wave=w, status=st, sent_at=s[0] if s and s[1] else None, scheduled_at=plan.get(k) if st == "scheduled" else None,
                          cc=ld.get("cc", pg.get("cc", "")), sector=ld.get("sector", pg.get("sector", "")), subject=meta.get("subject", ""))
                if meta.get("name"): pg["name"] = meta["name"]
        waves.append(W)
    return waves

def inbox(E):
    host = E.get("IMAP_HOST", "imap.hostinger.com"); out = dict(ok=False)
    if not (E.get("SMTP_USER") and E.get("SMTP_PASS")): return out
    try:
        M = imaplib.IMAP4_SSL(host, 993, timeout=30); M.login(E["SMTP_USER"], E["SMTP_PASS"]); M.select("INBOX", readonly=True)
        n = len((M.search(None, "ALL")[1][0] or b"").split()); un = len((M.search(None, "UNSEEN")[1][0] or b"").split())
        ids = (M.search(None, "ALL")[1][0] or b"").split()[-20:]; msgs = []; kinds = collections.Counter()
        for i in ids:
            h = email.message_from_bytes(M.fetch(i, "(BODY.PEEK[HEADER.FIELDS (FROM SUBJECT DATE)])")[1][0][1])
            sub = str(make_header(decode_header(h.get("Subject", "")))); frm = str(make_header(decode_header(h.get("From", ""))))
            s = (sub + " " + frm).lower()
            k = ("bounce" if re.search(r"mailer-daemon|undeliver|delivery status|returned", s) else
                 "opt-out" if re.search(r"no, thank|unsubscribe|remove me", s) else
                 "automatic" if re.search(r"automatic|auto[- ]?reply|out of office|\booo\b|received|ticket|request|registered email|abwesen", s) else "reply")
            kinds[k] += 1
            try: dt = email.utils.parsedate_to_datetime(h.get("Date")).timestamp()
            except Exception: dt = 0
            dom = re.search(r"@([\w.-]+)", frm); msgs.append(dict(ts=dt, frm=re.sub(r"\s*<.*?>", "", frm)[:60] or (dom.group(1) if dom else ""), dom=dom.group(1) if dom else "", sub=sub[:110], kind=k))
        M.logout(); out = dict(ok=True, total=n, unseen=un, recent=msgs[::-1], kinds=dict(kinds))
    except Exception as e: out["err"] = type(e).__name__
    return out

def server():
    du = shutil.disk_usage("/"); mem = {}
    for l in open("/proc/meminfo"):
        k, v = l.split(":"); mem[k] = int(v.split()[0]) * 1024
    r = subprocess.run(["docker", "ps", "-a", "--format", "{{.Names}}\t{{.Status}}"], capture_output=True, text=True, timeout=60).stdout.split("\n")
    up = float(open("/proc/uptime").read().split()[0])
    return dict(disk_total=du.total, disk_used=du.used, mem_total=mem.get("MemTotal", 0), mem_avail=mem.get("MemAvailable", 0),
                load=os.getloadavg(), uptime=up, containers=[dict(zip(("name", "status"), x.split("\t"))) for x in r if x and not x.startswith("omniroute")])

def main():
    os.makedirs(WORK, exist_ok=True); os.makedirs(OUT, exist_ok=True)
    A = jload(AGG, {}); t0 = time.time(); A.setdefault("first_cursor", t0)
    traffic(A); json.dump(A, open(AGG + ".tmp", "w")); os.replace(AGG + ".tmp", AGG); os.chmod(AGG, 0o600)
    L = leads(); P = pages(L); W = outreach(P, L)
    for tok, p in P.items():
        a = A.get("pitch", {}).get(tok, {}); sa = p.get("sent_at")
        # before the e-mail went out, visits and image loads are ours (previews, link checks); in the first 5 minutes after it they are
        # mostly the recipient's mail-security scanner following the link, so a visit counts only from sent + 5 min
        vis = [x for x in a.get("uvt", []) if sa and x[0] > sa + 300]; opn = [x for x in a.get("okt", []) if sa and x > sa]
        vc = collections.Counter(x[1] for x in vis)
        p.update(views=a.get("views", 0) if vis else 0, visitors=len(vis), previews=len(a.get("uvt", [])) - len(vis), plays=a.get("plays", 0) if vis else 0, pdf=a.get("pdf", 0) if vis else 0,
                 opens=len(opn), last_view=max([x[0] for x in vis], default=None), last_open=max(opn, default=None), viewer_cc=dict(vc))
        p.setdefault("status", "not emailed"); p.setdefault("wave", "")
    for w in W:
        ps = [p for p in P.values() if p.get("wave") == w["id"]]
        w["opened"] = sum(1 for p in ps if p["opens"]); w["viewed"] = sum(1 for p in ps if p["visitors"])
    S = A.get("site", {}); days = S.get("days", {})
    daily = [dict(day=d, pv=v["pv"], uv=len(v["uv"]), bots=v["bots"], probes=v["probes"], plays=v.get("plays", 0)) for d, v in sorted(days.items())[-30:]]
    top = lambda d, n: sorted(d.items(), key=lambda x: -x[1])[:n]
    snap = dict(generated=time.time(), took=round(time.time() - t0, 1), waves=W, pages=sorted(P.values(), key=lambda p: -(p.get("sent_at") or p.get("built") or 0)),
                site=dict(daily=daily, pages=top(S.get("pages", {}), 15), refs=top(S.get("refs", {}), 15), countries=top(S.get("cc", {}), 20), films=top(S.get("films", {}), 15),
                          films_total=len(glob.glob(f"{SITE}/films/*.mp4")), hunt_total=len(glob.glob(f"{SITE}/films/hunt/*.mp4"))),
                inbox=inbox(env()), server=server(), tracked_since=A.get("first_cursor"),
                pitch_daily=[dict(day=d, **v) for d, v in sorted(A.get("pdays", {}).items())[-30:]])
    json.dump(snap, open(f"{OUT}/snapshot.tmp", "w", encoding="utf-8"), ensure_ascii=False); os.replace(f"{OUT}/snapshot.tmp", f"{OUT}/snapshot.json")
    st = os.stat(os.path.dirname(OUT)); os.chown(OUT, st.st_uid, st.st_gid); os.chown(f"{OUT}/snapshot.json", st.st_uid, st.st_gid)   # readable by the service user only
    os.chmod(OUT, 0o750); os.chmod(f"{OUT}/snapshot.json", 0o640)
    print(time.strftime("%FT%TZ", time.gmtime()), "pages", len(P), "waves", len(W), "took", snap["took"], flush=True)

if __name__ == "__main__": main()
