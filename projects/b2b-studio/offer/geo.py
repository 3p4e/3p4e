# Offline country lookup for the public site's market pricing (no third-party calls, no IP stored).
# Data: DB-IP "IP to Country Lite" CSV (CC BY 4.0, https://db-ip.com), rows "start,end,CC" for IPv4 and IPv6
# (the same file the server already uses for the nginx geo map). Path: $GEO_CSV (plain or .gz). Missing file -> no country.
import os, csv, gzip, bisect, ipaddress, threading
_LOCK = threading.Lock(); _DATA = None
def _load():
    global _DATA
    p = os.environ.get("GEO_CSV", "")
    v4s, v4e, v4c, v6 = [], [], [], []
    if p and os.path.exists(p):
        f = gzip.open(p, "rt") if p.endswith(".gz") else open(p, newline="")
        with f:
            for row in csv.reader(f):
                if len(row) < 3: continue
                try: a, b = ipaddress.ip_address(row[0]), ipaddress.ip_address(row[1])
                except ValueError: continue
                if a.version == 4: v4s.append(int(a)); v4e.append(int(b)); v4c.append(row[2][:2].upper())
                else: v6.append((int(a), int(b), row[2][:2].upper()))
    v6.sort()
    _DATA = (v4s, v4e, v4c, [x[0] for x in v6], [x[1] for x in v6], [x[2] for x in v6])
def country(ip):
    """'RS', 'GB', … or '' when unknown."""
    global _DATA
    if _DATA is None:
        with _LOCK:
            if _DATA is None: _load()
    try: a = ipaddress.ip_address((ip or "").strip())
    except ValueError: return ""
    if a.is_private or a.is_loopback: return ""
    s, e, c = (_DATA[0], _DATA[1], _DATA[2]) if a.version == 4 else (_DATA[3], _DATA[4], _DATA[5])
    n = int(a); i = bisect.bisect_right(s, n) - 1
    return c[i] if i >= 0 and n <= e[i] else ""
