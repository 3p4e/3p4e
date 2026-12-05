#!/usr/bin/env python3
"""Local preview of v3: serves v3.html and v3/ from this folder and passes every other path to the live site, so the films,
i18n.js, index.html (the content source) and the API answer as they do in production. No secrets. Usage: dev_server.py [port]"""
import os, sys, ssl, urllib.request, urllib.error
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); LIVE = "https://bigdogma.tech"
TYPES = {".html": "text/html; charset=utf-8", ".css": "text/css; charset=utf-8", ".js": "application/javascript; charset=utf-8",
         ".woff2": "font/woff2", ".svg": "image/svg+xml", ".json": "application/json", ".txt": "text/plain; charset=utf-8"}
CTX = ssl.create_default_context(cafile=os.environ.get("SSL_CERT_FILE") or os.environ.get("REQUESTS_CA_BUNDLE") or None)
class H(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"
    def log_message(self, *a): pass
    def local(self, p):
        p = p.split("?")[0]
        if p == "/v3.html" or p.startswith("/v3/"):
            f = os.path.normpath(os.path.join(HERE, p.lstrip("/")))
            if f.startswith(HERE) and os.path.isfile(f): return f
        return None
    def relay(self, method):
        f = self.local(self.path)
        n = int(self.headers.get("Content-Length") or 0); body = self.rfile.read(n) if n else None
        if f and method == "GET":
            data = open(f, "rb").read(); self.send_response(200)
            self.send_header("Content-Type", TYPES.get(os.path.splitext(f)[1], "application/octet-stream"))
            self.send_header("Content-Length", str(len(data))); self.send_header("Cache-Control", "no-store"); self.end_headers(); self.wfile.write(data); return
        req = urllib.request.Request(LIVE + self.path, data=body, method=method)
        for k in ("Range", "Content-Type", "Cookie", "Accept", "Accept-Language"):
            if self.headers.get(k): req.add_header(k, self.headers[k])
        req.add_header("User-Agent", "v3-dev-preview")
        try: r = urllib.request.urlopen(req, timeout=60, context=CTX)
        except urllib.error.HTTPError as e: r = e
        except Exception as e:
            self.send_response(502); self.send_header("Content-Length", "0"); self.end_headers(); return
        data = r.read(); self.send_response(r.status if hasattr(r, "status") else r.code)
        for k, v in r.headers.items():
            kl = k.lower()
            if kl in ("content-type", "content-range", "accept-ranges", "cache-control", "content-disposition"): self.send_header(k, v)
            if kl == "set-cookie": self.send_header(k, v.replace("; Secure", "").replace("; Domain=bigdogma.tech", ""))
        self.send_header("Content-Length", str(len(data))); self.end_headers()
        try: self.wfile.write(data)
        except BrokenPipeError: pass
    def do_GET(self): self.relay("GET")
    def do_POST(self): self.relay("POST")
    def do_HEAD(self): self.relay("GET")
if __name__ == "__main__":
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8733
    print("v3 preview on http://localhost:%d/v3.html" % port, flush=True); ThreadingHTTPServer(("127.0.0.1", port), H).serve_forever()
