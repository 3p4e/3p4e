#!/usr/bin/env python3
"""Give each film its own music track (owner approved 14 samples, 25 Dec 2026). Run on the server.
Picture stream is copied untouched; originals are kept by hardlink; ?v= tags are renewed. usage: remusic.py [--dry] [--rest /opt/bd_work/oldaud/map.json]
--rest: the films listed there (every other film that still carried the single bed) get a track by sector."""
import os, re, sys, glob, json, time, shutil, hashlib, subprocess, collections
ST = '/opt/stacks/bigdogma-site/site'; PI = '/opt/stacks/ai-studio-pitch/site'; TR = '/opt/bd_work/samples/long'
B = '/opt/bd_work/remusic_' + time.strftime('%Y%m%d_%H%M', time.gmtime()); DRY = '--dry' in sys.argv
PLAN = {  # track: films (neighbours in one sector get different tracks)
 'food_a_t1': 'food_1_story beverages_2_commercial wine_3_commercial',
 'alpine_a_t1': 'tourism_1_social tourism_4_commercial agro_1_story',
 'construction_a_t1': 'construction_5_story developer_5_story road_3_commercial',
 'industry_a_t1': 'energy_5_story industry_showreel_2_social logistics_4_explainer oled_3_commercial',
 'pharma_a_t1': 'pharma_5_story beauty_4_explainer',
 'hospital_a_t1': 'insurance_1_commercial beauty_1_commercial',
 'furniture_a_t1': 'interior_design_3_commercial office_fitout_3_commercial apartment_staging_4_commercial',
 'realestate_a_t1': 'apartment_staging_2_social developer_4_commercial',
 'retail_a_t1': 'retail_1_commercial store_fitout_3_commercial',
 'university_a_t1': 'it_1_story banking_5_story recruitment_5_explainer telecom_5_story',
 'autodealer_a_t1': 'automotive_5_story road_5_explainer oled_5_commercial',
 'family': 'tourism_2_story recruitment_6_story retail_7_explainer apartment_staging_5_story events_2_commercial',
 'luxury': 'developer_6_social textile_4_commercial oled_2_commercial tourism_5_commercial',
 'upbeat': 'food_4_commercial telecom_1_commercial retail_5_story product_launch_5_story oled_1_commercial tourism_7_explainer'}
TRACK = {'cf_' + f: t for t, v in PLAN.items() for f in v.split()}


RULES = [  # (name pattern, tracks used in turn)
 (r'food|vitaminka|tinex', ['food_a_t1', 'family']), (r'wine|jewel|yacht|spa', ['luxury', 'alpine_a_t1']),
 (r'galens|pharma|health|beauty', ['pharma_a_t1', 'hospital_a_t1']), (r'insurance|banking', ['hospital_a_t1', 'family']),
 (r'hotel|outdoor', ['alpine_a_t1', 'family']), (r'furniture|office|paint|tiles|fashion|renson', ['furniture_a_t1', 'luxury', 'realestate_a_t1']),
 (r'realestate|developer|celebic|marigona', ['realestate_a_t1', 'luxury', 'family']),
 (r'construction|steel|cement', ['construction_a_t1', 'industry_a_t1']),
 (r'industrial|logistics|dyness|makpetrol|filliers|povezava', ['industry_a_t1', 'construction_a_t1', 'upbeat']),
 (r'autonesi|evcharge|fv\d|routes', ['autodealer_a_t1', 'construction_a_t1', 'industry_a_t1', 'upbeat']),
 (r'university|education|recruitment|_it|tech|blueprint|sherpa', ['university_a_t1', 'upbeat']),
 (r'led|expo|product_launch|alliance', ['upbeat', 'luxury', 'retail_a_t1'])]
REST = sys.argv[sys.argv.index('--rest') + 1] if '--rest' in sys.argv else None
if REST:
    TRACK, used = {}, collections.Counter()
    for ps in json.load(open(REST)).values():
        name = os.path.basename(ps[0])[:-4]
        i, tr = next(((i, t) for i, (pat, t) in enumerate(RULES) if re.search(pat, name)), (99, ['family', 'upbeat']))
        TRACK[name] = tr[used[i] % len(tr)]; used[i] += 1

def digest(p, a='md5'):
    h = hashlib.new(a)
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''): h.update(b)
    return h.hexdigest()
def probe(p):
    r = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', p], capture_output=True, text=True, check=True)
    return float(r.stdout)
def vhash(p):
    return subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-map', '0:v', '-c', 'copy', '-f', 'md5', '-'], capture_output=True, check=True).stdout

def prepare():
    """Trim each track's silent tail and join it to itself, so no film meets a gap."""
    os.makedirs(TR, exist_ok=True)
    for t in PLAN:
        src = f'/opt/bd_work/samples/all/{t}.mp3'; d = probe(src)
        log = subprocess.run(['ffmpeg', '-hide_banner', '-i', src, '-af', 'silencedetect=n=-45dB:d=1.5', '-f', 'null', '-'], capture_output=True, text=True).stderr
        tail = [float(x) for x in re.findall(r'silence_start: ([\d.]+)', log) if float(x) > d / 2]
        end = (tail[0] - 2) if tail else d - 2
        a = f'[0:a]atrim=0:{end:.2f},asplit[x][y];[x][y]acrossfade=d=3[a]'
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', src, '-filter_complex', a, '-map', '[a]', '-b:a', '192k', f'{TR}/{t}.mp3'], check=True)
prepare()
mp4 = [p for root in (ST, PI) for p in glob.glob(root + '/**/*.mp4', recursive=True)]
size = collections.defaultdict(list)
for p in mp4: size[os.path.getsize(p)].append(p)
jobs = {}   # md5 -> (film id, all paths with these bytes)
def sources():
    if REST:
        for ps in json.load(open(REST)).values(): yield os.path.basename(ps[0])[:-4], ps[0]
    else:
        for fid in TRACK:
            for src in (f'{ST}/films/{fid}.mp4', f'{ST}/films/hunt/{fid}.mp4'): yield fid, src
for fid, src in sources():
        if not os.path.exists(src): continue
        m = digest(src)
        jobs[m] = (fid, [p for p in size[os.path.getsize(src)] if digest(p) == m])
print('tracks', dict(collections.Counter(TRACK[f] for f, _ in jobs.values())))
print('films', len({f for f, _ in jobs.values()}), 'distinct files', len(jobs), 'copies', sum(len(p) for _, p in jobs.values()))
if DRY: sys.exit()
os.makedirs(B + '/orig'); os.makedirs(B + '/pages'); new = {}; bad = []
for m, (fid, paths) in jobs.items():
    src = paths[0]; t = f'{TR}/{TRACK[fid]}.mp3'; out = f'{B}/{m}.new.mp4'
    try:
        d = probe(src); td = probe(t)
        start = max(0, min(10 if probe(f'/opt/bd_work/samples/all/{TRACK[fid]}.mp3') < 60 else 20, td - d))
        af = f'loudnorm=I=-16:TP=-1.5:LRA=7,afade=t=in:d=0.6,afade=t=out:st={d - 1.6:.3f}:d=1.6'
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', src, '-ss', f'{start:.2f}', '-stream_loop', '-1', '-i', t, '-filter_complex', f'[1:a]{af}[a]',
                        '-map', '0:v', '-map', '[a]', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '128k', '-ar', '48000', '-t', f'{d:.3f}', '-movflags', '+faststart', out],
                       check=True, capture_output=True, timeout=300)
        assert vhash(out) == vhash(src), 'picture changed'
        assert abs(probe(out) - d) < 0.2, 'duration changed'
    except Exception as e:
        bad.append((fid, str(e)[:120])); continue
    os.chmod(out, 0o644); os.link(src, f'{B}/orig/{m}.mp4'); tag = digest(out, 'sha256')[:10]
    for p in paths:
        os.link(out, p + '.tmp'); os.replace(p + '.tmp', p); new[p] = tag
    os.remove(out)
json.dump({'paths': new, 'orig': {m: p for m, (_, p) in jobs.items()}, 'track': TRACK}, open(B + '/manifest.json', 'w'))
# renew ?v= tags so browsers and the CDN fetch the new audio
def target(page, u):
    for h, root in (('https://bigdogma.tech/', ST), ('https://pitch.bigdogma.tech/', PI)):
        if u.startswith(h): return root + '/' + u[len(h):]
    if '://' in u: return None
    root = ST if page.startswith(ST) else PI
    return os.path.normpath(root + u if u.startswith('/') else os.path.join(os.path.dirname(page), u))
edited = tags = 0
for root in (ST, PI):
    for p in glob.glob(root + '/**/*', recursive=True):
        if not p.endswith(('.html', '.json', '.js')) or not os.path.isfile(p): continue
        c = open(p, errors='surrogateescape').read()
        def fix(x):
            global tags
            t = new.get(target(p, x.group(1)))
            if not t: return x.group(0)
            tags += 1; return x.group(1) + '?v=' + t
        n = re.sub(r'([^"\'()\s<>\\]+\.mp4)\?v=[0-9a-f]+', fix, c)
        if n != c:
            bk = B + '/pages' + p; os.makedirs(os.path.dirname(bk), exist_ok=True); shutil.copy2(p, bk)
            open(p + '.tmp', 'w', errors='surrogateescape').write(n); shutil.copymode(p, p + '.tmp'); os.replace(p + '.tmp', p); edited += 1
print('replaced paths', len(new), 'failed', bad, 'pages edited', edited, 'tags renewed', tags); print('DONE, backup', B)
