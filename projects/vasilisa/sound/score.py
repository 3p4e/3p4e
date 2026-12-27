#!/usr/bin/env python3
"""Whole-film score with Lyria 4, one request per take (about $0.10 each).   score.py 1 2 3"""
import os, sys
from concurrent.futures import ThreadPoolExecutor
import gemini
W = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../work/sound/score"); os.makedirs(W, exist_ok=True)
PROMPT = """Instrumental only, no vocals except wordless choir where written. One continuous orchestral film score for a Russian folk fairy tale, exactly 2 minutes 58 seconds, recorded live in a wooden hall. Acoustic instruments only. One recurring theme ties it together: a simple five-note lullaby, the doll's tune, always on a tiny celesta. Large contrasts between the scenes, with real silences.
[0:00 - 0:16] Snowy village, a dying mother. Solo cello and plucked gusli, slow, A minor. The celesta plays the doll's lullaby for the first time. Tender.
[0:16 - 0:20] The melody breaks off unfinished. One thin held note, almost silence.
[0:20 - 0:40] The cold stepfamily. Dry plucked strings and bassoon, polite and unfriendly, small and stiff.
[0:40 - 0:51] The dark forest is named. The plucking thins out into a low drone.
[0:51 - 0:54] Silence.
[0:54 - 1:07] A girl walks alone into the night forest. Low bowed drone, breathing low flutes, no melody.
[1:07 - 1:10] The doll glows: the celesta lullaby, very soft.
[1:10 - 1:20] A hut on giant chicken legs. Contrabassoon, wooden knocks, a crooked fiddle, sly and strange.
[1:20 - 1:26] Silence.
[1:26 - 1:37] The witch steps out. The crooked fiddle and contrabassoon return, heavier, menacing with a grin.
[1:37 - 1:53] Housework. A sly little dance on domra and balalaika that keeps getting faster.
[1:53 - 2:00] The dance stops at once. Glass tones shimmer, a skull's eyes light up.
[2:00 - 2:10] The girl returns with the fire. Slow pulse, low male choir humming, a long climb.
[2:10 - 2:14] Huge full-orchestra hit at 2:11, blinding light.
[2:14 - 2:18] Running strings, breathless, then falling away.
[2:18 - 2:32] A sunny city, a kind old seamstress. The doll's lullaby on a warm solo violin with strings, now in major, rising.
[2:32 - 2:44] A quiet stone palace hall. Soft strings in wonder.
[2:44 - 2:51] Wedding. The full theme with wordless choir, orchestra and bells, glorious.
[2:51 - 2:58] Ending. The celesta alone plays the five notes a last time and rings out."""
def one(k):
    r = gemini.call("lyria-4", {"contents": [{"parts": [{"text": PROMPT}]}], "generationConfig": {"responseModalities": ["AUDIO", "TEXT"], "responseFormat": {"audio": {"mimeType": "AUDIO_WAV"}}}}, 600)
    a, m = gemini.audio(r); f = f"{W}/score_{k}." + ("wav" if a[:4] == b"RIFF" else "mp3"); open(f, "wb").write(a)
    open(f"{W}/score_{k}.txt", "w").write("\n".join(p["text"] for p in gemini.parts(r) if "text" in p)); return f, len(a), m
def safe(k):
    try: return one(k)
    except Exception as e: return k, "FAILED", str(e)[:400]
if __name__ == "__main__":
    with ThreadPoolExecutor(3) as ex:
        for x in ex.map(safe, sys.argv[1:]): print(*x, flush=True)
