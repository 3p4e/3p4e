# BIG DOGMA offer service (pitch pages' configurator -> numbered offer PDF). Python stdlib + reportlab.
#   POST /api/offer                       {lang, page, sel:{pkg, units, opts, tags, brief, quote_only}, client:{company,name,email,country,address,vat,phone,notes}, hp}
#                                          -> {number, pdf_url, total}; the price is recomputed here from catalog.json (client totals are ignored)
#   GET  /api/offer/<number>.pdf?k=<key>   the stored PDF (unguessable key)
#   GET  /api/offer/catalog/<lang>.json?r=<region>   strings for one language + prices for ONE region (used by configurator.js)
#   GET  /api/offer/static/configurator.js|configurator.css
#   GET  /api/offer/health
#   POST /api/offer/acct/register|login {email, password[, consent]}  POST acct/logout  POST acct/delete {password}  GET acct/me
#   GET  /api/offer/acct/overview  (offers made while logged in + finds)
#   GET  /api/offer/slop/status?film=<id>   POST /api/offer/slop/claim {film, t}   ("find the slop", accounts.py; key in $DATA/slop_key.json)
#   GET  /api/offer/admin/dashboard     studio admins only (accounts.ADMINS): live offer/account numbers + $DATA/admin/snapshot.json
#                                        (written every 15 min on the host by tools/admin_collect.py: pitch pages, outreach, traffic, server)
#   python3 offer_service.py admin-pw <email>   creates/resets an admin account with a random password and e-mails it to that address
#   python3 offer_service.py reissue BD-OF-2026-000001     re-renders the stored offer's PDF (same number, same key)
#   python3 offer_service.py purge                          GDPR retention: deletes offers older than RETENTION_DAYS (730), IPs after IP_DAYS (30)
# Region (price level): $DATA/page_regions.json {"<page token>": "rs", ...} wins; else the page's data-region; else the page language.
# CLIENT_COPY=1 also e-mails the PDF to the address typed in the form (off by default: the form must not become a spam relay).
# Env: PORT (8790) DATA (/data) OFFER_TO (inf.unit@bigdogma.tech) PUBLIC_BASE (https://pitch.bigdogma.tech) PAGE_PREFIXES (comma list)
#      CORS_ORIGINS (comma list, only for local tests) SMTP_HOST SMTP_PORT(465) SMTP_USER SMTP_PASS SMTP_FROM
#      TG_TOKEN TG_CHAT or CHAT_CONFIG (path to the chat service's config.json with tg_token / tg_chat) for the no-SMTP fallback
import os, sys, json, re, time, sqlite3, secrets, datetime, threading, smtplib, ssl, urllib.request, uuid, traceback
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
from email.message import EmailMessage
from urllib.parse import urlparse, parse_qs
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import catalog as CAT, offer_pdf, geo, accounts as AC
try: import slop_ai
except Exception: slop_ai = None
ENV = os.environ.get
DATA = ENV("DATA", "/data"); PORT = int(ENV("PORT", "8790")); OFFER_TO = ENV("OFFER_TO", "inf.unit@bigdogma.tech")
PUBLIC_BASE = ENV("PUBLIC_BASE", "https://pitch.bigdogma.tech").rstrip("/")
PAGE_PREFIXES = [p for p in ENV("PAGE_PREFIXES", "https://pitch.bigdogma.tech/").split(",") if p]
CORS = [o for o in ENV("CORS_ORIGINS", "").split(",") if o]
CATALOG = json.load(open(os.path.join(HERE, "catalog.json"), encoding="utf-8"))
RETENTION_DAYS = int(ENV("RETENTION_DAYS", "730")); IP_DAYS = int(ENV("IP_DAYS", "30"))
CONSENT_VERSION = "2026-11-28"

def page_regions():
    try: return json.load(open(f"{DATA}/page_regions.json", encoding="utf-8"))
    except Exception: return {}

SITE_ORIGINS = [o for o in ENV("SITE_ORIGINS", "https://bigdogma.tech/,https://www.bigdogma.tech/").split(",") if o]
COUNTRY = dict(MK="North Macedonia", AL="Albania", XK="Kosovo", BA="Bosnia and Herzegovina", ME="Montenegro", BG="Bulgaria", RS="Serbia", HR="Croatia",
               SI="Slovenia", TR="Türkiye", GE="Georgia", AM="Armenia", MD="Moldova", UA="Ukraine", CN="China", GB="United Kingdom", CH="Switzerland",
               NO="Norway", IS="Iceland", DE="Germany", AT="Austria")
def market(headers, ip):
    """(region, country code) for a public-site visitor, decided on the server: a trusted proxy header X-BD-Country
    (TRUST_COUNTRY_HEADER=1, set by nginx from its geo map) or the offline DB-IP lookup; unknown -> intl. Never from the browser."""
    cc = (headers.get("X-BD-Country") or "").strip().upper()[:2] if ENV("TRUST_COUNTRY_HEADER", "0") == "1" else ""
    cc = cc or geo.country(ip)
    return (CAT.region_of_country(cc) if cc else CATALOG["default_region"]), cc

def region_for(page, asked, lang):
    m = re.search(r"^https?://[^/]+/([\w-]{8,40})/", page or "")   # first path segment = page token
    pr = page_regions().get(m.group(1)) if m else None
    if isinstance(pr, dict): pr = pr.get("region")
    if pr in CATALOG["regions"]: return pr
    if asked in CATALOG["regions"]: return asked
    return CATALOG["lang_region"].get(lang, CATALOG["default_region"])
os.makedirs(f"{DATA}/offers", exist_ok=True)
DB = f"{DATA}/offers.db"; LOCK = threading.Lock()
EMAIL_RE = re.compile(r"^[^@\s<>]{1,64}@[^@\s<>]{1,190}\.[A-Za-z]{2,24}$")
NUM_RE = re.compile(r"^BD-OF-\d{4}-\d{6}$")

def db():
    c = sqlite3.connect(DB, timeout=30, isolation_level=None)
    c.executescript("""create table if not exists counter(year int primary key, n int not null);
      create table if not exists offer(number text primary key, k text not null, ts real, ip text, lang text, page text, pkg text, total int, email text, company text, json text);
      create table if not exists hit(ip text, ts real); create index if not exists hit_ip on hit(ip, ts);""")
    AC.schema(c)
    return c

def next_number(c):
    y = datetime.date.today().year
    c.execute("begin immediate")
    try:
        c.execute("insert or ignore into counter(year, n) values(?, 0)", (y,)); c.execute("update counter set n = n + 1 where year = ?", (y,))
        n = c.execute("select n from counter where year = ?", (y,)).fetchone()[0]; c.execute("commit")
    except Exception: c.execute("rollback"); raise
    return f"BD-OF-{y}-{n:06d}"

def rate_ok(c, ip):   # 5 offers / 10 min, 20 / day per IP
    now = time.time(); c.execute("delete from hit where ts < ?", (now - 86400,))
    m10 = c.execute("select count(*) from hit where ip=? and ts>?", (ip, now - 600)).fetchone()[0]; d = c.execute("select count(*) from hit where ip=?", (ip,)).fetchone()[0]
    if m10 >= int(ENV("RATE_10MIN", "5")) or d >= int(ENV("RATE_DAY", "20")): return False
    c.execute("insert into hit values(?, ?)", (ip, now)); return True

def clean(v, n):
    v = v if isinstance(v, str) else ""
    return re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]", "", v).strip()[:n]

def pdf_path(number): return f"{DATA}/offers/{number}.pdf"

def render(rec):
    o = dict(rec, issued=datetime.date.fromisoformat(rec["issued"]))
    offer_pdf.render(pdf_path(rec["number"]), CATALOG, rec["lang"], o)

def make_offer(body, ip, email=None):
    if clean(body.get("hp"), 200): raise CAT.Invalid("hp")   # honeypot: bots fill the hidden field
    lang = body.get("lang") if body.get("lang") in CATALOG["langs"] else "en"
    sel = body.get("sel") or {}
    if not isinstance(sel, dict): raise CAT.Invalid("sel")
    if body.get("consent") is not True: raise CAT.Invalid("consent")
    page = clean(body.get("page"), 400); page = page if any(page.startswith(p) for p in PAGE_PREFIXES) else ""
    if any((body.get("page") or "").startswith(o) for o in SITE_ORIGINS):
        page = clean(body.get("page"), 400); region = body.get("_site_region")        # public site: region decided from the visitor's IP
    else: region = region_for(page, body.get("region"), lang)
    det = CAT.price(CATALOG, lang, sel, region, detail=True)
    cl = body.get("client") or {}
    if not isinstance(cl, dict): raise CAT.Invalid("client")
    client = dict(company=clean(cl.get("company"), 160), name=clean(cl.get("name"), 120), email=clean(cl.get("email"), 200), country=clean(cl.get("country"), 80),
                  address=clean(cl.get("address"), 240), vat=clean(cl.get("vat"), 60), phone=clean(cl.get("phone"), 60), notes=clean(cl.get("notes"), 2000))
    if not client["company"] or not client["name"] or not client["country"] or not EMAIL_RE.match(client["email"]): raise CAT.Invalid("client")
    brief = clean(sel.get("brief"), 3000)
    if det["quote_only"] and not brief: raise CAT.Invalid("brief")
    pid, _ = CAT.resolve(sel.get("pkg")); T = CATALOG["langs"][lang]
    alt = pid != "custom" and bool(sel.get("alt")) and bool(T["packages"][pid].get("altname"))
    plain = T["ui"]["custom"] if pid == "custom" else T["packages"][pid]["altname" if alt else "name"]
    pkg_name = f'{CATALOG["rank"][pid]} · {plain}'   # court-rank brand name (English) + localized description
    include = [] if pid == "custom" else list(T["packages"][pid]["include"])
    if det["mode"] == "alacarte": include = []        # package lowered: every item is itemised at list price
    elif alt: include[0] = include[0].split("  ")[-1]
    elif pid != "custom" and T["packages"][pid].get("altname"): include[0] = include[0].split("  ")[0]
    # "find the slop": hold one unused find of the logged-in visitor, price with the 1 % line, mark it used once the offer exists
    c0 = db(); tag = "hold:" + secrets.token_hex(8)
    try: held = not det["quote_only"] and AC.reserve(c0, email, tag)
    finally: c0.close()
    if held:
        try: det = CAT.price(CATALOG, lang, sel, region, detail=True, slop=held)
        except Exception: c0 = db(); AC.release(c0, tag); c0.close(); raise
    lines, total, quote_only = det["lines"], det["total"], det["quote_only"]
    c = db()
    try:
        try:
            with LOCK:
                if not rate_ok(c, ip): raise PermissionError("rate")
            number = next_number(c)
        except Exception:
            if held: AC.release(c, tag)      # no offer number: the find stays unused
            raise
        k = secrets.token_urlsafe(18)
        rec = dict(number=number, k=k, issued=datetime.date.today().isoformat(), ts=time.time(), lang=lang, page_url=page, pkg=pid, pkg_name=pkg_name, region=det["region"], mode=det["mode"], saving=det["saving"],
                   include=include, units=sel.get("units"), consent=dict(ts=time.time(), version=CONSENT_VERSION), sel=sel, lines=lines, total=total, quote_only=quote_only, client=client, brief=brief)   # IP only in the db (dropped after IP_DAYS)
        json.dump(rec, open(f"{DATA}/offers/{number}.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        c.execute("insert into offer values(?,?,?,?,?,?,?,?,?,?,?)", (number, k, rec["ts"], ip, lang, page, pid, total, client["email"], client["company"], json.dumps(rec, ensure_ascii=False)))
        AC.link_offer(c, email, number)
        if held: AC.use(c, tag, number)     # the number is recorded: the find is spent on it (reissue re-renders the same lines)
        render(rec)   # if this fails, the number stays recorded and `reissue` can render it later
    finally: c.close()
    threading.Thread(target=notify, args=(rec,), daemon=True).start()
    return rec

# ---------------------------------------------------------------- notifications
def summary(rec):
    cl = rec["client"]; m = CAT.fmt
    s = [f'Offer {rec["number"]} · {rec["pkg_name"]} ({rec["pkg"]}, {rec["lang"]}, region {rec.get("region", "?")})', "", *(f'- {l["d"]}  x{l["q"]}  {m(l["a"], rec["lang"])}' for l in rec["lines"]),
         "", "TOTAL: " + ("custom quote requested (no price)" if rec["quote_only"] else m(rec["total"], rec["lang"]) + " (EUR, without VAT)"), "",
         f'Company: {cl["company"]}', f'Contact: {cl["name"]} <{cl["email"]}>', f'Country: {cl["country"]}']
    s += [f"{k.capitalize()}: {cl[k]}" for k in ("address", "vat", "phone") if cl.get(k)]
    if rec.get("brief"): s += ["", "Brief:", rec["brief"]]
    if cl.get("notes"): s += ["", "Notes:", cl["notes"]]
    s += ["", f'Page: {rec["page_url"] or "-"}', f'PDF: {PUBLIC_BASE}/api/offer/{rec["number"]}.pdf?k={rec["k"]}']
    return "\n".join(s)

def smtp_ok(): return all(ENV(k) for k in ("SMTP_HOST", "SMTP_USER", "SMTP_PASS"))
def send_mail(to, subject, text, rec):
    msg = EmailMessage(); frm = ENV("SMTP_FROM", "inf.unit@bigdogma.tech")
    msg["From"] = f"BIG DOGMA <{frm}>"; msg["To"] = to; msg["Subject"] = subject; msg["Reply-To"] = OFFER_TO if to != OFFER_TO else rec["client"]["email"]
    msg.set_content(text)
    msg.add_attachment(open(pdf_path(rec["number"]), "rb").read(), maintype="application", subtype="pdf", filename=f'{rec["number"]}.pdf')
    port = int(ENV("SMTP_PORT", "465"))
    if port == 465:
        with smtplib.SMTP_SSL(ENV("SMTP_HOST"), port, context=ssl.create_default_context(), timeout=30) as s: s.login(ENV("SMTP_USER"), ENV("SMTP_PASS")); s.send_message(msg)
    else:
        with smtplib.SMTP(ENV("SMTP_HOST"), port, timeout=30) as s: s.starttls(context=ssl.create_default_context()); s.login(ENV("SMTP_USER"), ENV("SMTP_PASS")); s.send_message(msg)

def tg_cfg():
    tok, chat = ENV("TG_TOKEN", ""), ENV("TG_CHAT", "")
    p = ENV("CHAT_CONFIG", "")
    if (not tok or not chat) and p and os.path.exists(p):
        try: c = json.load(open(p)); tok = tok or c.get("tg_token", ""); chat = chat or str(c.get("tg_chat", ""))
        except Exception: pass
    return tok, chat

def tg_send(rec, text):
    tok, chat = tg_cfg()
    if not tok or not chat: return False
    b = uuid.uuid4().hex; pdf = open(pdf_path(rec["number"]), "rb").read()
    def part(name, val): return f'--{b}\r\nContent-Disposition: form-data; name="{name}"\r\n\r\n{val}\r\n'.encode()
    body = part("chat_id", chat) + part("caption", text[:1000]) + (f'--{b}\r\nContent-Disposition: form-data; name="document"; filename="{rec["number"]}.pdf"\r\nContent-Type: application/pdf\r\n\r\n').encode() + pdf + f"\r\n--{b}--\r\n".encode()
    req = urllib.request.Request(f"https://api.telegram.org/bot{tok}/sendDocument", data=body, headers={"Content-Type": f"multipart/form-data; boundary={b}"})
    urllib.request.urlopen(req, timeout=30).read()
    if len(text) > 1000:
        req = urllib.request.Request(f"https://api.telegram.org/bot{tok}/sendMessage", data=json.dumps(dict(chat_id=chat, text=text[:4000], disable_web_page_preview=True)).encode(), headers={"Content-Type": "application/json"})
        urllib.request.urlopen(req, timeout=30).read()
    return True

def notify(rec):
    text = summary(rec); log = f"{DATA}/notify.log"
    try:
        if smtp_ok():
            send_mail(OFFER_TO, f'New offer {rec["number"]} · {rec["client"]["company"]} · ' + ("custom quote" if rec["quote_only"] else CAT.fmt(rec["total"], "en")), text, rec)
            T = CATALOG["langs"][rec["lang"]]["pdf"]; U = CATALOG["langs"][rec["lang"]]["ui"]
            if ENV("CLIENT_COPY", "0") == "1": send_mail(rec["client"]["email"], f'{T["title"]} {rec["number"]} · BIG DOGMA',
                      f'{U["done"]}: {rec["number"]}\n{rec["pkg_name"]}\n\n' + "\n".join(T["n"]) + f'\n\nBIG DOGMA · AI STUDIO | MK\n{CATALOG["email"]} · {CATALOG["site"]}\n', rec)
            how = "smtp"
        elif tg_send(rec, text): how = "telegram"
        else: how = "log-only"
    except Exception as e:
        how = f"error {type(e).__name__}: {e}"
        try: how += " / telegram " + str(tg_send(rec, text))
        except Exception as e2: how += f" / telegram error {type(e2).__name__}"
    open(log, "a", encoding="utf-8").write(f'{datetime.datetime.now().isoformat(timespec="seconds")} {rec["number"]} {how}\n')
    print("notify", rec["number"], how, flush=True)

# ---------------------------------------------------------------- HTTP
STATIC = {"configurator.js": "application/javascript; charset=utf-8", "configurator.css": "text/css; charset=utf-8"}
# Visitor IP behind Traefik (and Cloudflare, owner 2026-11-29). Traefik appends the address that connected to it to X-Forwarded-For and
# drops forwarded headers from peers it does not trust (only Cloudflare's ranges are trusted). Walking from the right, Cloudflare and
# private hops are skipped; the first other address is the visitor. Cloudflare ranges: https://api.cloudflare.com/client/v4/ips
import ipaddress as _ipa
_TRUST = [_ipa.ip_network(n) for n in ("173.245.48.0/20,103.21.244.0/22,103.22.200.0/22,103.31.4.0/22,141.101.64.0/18,108.162.192.0/18,190.93.240.0/20,188.114.96.0/20,197.234.240.0/22,198.41.128.0/17,162.158.0.0/15,104.16.0.0/13,104.24.0.0/14,172.64.0.0/13,131.0.72.0/22,2400:cb00::/32,2606:4700::/32,2803:f800::/32,2405:b500::/32,2405:8100::/32,2a06:98c0::/29,2c0f:f248::/32,10.0.0.0/8,172.16.0.0/12,192.168.0.0/16,127.0.0.0/8,fc00::/7,::1/128").split(",")]
def client_ip(headers, peer):
    xf = [x.strip() for x in (headers.get("X-Forwarded-For") or "").split(",") if x.strip()]
    def trusted(a):
        try: return any(_ipa.ip_address(a) in n for n in _TRUST)
        except ValueError: return False
    while len(xf) > 1 and trusted(xf[-1]): xf.pop()
    return (xf[-1] if xf else (headers.get("X-Real-IP") or peer))[:64]

class H(BaseHTTPRequestHandler):
    server_version = "bd-offer"; sys_version = ""; timeout = 20   # slow clients cannot hold a thread forever
    def log_message(self, f, *a): print(self.address_string(), f % a, flush=True)
    def ip(self): return client_ip(self.headers, self.client_address[0])
    def cors(self):
        o = self.headers.get("Origin")
        if o and o in CORS: self.send_header("Access-Control-Allow-Origin", o); self.send_header("Vary", "Origin"); self.send_header("Access-Control-Allow-Headers", "Content-Type")
    def out(self, code, body, ctype="application/json; charset=utf-8", extra=()):
        if isinstance(body, (dict, list)): body = json.dumps(body, ensure_ascii=False).encode()
        elif isinstance(body, str): body = body.encode()
        self.send_response(code); self.send_header("Content-Type", ctype); self.send_header("Content-Length", str(len(body))); self.send_header("X-Content-Type-Options", "nosniff")
        for k, v in extra: self.send_header(k, v)
        self.cors(); self.end_headers(); self.wfile.write(body)
    # ------------------------------------------------ accounts ("find the slop")
    def tok(self):
        m = re.search(r"(?:^|;\s*)bd_s=([\w-]{20,100})", self.headers.get("Cookie") or "")
        return m.group(1) if m else ""
    def cookie(self, tok, age):
        host = (self.headers.get("Host") or "").split(":")[0].lower()
        dom = "; Domain=bigdogma.tech" if host == "bigdogma.tech" or host.endswith(".bigdogma.tech") else ""   # shared by the site and the pitch pages
        sec = "; Secure" if ENV("COOKIE_SECURE", "1") == "1" else ""
        return ("Set-Cookie", f"bd_s={tok}; Path=/api/offer; Max-Age={age}; HttpOnly; SameSite=Lax{sec}{dom}")
    def who(self, c): return AC.session_email(c, self.tok())
    def acct_post(self, p, body):
        c = db()
        try:
            if p == "acct/register" or p == "acct/login":
                email, tok = (AC.register if p == "acct/register" else AC.login)(c, self.ip(), body)
                return self.out(200, AC.me(c, email), extra=[self.cookie(tok, AC.SESSION_DAYS * 86400), ("Cache-Control", "no-store")])
            if p == "acct/logout":
                AC.logout(c, self.tok()); return self.out(200, AC.me(c, None), extra=[self.cookie("x" * 20, 0)])
            email = self.who(c)
            if p == "acct/delete":
                if not email: raise AC.Err("login", 401)
                AC.login(c, self.ip(), dict(email=email, password=body.get("password")))   # password confirms the deletion
                AC.delete_account(c, email); return self.out(200, AC.me(c, None), extra=[self.cookie("x" * 20, 0)])
            if p == "slop/claim": return self.out(200, AC.claim(c, DATA, email, body, referee=referee), extra=[("Cache-Control", "no-store")])
            return self.out(404, {"error": "not found"})
        except AC.Err as e: return self.out(e.http, {"error": e.code})
        finally: c.close()
    def do_OPTIONS(self): self.send_response(204); self.cors(); self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS"); self.end_headers()
    def do_GET(self):
        u = urlparse(self.path); p = u.path
        if p == "/api/offer/health": return self.out(200, {"ok": True, "smtp": smtp_ok(), "telegram": all(tg_cfg())})
        if p in ("/api/offer/acct/me", "/api/offer/slop/status", "/api/offer/acct/overview", "/api/offer/slop/hunt"):
            c = db()
            try:
                email = self.who(c)
                if p.endswith("/overview"):
                    if not email: return self.out(401, {"error": "login"})
                    r = AC.overview(c, email)
                elif p.endswith("/me"): r = AC.me(c, email)
                elif p.endswith("/hunt"): r = AC.hunt(c, DATA, email)
                else:
                    film = (parse_qs(u.query).get("film") or [""])[0]
                    r = dict(AC.status(c, DATA, email, film) if AC.FILM_RE.match(film) else {"targets": 0, "found": 0, "left": 0}, login=bool(email))
            finally: c.close()
            return self.out(200, r, extra=[("Cache-Control", "private, no-store")])
        if p == "/api/offer/admin/dashboard":
            c = db()
            try:
                email = self.who(c)
                if not email: return self.out(401, {"error": "login"}, extra=[("Cache-Control", "no-store")])
                if not AC.is_admin(email): return self.out(403, {"error": "admin"}, extra=[("Cache-Control", "no-store")])
                r = admin_live(c)
            finally: c.close()
            try: r["snap"] = json.load(open(f"{DATA}/admin/snapshot.json", encoding="utf-8"))
            except Exception: r["snap"] = None
            return self.out(200, r, extra=[("Cache-Control", "private, no-store"), ("X-Robots-Tag", "noindex")])
        m = re.fullmatch(r"/api/offer/static/([\w.]+)", p)
        if m and m.group(1) in STATIC:
            return self.out(200, open(os.path.join(HERE, m.group(1)), "rb").read(), STATIC[m.group(1)], [("Cache-Control", "public, max-age=600")])
        m = re.fullmatch(r"/api/offer/catalog/(\w+)\.json", p)
        if m:
            l = m.group(1) if m.group(1) in CATALOG["langs"] else "en"
            q = parse_qs(u.query); cc = ""
            if q.get("site"): r, cc = market(self.headers, self.ip())     # public site: the server picks the market, the browser cannot
            else: r = (q.get("r") or [""])[0]; r = r if r in CATALOG["regions"] else CATALOG["lang_region"].get(l, CATALOG["default_region"])
            keys = ("currency", "email", "brand", "rank", "ladder", "months_off", "rel", "cap_pct", "pct", "popular", "ladder_ids", "legacy", "lang_region", "default_region")
            return self.out(200, dict({k: CATALOG[k] for k in keys}, lang=CATALOG["langs"][l], region=r, market=COUNTRY.get(cc, ""), regions={r: CATALOG["regions"][r]}),
                            extra=[("Cache-Control", "private, max-age=600" if q.get("site") else "public, max-age=600"), ("Vary", "X-BD-Country")])
        m = re.fullmatch(r"/api/offer/(BD-OF-\d{4}-\d{6})\.pdf", p)
        if m:
            k = (parse_qs(u.query).get("k") or [""])[0]; c = db()
            try: r = c.execute("select k from offer where number=?", (m.group(1),)).fetchone()
            finally: c.close()
            if not r or not k or not secrets.compare_digest(r[0], k) or not os.path.exists(pdf_path(m.group(1))): return self.out(404, {"error": "not found"})
            return self.out(200, open(pdf_path(m.group(1)), "rb").read(), "application/pdf",
                            [("Content-Disposition", f'attachment; filename="{m.group(1)}.pdf"'), ("Cache-Control", "private, no-store")])
        self.out(404, {"error": "not found"})
    def do_POST(self):
        path = urlparse(self.path).path.rstrip("/")
        m = re.fullmatch(r"/api/offer/((?:acct|slop)/\w+)", path)
        if m:   # JSON only: a cross-site form cannot send application/json without a CORS preflight (which we refuse)
            if not (self.headers.get("Content-Type") or "").startswith("application/json"): return self.out(415, {"error": "type"})
            try:
                n = int(self.headers.get("Content-Length") or 0)
                if n <= 0 or n > 4000: return self.out(413, {"error": "size"})
                body = json.loads(self.rfile.read(n).decode("utf-8"))
                if not isinstance(body, dict): raise ValueError
            except (ValueError, UnicodeDecodeError): return self.out(400, {"error": "invalid"})
            try: return self.acct_post(m.group(1), body)
            except Exception: traceback.print_exc(); return self.out(500, {"error": "server"})
        if path != "/api/offer": return self.out(404, {"error": "not found"})
        try:
            n = int(self.headers.get("Content-Length") or 0)
            if n <= 0 or n > 32000: return self.out(413, {"error": "size"})
            body = json.loads(self.rfile.read(n).decode("utf-8"))
            if not isinstance(body, dict): raise CAT.Invalid("body")
            if any((body.get("page") or "").startswith(o) for o in SITE_ORIGINS): body["_site_region"] = market(self.headers, self.ip())[0]
            else: body.pop("_site_region", None)
            c = db()
            try: email = self.who(c)
            finally: c.close()
            rec = make_offer(body, self.ip(), email)
            self.out(200, {"number": rec["number"], "total": rec["total"], "quote_only": rec["quote_only"], "slop": any(l.get("kind") == "slop" for l in rec["lines"]), "pdf_url": f'/api/offer/{rec["number"]}.pdf?k={rec["k"]}'})
        except PermissionError: self.out(429, {"error": "rate"})
        except (CAT.Invalid, ValueError, KeyError, TypeError) as e: self.out(400, {"error": "invalid", "detail": str(e)[:80]})
        except Exception: traceback.print_exc(); self.out(500, {"error": "server"})

FILMS = ENV("FILMS_DIR", "/films")
def referee(film, t, x, y):
    """Slop Hunt v2: the NVIDIA vision model judges the marked spot. None = not available right now (the player is told to try later)."""
    if not slop_ai or not (ENV("NVIDIA_API_KEY") or ENV("NVIDIA_API")): return None
    e = AC.catalog(DATA).get(film) or {}
    path = f"{FILMS}/hunt/{film}.mp4" if e.get("src", "hunt") == "hunt" else f"{FILMS}/{film}.mp4"
    if not os.path.exists(path): return None
    sh = e.get("shots") or []; i = next((k for k, s in enumerate(sh) if s[0] <= t < s[1]), len(sh) - 1 if sh else -1)
    if i >= 0:
        desc = (f"{e.get('desc', '')}\nIntended content of the shot at {t:.1f} s (shots are about {sh[i][1] - sh[i][0]:.0f} s long, so it may be the previous or next one): "
                + sh[i][2] + ("\nPrevious shot: " + sh[i - 1][2][:300] if i > 0 else "") + ("\nNext shot: " + sh[i + 1][2][:300] if i + 1 < len(sh) else ""))
    else: desc = e.get("desc", "")
    try:
        jpg = slop_ai.evidence(path, t, x, y)
        if not jpg: return None
        v = slop_ai.judge(jpg, e.get("title", film), desc, t, think=False, timeout=60)
    except Exception: traceback.print_exc(); return None
    ok = slop_ai.accepted(v)
    print("referee", film, round(t, 1), round(x, 2), round(y, 2), "OK" if ok else "no", v.get("severity"), v.get("confidence"), flush=True)
    return {"ok": ok, "pct": AC.PCT_OF_SEV.get(v.get("severity"), 1) if ok else 0, "what": v.get("what", ""), "model": v.get("model", "")}

def admin_live(c):
    """Numbers for the studio dashboard straight from the database (no IPs, no passwords)."""
    now = time.time(); one = lambda q, *a: c.execute(q, a).fetchone()[0]
    offers = [dict(number=n, ts=ts, lang=l, page=pg, pkg=pk, total=t, company=co, country=(json.loads(js or "{}").get("client") or {}).get("country", ""))
              for n, ts, l, pg, pk, t, co, js in c.execute("select number, ts, lang, page, pkg, total, company, json from offer order by ts desc limit 25")]
    return dict(now=now, accounts=one("select count(*) from acct"), accounts_7d=one("select count(*) from acct where ts > ?", now - 7 * 86400),
                sessions=one("select count(distinct email) from sess where exp > ?", now),
                offers=one("select count(*) from offer"), offers_30d=one("select count(*) from offer where ts > ?", now - 30 * 86400),
                offers_value=one("select coalesce(sum(total), 0) from offer"), quotes=one("select count(*) from offer where total = 0"),
                finds=one("select count(*) from find"), finds_used=one("select count(*) from find where used_offer like 'BD-%'"),
                finders=one("select count(distinct email) from find"), misses_24h=one("select count(*) from miss where ts > ?", now - 86400),
                hunt_films=len(AC.films_all(DATA)), recent_offers=offers)

def admin_pw(email):
    email = email.strip().lower()
    if not AC.is_admin(email): sys.exit("not in ADMIN_EMAILS")
    if not smtp_ok(): sys.exit("no SMTP: cannot deliver the password")
    c = db()
    try: pw = AC.set_password(c, email)
    finally: c.close()
    msg = EmailMessage(); msg["From"] = ENV("SMTP_FROM", "inf.unit@bigdogma.tech"); msg["To"] = email
    msg["Subject"] = "BIG DOGMA studio dashboard: your login"
    msg.set_content(f"Your studio dashboard login\n\nPage: https://bigdogma.tech/admin.html (log in on the normal account screen)\nE-mail: {email}\nPassword: {pw}\n\n"
                    "Keep this e-mail private or delete it after you have saved the password. Running admin-pw again replaces the password and logs out every session.\n")
    with smtplib.SMTP_SSL(ENV("SMTP_HOST"), int(ENV("SMTP_PORT", "465")), context=ssl.create_default_context(), timeout=30) as sm:
        sm.login(ENV("SMTP_USER"), ENV("SMTP_PASS")); sm.send_message(msg)
    print("admin password set and sent to", email)

def reissue(number):
    if not NUM_RE.match(number): sys.exit("bad number")
    rec = json.load(open(f"{DATA}/offers/{number}.json", encoding="utf-8")); c = db()
    c.execute("insert or ignore into offer values(?,?,?,?,?,?,?,?,?,?,?)", (number, rec["k"], rec["ts"], rec.get("ip", ""), rec["lang"], rec["page_url"], rec["pkg"], rec["total"],
              rec["client"]["email"], rec["client"]["company"], json.dumps(rec, ensure_ascii=False))); c.close()
    render(rec)
    print("reissued", pdf_path(number), f'{PUBLIC_BASE}/api/offer/{number}.pdf?k={rec["k"]}')

def purge(now=None):
    """GDPR retention: offers older than RETENTION_DAYS lose JSON, PDF and personal columns; IPs are dropped after IP_DAYS."""
    now = now or time.time(); c = db(); n = 0
    try:
        c.execute("update offer set ip='' where ts < ?", (now - IP_DAYS * 86400,))
        c.execute("delete from sess where exp < ?", (now,)); c.execute("delete from miss where ts < ?", (now - 2 * 86400,))
        for (num,) in c.execute("select number from offer where ts < ? and email != ''", (now - RETENTION_DAYS * 86400,)).fetchall():
            for f in (pdf_path(num), f"{DATA}/offers/{num}.json"):
                try: os.remove(f)
                except FileNotFoundError: pass
            c.execute("update offer set email='', company='', ip='', json='{}' where number=?", (num,)); n += 1
    finally: c.close()
    return n

def purge_loop():
    while True:
        try: print("purge", purge(), flush=True)
        except Exception: traceback.print_exc()
        time.sleep(86400)

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "purge": print("purged", purge()); sys.exit()
    if len(sys.argv) > 2 and sys.argv[1] == "reissue": reissue(sys.argv[2]); sys.exit()
    if len(sys.argv) > 2 and sys.argv[1] == "admin-pw": admin_pw(sys.argv[2]); sys.exit()
    db().close(); print("offer service on", PORT, "smtp" if smtp_ok() else "no smtp", "tg" if all(tg_cfg()) else "no tg", flush=True)
    threading.Thread(target=purge_loop, daemon=True).start()
    ThreadingHTTPServer(("0.0.0.0", PORT), H).serve_forever()
