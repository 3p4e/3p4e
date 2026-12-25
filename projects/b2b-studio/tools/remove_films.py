#!/usr/bin/env python3
"""Take films off the studio site and pitch pages. Pages and catalogues are backed up, films are moved (never deleted).
usage (on the server): remove_films.py <film_id>... [--dry]"""
import os, re, sys, json, glob, shutil, time, collections
ST = '/opt/stacks/bigdogma-site/site'; PI = '/opt/stacks/ai-studio-pitch/site'
B = '/opt/bd_work/removed_' + time.strftime('%Y%m%d_%H%M', time.gmtime())
DRY = '--dry' in sys.argv; IDS = [a for a in sys.argv[1:] if a != '--dry']
assert IDS and all(re.fullmatch(r'cf_[a-z0-9_]+', i) for i in IDS), 'give film ids'
alt = '|'.join(IDS)
MP4 = re.compile(r'(?<![\w-])(?:%s)\.mp4' % alt)
stats = collections.Counter(); left = []

def save(p, c):
    stats['files edited'] += 1
    if DRY: return
    bk = B + p; os.makedirs(os.path.dirname(bk), exist_ok=True); shutil.copy2(p, bk)
    t = p + '.tmp_rm'; open(t, 'w', errors='surrogateescape').write(c); shutil.copymode(p, t); os.replace(t, p)

def spans(c, tag):
    st = []; out = []
    for m in re.finditer(r'<(/?)%s\b[^>]*>' % tag, c):
        if not m.group(1): st.append(m.start())
        elif st: out.append((st.pop(), m.end()))
    return out

def catalogue(p):
    raw = open(p).read(); d = json.loads(raw); films = d.get('films')
    if not isinstance(films, list): return
    gone = [f for f in films if f.get('id') in IDS]
    if not gone: return
    d['films'] = [f for f in films if f.get('id') not in IDS]
    for cat in d.get('cats', []):
        if isinstance(cat, dict) and 'n' in cat: cat['n'] -= sum(f.get('c') == cat.get('k') for f in gone)
    if isinstance(d.get('cats'), list): d['cats'] = [c for c in d['cats'] if not (isinstance(c, dict) and c.get('n') == 0)]
    stats['catalogue entries'] += len(gone)
    sep = (',', ':') if '": ' not in raw[:400] else (', ', ': ')
    out = json.dumps(d, ensure_ascii=False, separators=sep); json.loads(out); save(p, out)

def page(p):
    o = c = open(p, errors='surrogateescape').read()
    if not re.search(alt, c): return
    while True:                                   # 1) cards on the page
        hit = None
        for m in MP4.finditer(c):
            for tag in ('li', 'figure'):
                cont = [(a, b) for a, b in spans(c, tag) if a <= m.start() < b]
                if cont: hit = min(cont, key=lambda x: x[1] - x[0]); break
            if hit: break
        if not hit: break
        c = c[:hit[0]] + c[hit[1]:]; stats['cards'] += 1
    obj = r'\{"id": ?"(?:%s)",(?:[^{}]|\{[^{}]*\})*\}' % alt   # 2) script data: whole objects, then plain list entries
    sole = r'"\w+": ?\["[^"<>\s]*%s[^"<>\s]*"\]' % MP4.pattern   # a list holding only this film goes with its key
    for pat in (sole + r', ?', r', ?' + sole, obj + r', ?', r', ?' + obj, obj, r'"[^"<>\s]*%s[^"<>\s]*", ?' % MP4.pattern, r', ?"[^"<>\s]*%s[^"<>\s]*"' % MP4.pattern):
        c, n = re.subn(pat, '', c); stats['script entries'] += n
    left.extend((os.path.basename(p), c[max(0, m.start() - 40):m.end()]) for m in MP4.finditer(c))
    if c != o: save(p, c)

for root in (ST, PI):
    for p in glob.glob(root + '/**/*.json', recursive=True):
        if p == ST + '/films/added.json':
            d = json.load(open(p)); n = len(d)
            for i in IDS: d.pop(i, None)
            if len(d) != n: stats['added.json ids'] += n - len(d); save(p, json.dumps(d, separators=(',', ':')))
        else: catalogue(p)
    for p in glob.glob(root + '/**/*.html', recursive=True): page(p)
for i in IDS:
    for x in (f'{ST}/films/{i}.mp4', f'{ST}/films/hunt/{i}.mp4'):
        if os.path.exists(x):
            stats['films moved'] += 1
            if not DRY: os.makedirs(os.path.dirname(B + x), exist_ok=True); os.rename(x, B + x)
print(dict(stats)); print('refs left', len(left), left[:5]); print('DRY' if DRY else 'DONE, backup ' + B)
