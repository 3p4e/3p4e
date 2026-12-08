#!/usr/bin/env python3
"""Verify prospect websites with live fetch: status + <title> vs company name.
Reads index.json (all dossiered prospects). Prints a verification table and writes
verification_report.json. Read-only: does not modify dossiers."""
import json, re, sys, pathlib, urllib.request, html as H

ROOT = pathlib.Path(__file__).resolve().parent.parent
UA = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36",
      "Accept-Language": "en;q=0.9"}

def fetch(url, timeout=20):
    try:
        req = urllib.request.Request(url, headers=UA)
        with urllib.request.urlopen(req, timeout=timeout) as r:
            body = r.read(200000).decode("utf-8", errors="replace")
            m = re.search(r"<title[^>]*>(.*?)</title>", body, re.S | re.I)
            title = H.unescape(re.sub(r"\s+", " ", m.group(1)).strip()) if m else ""
            return r.status, title
    except Exception as e:
        code = getattr(e, "code", None)
        return (code or "ERR"), str(e)[:80]

def main():
    idx = json.loads((ROOT / "index.json").read_text())
    rows = idx["prospects"] if isinstance(idx, dict) and "prospects" in idx else idx
    report = []
    for r in rows:
        comp, site = r.get("company", ""), r.get("website", "")
        status, title = fetch(site) if site else ("NO_URL", "")
        # match: any significant word of the company name in the title (case-insensitive)
        words = [w.lower() for w in re.findall(r"[A-Za-zÀ-ÿ0-9]+", comp) if len(w) > 3]
        tl = title.lower()
        match = any(w in tl for w in words) if words else False
        verdict = "OK" if (status == 200 and match) else ("OK_TITLE_DIFF" if status == 200 else f"HTTP_{status}")
        report.append({"id": r.get("id"), "company": comp, "website": site, "status": status,
                       "title": title[:90], "verdict": verdict})
        print(f"{verdict:14s} {r.get('id','?'):34s} {status!s:5s} {title[:70]}")
    (ROOT / "verification_report.json").write_text(json.dumps(report, indent=2, ensure_ascii=False))
    bad = [x for x in report if not x["verdict"].startswith("OK")]
    print(f"\n{len(report)} checked, {len(bad)} need attention")
    return 0

if __name__ == "__main__":
    sys.exit(main())
