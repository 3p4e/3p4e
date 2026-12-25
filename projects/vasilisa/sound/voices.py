#!/usr/bin/env python3
"""Record the 21 lines of plan.json with Gemini TTS, 2+ takes each, keep the take whose words match and that fits its room.   voices.py [line numbers]"""
import base64, difflib, json, os, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
import gemini
R = os.path.dirname(os.path.abspath(__file__)); W = os.path.join(R, "../work/sound/voice"); os.makedirs(W, exist_ok=True)
CAST = {"N": ("Sulafat", "Warm, unhurried storyteller by the fire, native Macedonian, quiet and intimate"), "M": ("Vindemiatrix", "Very quiet, tender, tired, close to a whisper, clear words, native Macedonian"),
        "S": ("Kore", "Cold, haughty order, native Macedonian"), "V": ("Leda", "Young girl, shy and frightened but polite, native Macedonian"),
        "B": ("Gacrux", "Very old woman, low, dry, raspy, amused, native Macedonian"), "T": ("Charon", "A tsar full of wonder, calm and clear, speaking at normal volume, every word distinct, native Macedonian")}
L = json.load(open(f"{R}/plan.json"))["lines"]
wd = lambda s: re.sub(r"[^\w\s]", " ", s.lower().replace("ѝ", "и")).split()
def take(i, k):
    l = L[i]; v, st = CAST[l["who"]]; st += ", every word distinct" if i in (14, 16) else ""; f = f"{W}/{i:02d}_{l['who']}_{k}.wav"
    if not os.path.exists(f):
        r = gemini.call("gemini-3.8-flash-tts", {"contents": [{"role": "user", "parts": [{"text": l["mk"], "speech_metadata": {"style": st}}]}], "generationConfig": {"responseModalities": ["AUDIO"], "speechConfig": {"voiceConfig": {"voice": v}}}})
        a, m = gemini.audio(r); open(f + ".raw", "wb").write(a)
        fmt = [] if a[:4] == b"RIFF" else ["-f", "s16le", "-ar", "24000", "-ac", "1"]
        t = "silenceremove=start_periods=1:start_threshold=-45dB"
        subprocess.run(["ffmpeg", "-v", "error", "-y", *fmt, "-i", f + ".raw", "-af", f"{t},areverse,{t},areverse,loudnorm=I=-19:TP=-2:LRA=11,aresample=48000", "-ac", "1", f], check=True); os.remove(f + ".raw")
    d = os.path.getsize(f) / 96000
    h = gemini.parts(gemini.call("gemini-3.8-flash", {"contents": [{"parts": [{"inline_data": {"mime_type": "audio/wav", "data": base64.b64encode(open(f, "rb").read()).decode()}}, {"text": "Transcribe this speech exactly as spoken, in Macedonian Cyrillic. Output only the words."}]}]}))[0]["text"].strip()
    return dict(file=os.path.basename(f), dur=round(d, 2), match=round(difflib.SequenceMatcher(None, "".join(wd(l["mk"])), "".join(wd(h))).ratio(), 2), heard=h)
def line(i):
    l = L[i]; room = round(l["end"] - l["start"], 2); T = []
    for k in range(4):
        try: T.append(take(i, k))
        except Exception as e: T.append(dict(file=None, dur=99, match=0, heard=str(e)[:200]))
        if k and any(t["match"] >= .95 and t["dur"] <= room for t in T): break
    b = max(T, key=lambda t: (t["match"] >= .95) + (t["dur"] <= room) + t["match"] / 10)
    return dict(i=i, who=l["who"], room=room, tries=len(T), **b)
if __name__ == "__main__":
    ids = [int(a) for a in sys.argv[1:]] or range(len(L)); P = f"{W}/picked.json"; old = json.load(open(P)) if os.path.exists(P) else {}
    with ThreadPoolExecutor(6) as ex:
        for r in ex.map(line, ids):
            old[str(r["i"])] = r; print("OK " if r["match"] >= .95 and r["dur"] <= r["room"] else "LOOK", r["i"], r["who"], f"{r['dur']}/{r['room']}s", r["match"], r["heard"][:110], flush=True)
    json.dump(old, open(P, "w"), ensure_ascii=False, indent=1)
