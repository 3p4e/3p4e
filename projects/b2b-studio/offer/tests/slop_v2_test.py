# Slop Hunt v2 (any frame, AI referee): unit test of accounts.claim with a fake referee. python3 tests/slop_v2_test.py
import os, sys, json, sqlite3, tempfile
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import accounts as AC
D = tempfile.mkdtemp(); json.dump({"film_a": [[5.0, 1]]}, open(f"{D}/slop_key.json", "w"))
json.dump({"film_a": {"src": "hunt", "dur": 20}, "film_b": {"src": "live", "dur": 30}}, open(f"{D}/hunt_films.json", "w"))
c = sqlite3.connect(":memory:", isolation_level=None); AC.schema(c)
for e in ("p1@x.io", "p2@x.io"): c.execute("insert into acct values(?,?,?,?)", (e, "x", 0, "t"))
calls = []
def ref(film, t, x, y):
    calls.append((film, t, x, y)); ok = film == "film_b" and 9 <= t <= 11 and x > .5
    return {"ok": ok, "pct": 2 if ok else 0, "what": "fused fingers" if ok else "normal", "model": "fake"}
n = 0
def check(cond, m):
    global n; n += 1
    if not cond: raise SystemExit("FAIL " + m)
h = AC.hunt(c, D, None); check([f["film"] for f in h["films"]] == ["film_a"], "pool: defective originals only (clean live film_b not in the game)")
r = AC.claim(c, D, "p1@x.io", {"film": "film_b", "t": 10, "x": .7, "y": .5}, referee=ref)
check(r["hit"] and r["pct"] == 2 and r["ai"] and len(calls) == 1, "AI hit")
check(r["tiers"]["2"] == [1, 1], "AI target counted")
r = AC.claim(c, D, "p1@x.io", {"film": "film_b", "t": 10.2, "x": .72, "y": .52}, referee=ref)
check(not r["hit"] and r.get("already") and len(calls) == 1, "same spot twice: no second find, no AI call")
r = AC.claim(c, D, "p2@x.io", {"film": "film_b", "t": 9.6, "x": .66, "y": .46}, referee=ref)
check(r["hit"] and r["pct"] == 2 and len(calls) == 1, "second player gets the confirmed spot without an AI call")
r = AC.claim(c, D, "p2@x.io", {"film": "film_b", "t": 20, "x": .1, "y": .1}, referee=ref)
check(not r["hit"] and len(calls) == 2 and r["left"] == AC.MISS_FILM - 1, "AI miss counts as a miss")
r = AC.claim(c, D, "p1@x.io", {"film": "film_b", "t": 20.1, "x": .12, "y": .12}, referee=ref)
check(not r["hit"] and len(calls) == 2, "cached verdict for the same cell: no AI call")
r = AC.claim(c, D, "p1@x.io", {"film": "film_a", "t": 5.5, "x": .7, "y": .5}, referee=lambda *a: {"ok": True, "pct": 3, "what": "known", "model": "f"})
check(r["hit"] and r["pct"] == 1, "known audit target confirmed at the spot keeps its tier")
r = AC.claim(c, D, "p2@x.io", {"film": "film_a", "t": 5.5, "x": .2, "y": .2}, referee=lambda *a: {"ok": False, "pct": 0, "what": "nothing", "model": "f"})
check(not r["hit"], "known moment but wrong spot: miss")
check(AC.claim(c, D, "p2@x.io", {"film": "film_b", "t": 3, "x": .3, "y": .3}, referee=lambda *a: None).get("busy"), "referee down: busy, not a miss")
for k in range(5): AC.claim(c, D, "p2@x.io", {"film": "film_b", "t": 1 + k, "x": .05 * k, "y": .9}, referee=ref)
check(AC.claim(c, D, "p2@x.io", {"film": "film_b", "t": 25, "x": .9, "y": .9}, referee=ref)["limit"], "daily miss limit")
try: AC.claim(c, D, "p1@x.io", {"film": "film_b", "t": 3, "x": 2, "y": .3}, referee=ref); check(False, "bad x")
except AC.Err as e: check(e.code == "xy", "bad x rejected")
try: AC.claim(c, D, None, {"film": "film_b", "t": 3, "x": .2, "y": .3}, referee=ref); check(False, "login")
except AC.Err as e: check(e.http == 401, "login required")
check(AC.me(c, "p1@x.io")["credit_pct"] == 2, "best unused find")
print("slop v2 tests ok", n)
