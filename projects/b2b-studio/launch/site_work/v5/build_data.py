#!/usr/bin/env python3
"""Build v5/data/*.json from the live classic page (film catalogue, image-to-video pairs, build-up timelapses, packages, FAQ)
and its i18n.js (all 8 languages), plus a clip list for the background playlist.
  python3 build_data.py <classic.html> <i18n.js> <media_ls.txt>
Nothing is invented here: every title, caption, FAQ answer and package line is the studio's existing text."""
import re, json, sys, pathlib, html
classic, i18n, ls = [pathlib.Path(a) for a in sys.argv[1:4]]
out = pathlib.Path(__file__).parent / 'data'; out.mkdir(exist_ok=True)
s = classic.read_text(encoding='utf-8')
I = json.loads(re.search(r'window\.BD_I18N=(\{.*\});?\s*$', i18n.read_text(encoding='utf-8'), re.S).group(1)) if False else None
raw = i18n.read_text(encoding='utf-8'); a = raw.index('{'); I = json.JSONDecoder().raw_decode(raw[a:])[0]
LANGS = ['mk', 'en', 'sq', 'sr', 'hr', 'sl', 'bg', 'zh']
def strip_v(u): return u.split('?')[0]

# ---- film catalogue (the classic gallery grid) ----
grid = s
films = []; seen = set()
for m in re.finditer(r'<li class="fc[^"]*" data-c="([^"]+)"><a href="([^"]+)" data-film="([^"]+)">(.*?)</li>', grid, re.S):
    c, src, fid, body = m.groups()
    if fid in seen: continue
    seen.add(fid)
    poster = re.search(r'<img src="([^"]+)"', body).group(1)
    ty = re.search(r'class="ct" data-i="([^"]+)"', body); du = re.search(r'class="du">([^<]+)<', body)
    films.append({'id': fid, 'c': c, 's': '/' + src, 'p': '/' + poster, 'ty': ty.group(1) if ty else '', 'du': du.group(1) if du else ''})
chips = re.findall(r'<button type="button" class="chip" data-c="([^"]+)"[^>]*><span data-i="([^"]+)">[^<]*</span> <b>(\d+)</b>', s)
cats = [{'k': c, 'i': k, 'n': int(n)} for c, k, n in chips if c != 'all']
print('films', len(films), 'cats', len(cats))

# ---- image -> video pairs ----
pairs = []
for m in re.finditer(r'<li class="pair rv">(.*?)</li>', s, re.S):
    b = m.group(1)
    pairs.append({'img': '/' + re.search(r'<img src="([^"]+)"', b).group(1), 'vid': '/' + re.search(r'data-loop="([^"]+)"', b).group(1),
                  'poster': '/' + re.search(r'poster="([^"]+)"', b).group(1),
                  't': re.search(r'data-i="(i2v\.[^"]+\.t)"', b).group(1), 'p': re.search(r'data-i="(i2v\.[^"]+\.p)"', b).group(1)})
print('pairs', len(pairs))

# ---- build-up timelapses ----
builds = []
b0 = s.index('id="buildup"'); b1 = s.index('</section>', b0); bsec = s[b0:b1]
tabs = re.findall(r'<button type="button" role="tab" id="bt-([a-z]+)"[^>]*data-i="([^"]+)"', bsec)
for key, ti in tabs:
    v0 = bsec.index(f'id="bv-{key}"'); nxt = bsec.find('class="bview"', v0 + 10); v = bsec[v0: nxt if nxt > 0 else len(bsec)]
    st = []
    for m in re.finditer(r'<button type="button" data-kf="([^"]+)" data-clip="([^"]+)"[^>]*><img src="([^"]+)".*?data-i="([^"]+)"', v, re.S):
        st.append({'kf': '/' + m.group(1), 'clip': '/' + m.group(2), 'th': '/' + m.group(3), 'i': m.group(4)})
    builds.append({'k': key, 'i': ti, 'stages': st})
print('builds', [(b['k'], len(b['stages'])) for b in builds])

# ---- packages ----
p0 = s.index('class="plans bundles ranks"'); p1 = s.index('</div> <p class="terms', p0) if '</div> <p class="terms' in s[p0:] else s.index('<p class="terms', p0)
ranks = []
for m in re.finditer(r'<article class="plan sm rk rv" data-pkg="([^"]+)" data-rank="([^"]+)">(.*?)</article>', s[p0:], re.S):
    pkg, rank, body = m.groups()
    ranks.append({'pkg': pkg, 'rank': rank, 'n': re.search(r'class="rks" data-i="([^"]+)"', body).group(1), 'l': re.findall(r'<span data-i="(rk\.[a-z]+\.l\d+)"', body)})
print('ranks', [r['pkg'] for r in ranks])
nfaq = len(re.findall(r'<details class="rv"><summary><span data-i="q\d+"', s)); print('faq', nfaq)

# ---- background playlist: every light clip the site already hosts ----
txt = ls.read_text(encoding='utf-8').split('---JPG')[0]
playlist = []
for line in txt.splitlines():
    line = line.strip()
    if line.endswith('.mp4') and (line.startswith('g/') or line.startswith('lite480/intro/')):
        base = line[:-4]
        playlist.append('/media/' + line)
playlist.append('/media/hero.mp4')
print('playlist', len(playlist))

(out / 'catalog.json').write_text(json.dumps({'cats': cats, 'films': films, 'pairs': pairs, 'builds': builds, 'ranks': ranks, 'faq': nfaq, 'playlist': playlist}, ensure_ascii=False, separators=(',', ':')), encoding='utf-8')

# ---- per-language strings ----
need_keys = set()
for f in films: need_keys |= {f['id'] + '.t', f['id'] + '.l', f['ty']}
for c in cats: need_keys.add(c['i'])
for p in pairs: need_keys |= {p['t'], p['p']}
for b in builds:
    need_keys.add(b['i']); need_keys |= {st['i'] for st in b['stages']}
for r in ranks: need_keys |= {r['n'], *r['l']}
for i in range(1, nfaq + 1): need_keys |= {f'q{i}', f'a{i}'}
need_keys |= {'i2v.e', 'i2v.h', 'i2v.p', 'i2v.img', 'i2v.vid', 'i2v.prompt', 'bu.e', 'bu.h', 'bu.p', 'bu.pause', 'bu.play', 'bu.steps', 'bu.tabs', 'faq.e', 'faq.h',
              'nav.work', 'nav.how', 'nav.price', 'nav.faq', 'price.e', 'price.h', 'price.p', 'rk.market', 'rk.loading', 'rk.cta', 'rk.std', 'price.terms', 'work.play', 'ai.note', 'work.e', 'work.h', 'work.p', 'cc.all', 'ft.ai'}
for l in LANGS:
    d = I[l]; o = {k: d[k] for k in sorted(need_keys) if k in d}
    miss = [k for k in need_keys if k not in d]
    (out / f'i18n_{l}.json').write_text(json.dumps(o, ensure_ascii=False, separators=(',', ':')), encoding='utf-8')
    print(l, len(o), 'missing', len(miss), miss[:6], (out / f'i18n_{l}.json').stat().st_size // 1024, 'KB')
