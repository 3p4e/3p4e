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
      create table if not exists ahit(ip text, kind text, ts real); create index if not exists ahit_i on ahit(ip, kind, ts);
      create table if not exists ai_target(id integer primary key, film text, t real, x real, y real, pct int, what text, model text, ts real);
      create index if not exists ai_target_f on ai_target(film);
      create table if not exists ai_cache(film text, tb int, cx int, cy int, ok int, pct int, what text, ts real, primary key(film, tb, cx, cy));
      create table if not exists ai_call(ts real);""")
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

# ---------------------------------------------------------------- Slop Hunt v2 (owner 2026-12-04): every film, every frame
# The catalogue ($DATA/hunt_films.json, tools/build_hunt_catalog.py) lists all site films. A mark is {film, t, x, y} (x, y = 0..1 of the
# picture). It hits a known target (the audit key, time only) or an AI target that an earlier player already got confirmed (same moment
# and spot); otherwise the AI referee (slop_ai, NVIDIA NIM vision model) judges the frames around the mark. Its verdicts are cached per
# 0.5 s x 10 % cell so the same spot always gets the same answer, and a confirmed spot becomes an AI target for everybody.
# Finds of AI targets use k = AI_K + target id. Tier by the referee's severity: obvious 1 %, noticeable 2 %, subtle 3 %.
AI_K = 100000; AI_T = 1.5; AI_R = 0.12; AI_DAY = int(os.environ.get("SLOP_AI_DAY", "1500"))
PCT_OF_SEV = {3: 1, 2: 2, 1: 3}
_CAT = {"m": 0, "c": {}}
def catalog(data):
    p = f"{data}/hunt_films.json"
    try:
        m = os.path.getmtime(p)
        if m != _CAT["m"]: _CAT["c"] = json.load(open(p, encoding="utf-8")); _CAT["m"] = m
    except FileNotFoundError: _CAT["c"] = {}
    return _CAT["c"]
def films_all(data):
    return sorted(set(key(data)) | set(catalog(data)))

def pool(c, data):
    """The game pool (owner 5 Dec 2026: the live sites are clean, Slop Hunt holds ALL the defective films): films with answer-key targets,
    films with AI-confirmed finds, and catalogue entries that are defective originals (src "hunt"/"pitch") or flagged "pool": true.
    A clean live film (src "live", no targets) is not part of the game."""
    C = catalog(data)
    out = set(key(data)) | {f for f, e in C.items() if e.get("pool") or e.get("src") in ("hunt", "pitch")}
    out |= {r[0] for r in c.execute("select distinct film from ai_target")}
    return sorted(f for f in out if not (C.get(f) or {}).get("pool") is False)

def _tiers(c, data, email, film):
    """[found, total] per tier: audit-key targets plus AI-confirmed targets of this film."""
    K = key(data); ts = targets(K, film)
    got = {r[0] for r in c.execute("select k from find where email=? and film=?", (email, film))} if email else set()
    tiers = {str(p): [sum(1 for i, (t, q) in enumerate(ts) if q == p and i in got), sum(1 for t, q in ts if q == p)] for p in (1, 2, 3)}
    for tid, p in c.execute("select id, pct from ai_target where film=?", (film,)):
        tiers[str(p)][1] += 1; tiers[str(p)][0] += (AI_K + tid) in got
    return tiers, len(got)

def status(c, data, email, film):
    tiers, found = _tiers(c, data, email, film)
    return {"targets": sum(v[1] for v in tiers.values()), "found": found, "tiers": tiers, "left": _left(c, email, film) if email else MISS_FILM}

def _status_old(c, data, email, film):
    K = key(data); ts = targets(K, film)
    got = {r[0] for r in c.execute("select k from find where email=? and film=?", (email, film))} if email else set()
    tiers = {str(p): [sum(1 for i, (t, q) in enumerate(ts) if q == p and i in got), sum(1 for t, q in ts if q == p)] for p in (1, 2, 3)}
    return {"targets": len(ts), "found": len(got), "tiers": tiers, "left": _left(c, email, film) if email else MISS_FILM}

def hunt(c, data, email):
    """The game pool (pool()) with tier counts (never the times) and, for a logged-in visitor, what was found."""
    C = catalog(data)
    out = [{"film": f, "tiers": _tiers(c, data, email, f)[0], "src": (C.get(f) or {}).get("src", "hunt"), "dur": (C.get(f) or {}).get("dur", 0),
            "title": (C.get(f) or {}).get("title", "")} for f in pool(c, data)]
    return {"films": out, "me": me(c, email)}

def _left(c, email, film):
    day = time.time() - 86400
    nf = c.execute("select count(*) from miss where email=? and film=? and ts>?", (email, film, day)).fetchone()[0]
    nd = c.execute("select count(*) from miss where email=? and ts>?", (email, day)).fetchone()[0]
    return max(0, min(MISS_FILM - nf, MISS_DAY - nd))

def _num(v, lo, hi, err):
    try: v = float(v)
    except Exception: raise Err(err)
    if not (lo <= v <= hi): raise Err(err)
    return v

def claim(c, data, email, body, referee=None):
    """referee(film, t, x, y) -> {"ok": bool, "pct": 1..3, "what": str} | None (busy); called WITHOUT a database transaction open."""
    if not email: raise Err("login", 401)
    film = str(body.get("film") or "")
    t = _num(body.get("t"), 0, 600, "t")
    K = key(data); C = catalog(data)
    if not FILM_RE.match(film) or (film not in K and film not in C): raise Err("film")
    if body.get("x") is not None and referee is not None:
        return _claim_spot(c, data, email, film, t, _num(body.get("x"), 0, 1, "xy"), _num(body.get("y"), 0, 1, "xy"), referee)
    if film not in K: raise Err("xy")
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

def _add_find(c, data, email, film, k, pct):
    c.execute("insert or ignore into find(email, film, k, ts, used_offer, pct) values(?,?,?,?,null,?)", (email, film, k, time.time(), pct))

def _claim_spot(c, data, email, film, t, x, y, referee):
    K = key(data); ts = targets(K, film)
    if _left(c, email, film) <= 0: return dict(status(c, data, email, film), hit=False, limit=True)
    got = {r[0] for r in c.execute("select k from find where email=? and film=?", (email, film))}
    # 1) a known (audit) mistake at this moment: the spot is not stored in the key, so the referee confirms the spot first
    known = min(((abs(a - t), i, p) for i, (a, p) in enumerate(ts) if i not in got and abs(a - t) <= TOL), default=None)
    # 2) a spot another player already got confirmed
    near = [(tid, p, w) for tid, a, ax, ay, p, w in c.execute("select id, t, x, y, pct, what from ai_target where film=?", (film,))
            if abs(a - t) <= AI_T and ((ax - x) ** 2 + (ay - y) ** 2) ** .5 <= AI_R]
    for tid, p, w in near:
        if AI_K + tid not in got:
            _add_find(c, data, email, film, AI_K + tid, p)
            return dict(status(c, data, email, film), hit=True, pct=p, ai=True, what=w, limit=False, credit_pct=me(c, email)["credit_pct"])
    if near: return dict(status(c, data, email, film), hit=False, already=True, limit=False)
    # 3) the referee (cached per 0.5 s x 10 % cell, so the same spot always gets the same answer)
    cell = (film, int(round(t * 2)), min(9, int(x * 10)), min(9, int(y * 10)))
    v = c.execute("select ok, pct, what from ai_cache where film=? and tb=? and cx=? and cy=?", cell).fetchone()
    if v: v = {"ok": bool(v[0]), "pct": v[1], "what": v[2]}
    else:
        if c.execute("select count(*) from ai_call where ts > ?", (time.time() - 86400,)).fetchone()[0] >= AI_DAY:
            return dict(status(c, data, email, film), hit=False, busy=True, limit=False)
        c.execute("insert into ai_call values(?)", (time.time(),))
        v = referee(film, t, x, y)
        if v is None: return dict(status(c, data, email, film), hit=False, busy=True, limit=False)
        c.execute("insert or replace into ai_cache values(?,?,?,?,?,?,?,?)", cell + (int(v["ok"]), v.get("pct") or 0, v.get("what", "")[:240], time.time()))
    if v["ok"]:
        if known: _add_find(c, data, email, film, known[1], known[2]); pct = known[2]
        else:
            cur = c.execute("insert into ai_target(film, t, x, y, pct, what, model, ts) values(?,?,?,?,?,?,?,?)", (film, t, x, y, v["pct"], v["what"][:240], v.get("model", ""), time.time()))
            _add_find(c, data, email, film, AI_K + cur.lastrowid, v["pct"]); pct = v["pct"]
        return dict(status(c, data, email, film), hit=True, pct=pct, ai=True, what=v["what"], limit=False, credit_pct=me(c, email)["credit_pct"])
    c.execute("insert into miss values(?,?,?)", (email, film, time.time()))
    return dict(status(c, data, email, film), hit=False, ai=True, what=v["what"], limit=False)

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
