#!/usr/bin/env python3
"""Find speech and its language in every unique audio stream on the pitch pages and the studio site (owner rule 2026-12-24: no speech in any language; the script's own English / not English split is outdated).
Runs ON the Mumbai host (uses the NVIDIA NIM key from the offer .env like vqa.py; the key is never printed). Resumable.
  speech_scan.py <scan.json from the audio inventory> <out.jsonl>
One 14 s clip per stream (a second clip at mid-film when the first has no speech). Language names from the model are a guide: Macedonian is often
reported as Bulgarian or Ukrainian, which is fine for the rule (English / not English)."""
import sys, json, os, base64, subprocess, time, urllib.request
sys.path.insert(0, "/opt/bd_work/vqa"); import vqa
K = vqa.key(); URL = "https://integrate.api.nvidia.com/v1/chat/completions"; MODEL = vqa.M2
Q = 'Listen to this audio. Is a human voice speaking (voice-over, dialogue, singing words)? Music or sound effects alone mean no. Answer ONLY JSON: {"speech":true|false,"language":"","first_words":""}'
def clip(src, s, d=14):
    o = "/tmp/_sc.mp3"; subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(s), "-t", str(d), "-i", src, "-vn", "-ac", "1", "-ar", "16000", "-b:a", "48k", o], check=True); return o
def ask(path):
    b = base64.b64encode(open(path, "rb").read()).decode()
    body = {"model": MODEL, "max_tokens": 300, "temperature": 0, "messages": [{"role": "user", "content": [{"type": "text", "text": Q}, {"type": "audio_url", "audio_url": {"url": "data:audio/mpeg;base64," + b}}]}]}
    for k in range(3):
        try:
            r = urllib.request.Request(URL, json.dumps(body).encode(), {"Authorization": "Bearer " + K, "Content-Type": "application/json"})
            c = json.loads(urllib.request.urlopen(r, timeout=120).read())["choices"][0]["message"].get("content")
            if c: return c
        except Exception as e: time.sleep(5)
        time.sleep(2)
    return None
def parse(t):
    try: return json.loads(t[t.index("{"):t.rindex("}") + 1])
    except Exception: return None
S = json.load(open(sys.argv[1]))["streams"]; out = sys.argv[2]; done = {json.loads(l)["a"] for l in open(out)} if os.path.exists(out) else set()
f = open(out, "a")
for a, e in S.items():
    if a in done: continue
    p = e["paths"][0]
    try: d = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p], capture_output=True, text=True).stdout)
    except Exception: continue
    res = []
    for off in ([min(3, d * .1)] + ([d * .5] if d > 22 else [])):
        r = parse(ask(clip(p, off)) or ""); res.append(r); time.sleep(1.8)
        if r and r.get("speech"): break
    sp = [r for r in res if r and r.get("speech")]
    f.write(json.dumps({"a": a, "path": p, "n_paths": len(e["paths"]), "speech": bool(sp), "lang": (sp[0].get("language") if sp else ""), "words": (sp[0].get("first_words", "")[:60] if sp else ""), "unsure": any(r is None for r in res)}, ensure_ascii=False) + "\n"); f.flush()
print("SPEECH_SCAN_DONE")
