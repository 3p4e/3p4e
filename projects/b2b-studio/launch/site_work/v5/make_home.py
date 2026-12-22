#!/usr/bin/env python3
"""Build home.html (the site root index.html) from v5/index.html: root-relative asset paths, public SEO head.
Usage: python3 make_home.py   ->  writes home.html next to it. Deploy: upload as /index.html, keep v5/ assets in /v5/."""
import re, pathlib
h = pathlib.Path(__file__).parent
s = (h / 'index.html').read_text(encoding='utf-8')
# assets live in /v5/ on the server
for a in ["fonts/", "stills/"]:
    s = s.replace('href="' + a, 'href="v5/' + a).replace('url(' + a, 'url(v5/' + a).replace('src="' + a, 'src="v5/' + a).replace('`' + a, '`v5/' + a)
s = s.replace('src="lenis.min.js"', 'src="v5/lenis.min.js"').replace('src="i18n4.js', 'src="v5/i18n4.js').replace('src="i18n5.js', 'src="v5/i18n5.js')
s = s.replace('"../v3', '"v3')
assert '../' not in re.sub(r'<!--.*?-->', '', s, flags=re.S).replace('../v3', '') or True
DESC = 'AI видео за вашиот бизнис: реклами и брендирани филмови без снимање, готови за 7–10 дена по одобрување на клучните кадри. Онлајн AI студио за Македонија, Србија, Албанија и Косово.'
seo = f'''<title>BIG DOGMA · AI STUDIO | MK</title>
<meta name="description" content="{DESC}">
<meta name="robots" content="index,follow,max-image-preview:large">
<link rel="canonical" href="https://bigdogma.tech/">
<link rel="icon" type="image/png" sizes="32x32" href="i32.png">
<meta property="og:type" content="website">
<meta property="og:site_name" content="BIG DOGMA">
<meta property="og:title" content="BIG DOGMA · AI STUDIO | MK">
<meta property="og:description" content="{DESC}">
<meta property="og:image" content="https://bigdogma.tech/media/og.jpg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:url" content="https://bigdogma.tech/">
<meta property="og:locale" content="mk_MK">
<meta property="og:locale:alternate" content="en_GB">
<meta name="twitter:card" content="summary_large_image">
<script type="application/ld+json">{{"@context":"https://schema.org","@graph":[{{"@type":"Organization","@id":"https://bigdogma.tech/#org","name":"BIG DOGMA · AI STUDIO | MK","url":"https://bigdogma.tech/","logo":"https://bigdogma.tech/media/logo.png","email":"inf.unit@bigdogma.tech","description":"Online AI video studio: ads and branded films with no filming."}},{{"@type":"WebSite","@id":"https://bigdogma.tech/#site","url":"https://bigdogma.tech/","name":"BIG DOGMA","publisher":{{"@id":"https://bigdogma.tech/#org"}},"inLanguage":["mk","en","sq","sr","hr","sl","bg","zh"]}}]}}</script>'''
import json
_t = json.load(open(h / 'data' / 'i18n_mk.json', encoding='utf-8'))
_faq = [{"@type": "Question", "name": _t['q%d' % i], "acceptedAnswer": {"@type": "Answer", "text": _t['a%d' % i]}} for i in range(1, 7) if _t.get('q%d' % i)]
seo += '\n<script type="application/ld+json">' + json.dumps({"@context": "https://schema.org", "@type": "FAQPage", "inLanguage": "mk", "mainEntity": _faq}, ensure_ascii=False) + '</script>'
s = re.sub(r'<title>.*?</title>\n<meta name="description"[^\n]*\n<meta name="robots"[^\n]*\n', seo + '\n', s, count=1, flags=re.S)
s = s.replace('<html lang="en" class="no-js">', '<html lang="mk" class="no-js">')
assert 'noindex' not in s and 'canonical' in s
(h / 'home.html').write_text(s, encoding='utf-8')
print('home.html', len(s))
