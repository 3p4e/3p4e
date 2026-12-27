"""Small Gemini REST helper: first key that works, no secrets printed."""
import base64, json, os, time, urllib.error, urllib.request
KEYS = ["BN_GEMINI_API", "EP_GEMINI_API", "UC_GEMINI_API"]
def call(model, body, timeout=300):
    last = None
    for rnd in range(3):
        for k in KEYS:
            if not os.environ.get(k): continue
            q = urllib.request.Request(f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent", json.dumps(body).encode(), {"x-goog-api-key": os.environ[k], "Content-Type": "application/json"})
            try: return json.load(urllib.request.urlopen(q, timeout=timeout))
            except urllib.error.HTTPError as e:
                last = f"{k} {e.code} {e.read().decode()[:300]}"
                if e.code == 400: raise RuntimeError(last)
            except OSError as e: raise RuntimeError(f"no answer, not repeated: {e}")
        time.sleep(20)
    raise RuntimeError(last)
def parts(r): return r["candidates"][0]["content"]["parts"]
def audio(r):
    for p in parts(r):
        if "inlineData" in p: return base64.b64decode(p["inlineData"]["data"]), p["inlineData"]["mimeType"]
    raise RuntimeError("no audio: " + str(r)[:300])
