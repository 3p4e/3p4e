# Visitor accounts + "find the slop" (owner 2026-11-29). Stdlib only, same SQLite file as the offers.
# Accounts: e-mail + password (scrypt), session cookie bd_s (HttpOnly, Secure, SameSite=Lax, 30 days; only its SHA-256 is stored).
# Slop: the answer key ($DATA/slop_key.json, built by build_slop_key.py) is never sent to the browser. A claim {film, t} hits when
# t is within TOL s of a target not yet found by this account; misses are limited (MISS_FILM per film per day, MISS_DAY in total).
# Every find is stored; an offer uses ONE unused find (its tier %, one slop discount per order), the rest roll over to later orders.
# Slop Hunt tiers (owner 2026-11-29): key entries are [t, pct]; easy (severity 3) 1 %, medium (severity 2) 2 %, hard (severity 1) 3 %.
import os, re, json, time, hmac, hashlib, secrets, sqlite3
TOL = 2.5; MISS_FILM = 3; MISS_DAY = 30; SESSION_DAYS = 30; SLOP_PCT = 1
PW_MIN = 10
EMAIL_RE = re.compile(r"^[^@\s<>]{1,64}@[^@\s<>]{1,190}\.[A-Za-z]{2,24}$")
FILM_RE = re.compile(r"^[a-z0-9_]{2,60}$")
# Studio admins (owner 2026-12-04): e-mails in $ADMIN_EMAILS (comma list, server .env only). Their accounts are created on the server
# (offer_service.py admin-pw <email>), never by the public register form, so nobody can claim an admin address first.
ADMINS = {e.strip().lower() for e in os.environ.get("ADMIN_EMAILS", "").split(",") if e.strip()}
def is_admin(email): return bool(email) and email in ADMINS

class Err(Exception):
    def __init__(self, code, http=400): super().__init__(code); self.code = code; self.http = http

def schema(c):
    c.executescript("""create table if not exists acct(email text primary key, pw text not null, ts real, consent text);
      create table if not exists sess(h text primary key, email text not null, exp real);
      create table if not exists find(email text, film text, k int, ts real, used_offer text, unique(email, film, k));
      create table if not exists miss(email text, film text, ts real); create index if not exists miss_e on miss(email, ts);
      create table if not exists acct_offer(email text, number text primary key);
      create table if not exists ahit(ip text, kind text, ts real); create index if not exists ahit_i on ahit(ip, kind, ts);""")
    if "pct" not in [r[1] for r in c.execute("pragma table_info(find)")]: c.execute("alter table find add column pct int default 1")

_KEY = {"m": 0, "k": {}}
def key(data):
    p = f"{data}/slop_key.json"
    try:
        m = os.path.getmtime(p)
        if m != _KEY["m"]: _KEY["k"] = json.load(open(p)); _KEY["m"] = m
    except FileNotFoundError: _KEY["k"] = {}
    return _KEY["k"]
def targets(K, film):
    """[(t, pct)] for a film; old keys hold plain seconds (1 %)."""
    return [(float(x[0]), int(x[1])) if isinstance(x, (list, tuple)) else (float(x), SLOP_PCT) for x in K.get(film) or []]

def _hash(pw, salt=None):
    salt = salt or secrets.token_bytes(16)
    h = hashlib.scrypt(pw.encode("utf-8"), salt=salt, n=2 ** 14, r=8, p=1, dklen=32)
    return "scrypt$" + salt.hex() + "$" + h.hex()
def _check(pw, stored):
    try: _, s, h = stored.split("$"); return hmac.compare_digest(_hash(pw, bytes.fromhex(s)).split("$")[2], h)
    except Exception: return False

def _limit(c, ip, kind, n, win):
    now = time.time(); c.execute("delete from ahit where ts < ?", (now - 86400,))
    if c.execute("select count(*) from ahit where ip=? and kind=? and ts>?", (ip, kind, now - win)).fetchone()[0] >= n: raise Err("rate", 429)
def _hit(c, ip, kind): c.execute("insert into ahit values(?,?,?)", (ip, kind, time.time()))

def _new_session(c, email):
    tok = secrets.token_urlsafe(32)
    c.execute("insert into sess values(?,?,?)", (hashlib.sha256(tok.encode()).hexdigest(), email, time.time() + SESSION_DAYS * 86400))
    return tok

def session_email(c, tok):
    if not tok or len(tok) > 100: return None
    r = c.execute("select email, exp from sess where h=?", (hashlib.sha256(tok.encode()).hexdigest(),)).fetchone()
    if not r or r[1] < time.time(): return None
    return r[0]

def register(c, ip, body):
    email = str(body.get("email") or "").strip().lower()[:200]; pw = body.get("password")
    if not EMAIL_RE.match(email): raise Err("email")
    if not isinstance(pw, str) or len(pw) < PW_MIN or len(pw) > 200: raise Err("password")
    if body.get("consent") is not True: raise Err("consent")
    if email in ADMINS: raise Err("exists", 409)
    _limit(c, ip, "reg", 5, 3600); _hit(c, ip, "reg")
    try: c.execute("insert into acct values(?,?,?,?)", (email, _hash(pw), time.time(), "2026-11-29"))
    except sqlite3.IntegrityError: raise Err("exists", 409)
    return email, _new_session(c, email)

def login(c, ip, body):
    email = str(body.get("email") or "").strip().lower()[:200]; pw = body.get("password")
    _limit(c, ip, "login", 10, 900)
    r = c.execute("select pw from acct where email=?", (email,)).fetchone()
    if not r or not isinstance(pw, str) or not _check(pw, r[0]): _hit(c, ip, "login"); raise Err("login", 401)
    return email, _new_session(c, email)

def logout(c, tok):
    if tok: c.execute("delete from sess where h=?", (hashlib.sha256(tok.encode()).hexdigest(),))

def me(c, email):
    if not email: return {"email": None, "finds": 0, "unused": 0, "credit_pct": 0}
    n = c.execute("select count(*), sum(used_offer is null), max(case when used_offer is null then coalesce(pct, 1) end) from find where email=?", (email,)).fetchone()
    r = {"email": email, "finds": n[0], "unused": n[1] or 0, "credit_pct": n[2] or 0}
    if is_admin(email): r["admin"] = True
    return r

def status(c, data, email, film):
    K = key(data); ts = targets(K, film)
    got = {r[0] for r in c.execute("select k from find where email=? and film=?", (email, film))} if email else set()
    tiers = {str(p): [sum(1 for i, (t, q) in enumerate(ts) if q == p and i in got), sum(1 for t, q in ts if q == p)] for p in (1, 2, 3)}
    return {"targets": len(ts), "found": len(got), "tiers": tiers, "left": _left(c, email, film) if email else MISS_FILM}

def hunt(c, data, email):
    """Every hunt film with its tier counts (never the times) and, for a logged-in visitor, what was found."""
    K = key(data); got = {}
    if email:
        for f, k in c.execute("select film, k from find where email=?", (email,)): got.setdefault(f, set()).add(k)
    out = []
    for film in sorted(K):
        ts = targets(K, film); g = got.get(film, set())
        out.append({"film": film, "tiers": {str(p): [sum(1 for i, (t, q) in enumerate(ts) if q == p and i in g), sum(1 for t, q in ts if q == p)] for p in (1, 2, 3)}})
    return {"films": out, "me": me(c, email)}

def _left(c, email, film):
    day = time.time() - 86400
    nf = c.execute("select count(*) from miss where email=? and film=? and ts>?", (email, film, day)).fetchone()[0]
    nd = c.execute("select count(*) from miss where email=? and ts>?", (email, day)).fetchone()[0]
    return max(0, min(MISS_FILM - nf, MISS_DAY - nd))

def claim(c, data, email, body):
    if not email: raise Err("login", 401)
    film = str(body.get("film") or "")
    try: t = float(body.get("t"))
    except Exception: raise Err("t")
    K = key(data)
    if not FILM_RE.match(film) or film not in K or not (0 <= t <= 600): raise Err("film")
    c.execute("begin immediate")
    try:
        if _left(c, email, film) <= 0: c.execute("rollback"); return dict(status(c, data, email, film), hit=False, limit=True)
        got = {r[0] for r in c.execute("select k from find where email=? and film=?", (email, film))}
        ts = targets(K, film)
        best = min(((abs(x - t), i, p) for i, (x, p) in enumerate(ts) if i not in got and abs(x - t) <= TOL), default=None)
        if best: c.execute("insert into find(email, film, k, ts, used_offer, pct) values(?,?,?,?,null,?)", (email, film, best[1], time.time(), best[2]))
        else: c.execute("insert into miss values(?,?,?)", (email, film, time.time()))
        c.execute("commit")
    except Exception: c.execute("rollback"); raise
    return dict(status(c, data, email, film), hit=bool(best), pct=best[2] if best else 0, limit=False, credit_pct=me(c, email)["credit_pct"])

def reserve(c, email, tag):
    """Hold the best unused find for an offer being made; returns its % (0 if none). release() or use() it afterwards."""
    if not email: return 0
    r = c.execute("select rowid, coalesce(pct, 1) from find where email=? and used_offer is null order by coalesce(pct, 1) desc, ts limit 1", (email,)).fetchone()
    if not r: return 0
    cur = c.execute("update find set used_offer=? where rowid=? and used_offer is null", (tag, r[0]))
    return r[1] if cur.rowcount == 1 else 0
def use(c, tag, number): c.execute("update find set used_offer=? where used_offer=?", (number, tag))
def release(c, tag): c.execute("update find set used_offer=null where used_offer=?", (tag,))

def link_offer(c, email, number):
    """Offers made while logged in belong to the account (no e-mail verification yet, so never matched by the client e-mail)."""
    if email: c.execute("insert or ignore into acct_offer values(?,?)", (email, number))

def overview(c, email):
    if not email: raise Err("login", 401)
    offers = [dict(number=n, ts=ts, pkg=pk, total=tot, url=f"/api/offer/{n}.pdf?k={k}")
              for n, ts, pk, tot, k in c.execute("select o.number, o.ts, o.pkg, o.total, o.k from acct_offer a join offer o on o.number=a.number where a.email=? and o.email != '' order by o.ts desc", (email,))]
    finds = [dict(film=f, ts=ts, used=u, pct=p) for f, ts, u, p in c.execute("select film, ts, used_offer, coalesce(pct, 1) from find where email=? order by ts desc", (email,))]
    return dict(me(c, email), offers=offers, finds=finds)

def delete_account(c, email):
    for t in ("sess", "find", "miss", "acct_offer"): c.execute(f"delete from {t} where email=?", (email,))
    c.execute("delete from acct where email=?", (email,))

def set_password(c, email):
    """Admin setup: create the account or replace its password with a new random one; all sessions end. Returns the password."""
    pw = secrets.token_urlsafe(18)
    if c.execute("select 1 from acct where email=?", (email,)).fetchone(): c.execute("update acct set pw=? where email=?", (_hash(pw), email))
    else: c.execute("insert into acct values(?,?,?,?)", (email, _hash(pw), time.time(), "admin"))
    c.execute("delete from sess where email=?", (email,))
    return pw
