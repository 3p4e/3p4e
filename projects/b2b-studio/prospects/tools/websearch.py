#!/usr/bin/env python3
"""Live web search + page fetch for the prospects pipeline (no API key).

Engines: Bing HTML (works from this container with a browser UA). DuckDuckGo lite
returns a 202 challenge here; Mojeek is unreachable; keep Bing as primary.

Usage:
  python3 websearch.py "Mittelstand Maschinenbau Unternehmen Baden-Württemberg" [n_results]
  python3 websearch.py --fetch "https://example.com/page" [max_chars]

Search prints: title | url | snippet, one per result.
Fetch prints readable text (chromium headless shell for JS pages, requests fallback).
"""
import re, subprocess, sys, html
from urllib.parse import quote_plus, urlparse, parse_qs

UA = ("Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) "
      "Chrome/120.0.0.0 Safari/537.36")
SHELL = "/root/.cache/ms-playwright/chromium_headless_shell-1255/chrome-headless-shell-linux64/chrome-headless-shell"

def _get(url, timeout=20):
    import urllib.request
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept-Language": "de-DE,de;q=0.9,en;q=0.8"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read().decode("utf-8", errors="replace")

def bing_search(query, n=10):
    url = "https://www.bing.com/search?q=" + quote_plus(query) + "&count=" + str(max(n, 10))
    page = _get(url)
    results = []
    # b_algo blocks: <h2><a href="URL" ...>TITLE</a></h2> ... <p>SNIPPET</p>
    for block in re.findall(r'<li class="b_algo".*?</li>', page, re.S):
        m = re.search(r'<h2[^>]*>\s*<a[^>]*href="([^"]+)"[^>]*>(.*?)</a>', block, re.S)
        if not m:
            continue
        href, title = m.group(1), re.sub(r"<[^>]+>", "", m.group(2))
        href = html.unescape(href)
        # unwrap bing redirect links
        if "bing.com/ck/a" in href:
            qs = parse_qs(urlparse(href).query)
            if "u" in qs:
                import base64
                u = qs["u"][0]
                if u.startswith("a1"):
                    try:
                        href = base64.urlsafe_b64decode(u[2:] + "===").decode()
                    except Exception:
                        pass
        sn = re.search(r"<p[^>]*>(.*?)</p>", block, re.S)
        snippet = re.sub(r"<[^>]+>", "", sn.group(1)) if sn else ""
        results.append((html.unescape(title).strip(), href, html.unescape(snippet).strip()))
        if len(results) >= n:
            break
    return results

def fetch_page(url, max_chars=8000):
    """Readable text of a page. Tries chromium headless shell first (JS-safe), falls back to requests."""
    try:
        out = subprocess.run(
            [SHELL, "--headless", "--disable-gpu", "--no-sandbox", "--dump-dom", "--virtual-time-budget=8000", url],
            capture_output=True, timeout=60)
        dom = out.stdout.decode("utf-8", errors="replace")
        if len(dom) > 500:
            text = re.sub(r"<(script|style)[^>]*>.*?</\1>", " ", dom, flags=re.S)
            text = re.sub(r"<[^>]+>", " ", text)
            text = html.unescape(re.sub(r"\s+", " ", text)).strip()
            return text[:max_chars]
    except Exception:
        pass
    page = _get(url)
    text = re.sub(r"<(script|style)[^>]*>.*?</\1>", " ", page, flags=re.S)
    text = re.sub(r"<[^>]+>", " ", text)
    return html.unescape(re.sub(r"\s+", " ", text)).strip()[:max_chars]

if __name__ == "__main__":
    args = sys.argv[1:]
    if args and args[0] == "--fetch":
        print(fetch_page(args[1], int(args[2]) if len(args) > 2 else 8000))
    elif args:
        n = int(args[1]) if len(args) > 1 else 10
        for i, (t, u, s) in enumerate(bing_search(args[0], n), 1):
            print(f"{i}. {t}\n   {u}\n   {s[:220]}\n")
    else:
        print(__doc__)
