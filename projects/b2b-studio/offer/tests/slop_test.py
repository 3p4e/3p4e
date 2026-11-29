# "find the slop" + accounts: runs the real service on a temp DATA dir and talks HTTP to it.
#   python3 tests/slop_test.py
import os, sys, json, time, tempfile, subprocess, urllib.request, urllib.error, socket
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = tempfile.mkdtemp(); json.dump({"cf_test_1": [10.0, 22.0], "cf_test_2": [5.0]}, open(f"{D}/slop_key.json", "w"))
s = socket.socket(); s.bind(("127.0.0.1", 0)); PORT = s.getsockname()[1]; s.close()
env = dict(os.environ, DATA=D, PORT=str(PORT), COOKIE_SECURE="0", PAGE_PREFIXES="https://pitch.bigdogma.tech/", RATE_10MIN="50", RATE_DAY="50")
P = subprocess.Popen([sys.executable, f"{HERE}/offer_service.py"], env=env, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
B = f"http://127.0.0.1:{PORT}/api/offer"
for _ in range(50):
    try: urllib.request.urlopen(B + "/health"); break
    except Exception: time.sleep(0.1)
def call(path, body=None, ck="", ctype="application/json"):
    rq = urllib.request.Request(B + path, data=None if body is None else json.dumps(body).encode(), headers={"Content-Type": ctype, "Cookie": ck})
    try: r = urllib.request.urlopen(rq); code = r.status
    except urllib.error.HTTPError as e: r = e; code = e.code
    sc = r.headers.get("Set-Cookie") or ""; data = json.loads(r.read() or b"{}")
    return code, data, (sc.split(";")[0] if sc else "")
ok = 0
def chk(c, m):
    global ok
    if not c: P.kill(); sys.exit("FAIL " + m)
    ok += 1
try:
    c, j, _ = call("/slop/status?film=cf_test_1"); chk(c == 200 and j == {"targets": 2, "found": 0, "left": 3, "login": False}, f"status anon {j}")
    c, j, _ = call("/slop/claim", {"film": "cf_test_1", "t": 10}); chk(c == 401, "claim needs login")
    c, j, _ = call("/acct/register", {"email": "a@b.co", "password": "short", "consent": True}); chk(c == 400 and j["error"] == "password", "short pw")
    c, j, _ = call("/acct/register", {"email": "a@b.co", "password": "longenough1"}); chk(c == 400 and j["error"] == "consent", "consent")
    c, j, ck = call("/acct/register", {"email": "A@b.co", "password": "longenough1", "consent": True}); chk(c == 200 and j["email"] == "a@b.co" and ck.startswith("bd_s="), "register")
    c, j, _ = call("/acct/register", {"email": "a@b.co", "password": "longenough1", "consent": True}); chk(c == 409, "duplicate")
    c, j, _ = call("/acct/login", {"email": "a@b.co", "password": "wrongwrong1"}); chk(c == 401, "wrong pw")
    c, j, ck2 = call("/acct/login", {"email": "a@b.co", "password": "longenough1"}); chk(c == 200 and ck2, "login")
    c, j, _ = call("/slop/claim", {"film": "cf_test_1", "t": 10}, ck, ctype="text/plain"); chk(c == 415, "json only")
    c, j, _ = call("/slop/claim", {"film": "cf_test_1", "t": 15.5}, ck); chk(c == 200 and not j["hit"] and j["left"] == 2, f"miss {j}")
    c, j, _ = call("/slop/claim", {"film": "cf_test_1", "t": 12.5}, ck); chk(j["hit"] and j["found"] == 1 and j["credit_pct"] == 1, f"edge hit {j}")
    c, j, _ = call("/slop/claim", {"film": "cf_test_1", "t": 10}, ck); chk(not j["hit"] and j["left"] == 1, f"same target twice {j}")
    c, j, _ = call("/slop/claim", {"film": "cf_test_1", "t": 19.4}, ck); chk(not j["hit"] and j["left"] == 0, f"just outside {j}")
    c, j, _ = call("/slop/claim", {"film": "cf_test_1", "t": 22}, ck); chk(not j["hit"] and j["limit"], f"limit {j}")
    c, j, _ = call("/slop/claim", {"film": "cf_test_2", "t": 6}, ck2); chk(j["hit"], "second film, second session")
    c, j, _ = call("/slop/claim", {"film": "nope", "t": 6}, ck); chk(c == 400, "unknown film")
    c, j, _ = call("/acct/me", None, ck); chk(j["finds"] == 2 and j["unused"] == 2, f"me {j}")
    body = {"lang": "en", "page": "https://pitch.bigdogma.tech/abcdefgh12/", "region": "base", "consent": True, "sel": {"pkg": "squire"},
            "client": {"company": "X", "name": "Y", "email": "y@x.co", "country": "MK"}}
    c, j, _ = call("", body, ck); chk(c == 200 and j["slop"] and j["total"] == 594, f"offer 1 {j}")
    c, j, _ = call("", dict(body, sel={"pkg": "squire", "items": {"film30": 1, "mobile": 1, "cut15": 1, "kv": 1}}), ck); chk(j["slop"], f"offer 2 uses the rolled-over find {j}")
    c, j, _ = call("", body, ck); chk(c == 200 and not j["slop"] and j["total"] == 600, f"offer 3 no find left {j}")
    c, j, _ = call("", body); chk(not j["slop"], "anonymous offer")
    c, j, _ = call("/acct/me", None, ck); chk(j["unused"] == 0 and j["credit_pct"] == 0, f"spent {j}")
    c, j, _ = call("/acct/overview", None, ck); chk(c == 200 and len(j["offers"]) == 3 and len(j["finds"]) == 2 and all(f["used"] for f in j["finds"]) and "k=" in j["offers"][0]["url"], f"overview {j}")
    c, j, _ = call("/acct/overview"); chk(c == 401, "overview needs login")
    pdf = json.load(open(f"{D}/offers/BD-OF-{time.strftime('%Y')}-000001.json"))
    chk(any(l["kind"] == "slop" and l["a"] == -6 for l in pdf["lines"]), "slop line stored")
    raw = urllib.request.urlopen(urllib.request.Request(B + "/slop/status?film=cf_test_1", headers={"Cookie": ck})).read().decode()
    chk("10" not in raw.replace('"left": 0', "") and "22" not in raw, f"no answer times leak {raw}")
    c, j, _ = call("/acct/delete", {"password": "nope-nope-1"}, ck); chk(c == 401, "delete needs password")
    c, j, _ = call("/acct/delete", {"password": "longenough1"}, ck); chk(c == 200, "delete")
    c, j, _ = call("/acct/me", None, ck2); chk(j["email"] is None, "all sessions gone after delete")
    for i in range(10): call("/acct/login", {"email": "a@b.co", "password": "x" * 12})
    c, j, _ = call("/acct/login", {"email": "a@b.co", "password": "x" * 12}); chk(c == 429, "login rate limit")
    print("slop tests ok", ok)
finally:
    P.kill(); err = P.stderr.read().decode()
    if "Traceback" in err: print(err[-2000:])
