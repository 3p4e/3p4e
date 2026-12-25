#!/usr/bin/env python3
"""One offline listening page from the voice test.  page.py VOX_DIR OUT.html      (VOX_DIR: audio by id, G_*.mp3 for the present Macedonian voice, lips_*.mp4; needs ffmpeg)"""
import base64, glob, html, json, os, subprocess, sys
D, OUT = sys.argv[1:3]; T = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "texts.json"))); V = T["voices"]; e = html.escape


def track(files):                                                    # files -> one mp3, 0.45 s pause between lines, even loudness
    files = [g[0] for f in files if (g := glob.glob(f"{D}/{f}.*"))]
    if not files: return ""
    f = "".join(f"[{i}]aresample=48000,apad=pad_dur=0.45[a{i}];" for i in range(len(files))) + "".join(f"[a{i}]" for i in range(len(files))) + f"concat=n={len(files)}:v=0:a=1,loudnorm=I=-18:TP=-2[o]"
    b = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", *sum((["-i", x] for x in files), []), "-filter_complex", f, "-map", "[o]", "-ac", "1", "-ar", "48000", "-b:a", "96k", "-f", "mp3", "-"], capture_output=True, check=True).stdout
    return f'<audio controls preload="none" src="data:audio/mpeg;base64,{base64.b64encode(b).decode()}"></audio>'


def pick(name, opts): return '<div class="pick" role="group" aria-label="Your verdict">' + "".join(f'<label><input type="radio" name="{e(name)}" value="{e(o)}"><span>{e(o)}</span></label>' for o in opts) + "</div>"
def card(t, sub, a, p): return f'<li><div class="hd"><b>{e(t)}</b><span>{e(sub)}</span></div>{a}{p}</li>'


ref = {v: f"ref_{v}" for v in V}
s1 = "".join(card(f"Voice {v}", d, track([ref[v]]), pick(f"1 Voice {v}", ["paid film", "maybe", "no"])) for v, d in V.items())
s2 = "".join(card(f"Voice {v}", "ten lines, made separately", track([f"{v}_ult{i}" for i in range(10)]), pick(f"2 Voice {v}", ["one person", "drifts"])) for v in V)
MK = ["seg01_0_narrator", "seg07_0_narrator", "seg08_0_narrator", "seg15_0_narrator", "seg18_4_narrator"]                  # blind: the key is in docs/SYNTHETIC_VOICES_VOXCPM
s3 = "".join(card(f"Sample {n}", "the same five sentences", track([f"{x}_{m}" for m in MK]), pick(f"3 Sample {n}", ["native", "foreign accent", "unusable"])) for n, x in (("X", "B"), ("Y", "G"), ("Z", "A")))
s5 = "".join(f'<li><div class="hd"><b>{t}</b><span>{d}</span></div><video controls preload="metadata" playsinline src="data:video/mp4;base64,{base64.b64encode(open(f"{D}/lips_{v}.mp4", "rb").read()).decode()}"></video>{pick("5 " + t, ["lips match", "slightly off", "wrong"])}</li>' for v, t, d in (("A", "Baker", "an earlier take of voice A"), ("B", "Mechanic", "voice B")))
s4 = "".join(card(f"Voice {v}", n, track([f"{v}_{l}{i}" for i in range(2)]), pick(f"4 {n} {v}", ["good", "weak"])) for l, n in (("de", "German"), ("el", "Greek"), ("tr", "Turkish")) for v in "AB")
open(OUT, "w").write(f"""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Voice audition</title><style>
:root{{color-scheme:light dark;--bg:#f6f4ef;--ink:#17171a;--mut:#63615b;--line:#dcd8ce;--card:#fff;--gold:#8a6100;--on:#f2c14e}}
@media(prefers-color-scheme:dark){{:root{{--bg:#0b0b0d;--ink:#f3f1ea;--mut:#a5a299;--line:#2b2b30;--card:#151518;--gold:#f2c14e}}}}
*{{box-sizing:border-box}}body{{margin:0;background:var(--bg);color:var(--ink);font:16px/1.55 system-ui,sans-serif}}main{{max-width:1000px;margin:auto;padding:36px 16px 110px}}
h1{{font-size:clamp(28px,5vw,42px);line-height:1.1;margin:0 0 10px}}h2{{font-size:22px;margin:44px 0 4px}}p{{max-width:68ch;color:var(--mut);margin:0 0 14px}}ul{{list-style:none;padding:0;margin:0;display:grid;gap:12px;grid-template-columns:repeat(auto-fill,minmax(290px,1fr))}}
li{{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:14px;display:flex;flex-direction:column;gap:10px}}.hd b{{display:block;font-size:17px}}.hd span{{color:var(--mut);font-size:14px}}audio{{width:100%;margin-top:auto}}video{{width:100%;border-radius:6px;background:#000}}.v{{grid-template-columns:repeat(auto-fill,minmax(min(100%,400px),1fr))}}
.pick{{display:flex;flex-wrap:wrap;gap:6px}}.pick input{{position:absolute;opacity:0}}.pick span{{display:block;border:1px solid var(--line);border-radius:99px;padding:6px 12px;font-size:14px;cursor:pointer}}.pick input:checked+span{{background:var(--on);color:#17171a;border-color:var(--on)}}.pick input:focus-visible+span{{outline:2px solid var(--gold);outline-offset:2px}}
.bar{{position:fixed;inset:auto 0 0;background:var(--card);border-top:1px solid var(--line);padding:12px 16px;display:flex;gap:14px;justify-content:center;align-items:center}}button{{background:var(--on);color:#17171a;border:0;border-radius:8px;padding:11px 18px;font:600 16px system-ui;cursor:pointer}}#n{{color:var(--mut);font-size:14px}}
</style></head><body><main><h1>Voice audition</h1><p>Six voices made from written descriptions with VoxCPM2. No real person was recorded or copied. Listen with headphones, choose, then copy your answers into the chat.</p>
<h2>1. Which voice belongs in a paid film?</h2><p>The frozen reference of each voice, all reading the same words.</p><ul>{s1}</ul>
<h2>2. Does it stay the same person?</h2><p>Ten advert lines, each made on its own and then joined.</p><ul>{s2}</ul>
<h2>3. Macedonian</h2><p>One of the three is the voice we use today. Which one is it, and are the other two usable?</p><ul>{s3}</ul>
<h2>4. German, Greek and Turkish</h2><p>These are on the list. Voices A and B only.</p><ul>{s4}</ul>
<h2>5. Speaking on camera</h2><p>Private test clips, not finished films. The people do not exist. Look only at the mouth.</p><ul class="v">{s5}</ul></main>
<div class="bar"><button type="button" id="c">Copy my answers</button><span id="n" role="status">0 answered</span></div><script>
const q=()=>[...document.querySelectorAll('input:checked')].map(x=>x.name+': '+x.value),n=document.getElementById('n');addEventListener('change',()=>n.textContent=q().length+' answered');
document.getElementById('c').onclick=async()=>{{const t=q().join('\\n');try{{await navigator.clipboard.writeText(t);n.textContent='Copied'}}catch(e){{prompt('Copy this text:',t)}}}};document.addEventListener('play',e=>document.querySelectorAll('audio,video').forEach(a=>a!==e.target&&a.pause()),true)</script></body></html>"""); print(OUT, os.path.getsize(OUT) // 1024, "KB")
