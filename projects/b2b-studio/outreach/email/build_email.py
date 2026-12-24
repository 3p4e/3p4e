#!/usr/bin/env python3
"""Build a BIG DOGMA v3 email from a spec: assets (animated banner, 3D headings), HTML + plain text, a full .eml, and preview screenshots.
Nothing is sent. usage:
  build_email.py <spec.json> <out dir> [--assets cid|hosted] [--media DIR (logo videos, default: download)] [--no-preview]
spec.json = the content dict of bd_email_v3.render, with these differences (paths are relative to the spec file):
  hero = {title, alt?, href?}            -> make_hero.py builds hero.gif (title baked in, in the email language)
  headings = [{text, w?, size?}]          -> heading.mjs builds a 3D heading png each
  films = [{title, meta, thumb (jpg), file (mp4 to attach), href?}]
  mail = {from, to, cc, subject, in_reply_to?, references?}   (private data: keep the spec outside the repo; see example_spec.json)
Outputs in <out>: email.html (preview, images as files), email.txt, email.eml (final, images embedded, films attached), preview_*.png, assets/
Needs ffmpeg, node + playwright (PLAYWRIGHT_PATH), Pillow not required."""
import argparse, json, mimetypes, os, re, subprocess, sys, shutil, email.utils
from email.message import EmailMessage

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import bd_email_v3 as V3

MOTION = os.path.join(HERE, "motion")


def sh(cmd, **kw):
    return subprocess.run(cmd, check=True, **kw)


def build_assets(spec, base, out, media):
    A = os.path.join(out, "assets"); os.makedirs(A, exist_ok=True)
    env = dict(os.environ)
    c = dict(spec)
    h = spec["hero"]; gif = os.path.join(A, "hero.gif")
    cmd = [sys.executable, os.path.join(MOTION, "make_hero.py"), "--title", h["title"], "--out", gif]
    if media: cmd += ["--media", media]
    if h.get("scenes"): cmd += ["--scenes", "--cuts", h["scenes"], "--seg", str(h.get("seg", 1.0)), "--fade", str(h.get("fade", 0.4))] + (["--bd-film", os.path.join(base, h["src"])] if h.get("src") else [])   # BD showreel scene start seconds, e.g. winery: "21.35,22.6,23.85"
    sh(cmd, env=env, stdout=subprocess.DEVNULL)
    c["hero"] = dict(file=gif, alt=h.get("alt") or h["title"], href=h.get("href"))
    if spec.get("bg"):   # looping scenes behind the whole text area (scrolls with the text; see motion/make_bg.py)
        g = spec["bg"]; bgp = os.path.join(A, "bg.gif")
        sh([sys.executable, os.path.join(MOTION, "make_bg.py"), "--out", bgp, "--cuts", g["scenes"], "--seg", str(g.get("seg", 0.6)), "--fade", str(g.get("fade", 0.4)), "--h", str(g.get("h", 900))] + (["--src", os.path.join(base, g["src"])] if g.get("src") else []), env=env, stdout=subprocess.DEVNULL)
        c["bg"] = dict(file=bgp)
    hs = []
    for i, x in enumerate(spec.get("headings", [])):
        p = os.path.join(A, f"h{i + 1}.png"); w = x.get("w", 536)
        sh(["node", os.path.join(MOTION, "heading.mjs"), x["text"], p, "--w", str(w), "--size", str(x.get("size", 34))], env=env, stdout=subprocess.DEVNULL)
        pl = os.path.join(A, f"h{i + 1}_light.png")
        sh(["node", os.path.join(MOTION, "heading.mjs"), x["text"], pl, "--w", str(w), "--size", str(x.get("size", 34)), "--light"], env=env, stdout=subprocess.DEVNULL)
        hs.append(dict(file=p, file_light=pl, alt=x["text"], w=w))
    c["headings"] = hs
    films, atts = [], []
    for f in spec.get("films", []):
        th = os.path.join(base, f["thumb"]); t2 = os.path.join(A, os.path.basename(th))
        from PIL import Image                      # every card gets the same 16:10 crop, so a 9:16 film does not make its card taller than the others
        im = Image.open(th).convert("RGB"); r = 16 / 10; w, h = im.size
        cw, ch = (w, int(w / r)) if w / h < r else (int(h * r), h)
        im.crop(((w - cw) // 2, (h - ch) // 2, (w - cw) // 2 + cw, (h - ch) // 2 + ch)).resize((600, 375)).save(t2, quality=88)
        item = dict(title=f["title"], meta=f.get("meta", ""), img=t2, href=f.get("href"))
        if f.get("file"):
            item["attach"] = os.path.basename(f["file"]); atts.append(dict(path=os.path.join(base, f["file"]), filename=os.path.basename(f["file"])))
        films.append(item)
    c["films"], c["attachments"] = films, atts
    return c


def build_eml(c, mail, html, text, parts):
    m = EmailMessage()
    m["From"], m["To"], m["Subject"] = mail["from"], ", ".join(mail["to"]), mail["subject"]
    if mail.get("cc"): m["Cc"] = ", ".join(mail["cc"])
    m["Date"] = email.utils.formatdate(localtime=False); m["Message-ID"] = email.utils.make_msgid(domain="bigdogma.tech")
    if mail.get("in_reply_to"): m["In-Reply-To"] = mail["in_reply_to"].strip(); m["References"] = (mail.get("references") or mail["in_reply_to"]).strip()
    m.set_content(text); m.add_alternative(html, subtype="html")
    html_part = m.get_payload()[1]
    for p in parts:
        if p.get("attachment"):
            continue
        mt, st = p["mime"].split("/")
        html_part.add_related(open(p["path"], "rb").read(), maintype=mt, subtype=st, cid=f"<{p['cid']}>", filename=p["filename"], disposition="inline")
    for p in parts:
        if p.get("attachment"):
            ct = mimetypes.guess_type(p["filename"])[0] or "application/octet-stream"; mt, st = ct.split("/")
            m.add_attachment(open(p["path"], "rb").read(), maintype=mt, subtype=st, filename=p["filename"])
    return m


def previews(html_path, out):
    js = f"""const {{ chromium }} = require(process.env.PLAYWRIGHT_PATH || 'playwright');
(async () => {{ const b = await chromium.launch({{ args: ['--no-sandbox'] }});
for (const [name, w, scheme] of [['desktop', 760, 'dark'], ['mobile', 390, 'dark'], ['light', 760, 'light']]) {{
  const p = await b.newPage({{ viewport: {{ width: w, height: 900 }}, colorScheme: scheme, deviceScaleFactor: 1 }});
  await p.goto('file://{html_path}'); await p.waitForTimeout(600);
  await p.screenshot({{ path: '{out}/preview_' + name + '.png', fullPage: true }}); await p.close(); }}
await b.close(); }})();"""
    open(os.path.join(out, "_prev.cjs"), "w").write(js)
    sh(["node", os.path.join(out, "_prev.cjs")]); os.remove(os.path.join(out, "_prev.cjs"))


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("spec"); a.add_argument("out"); a.add_argument("--assets", default="cid", choices=["cid", "hosted"]); a.add_argument("--media"); a.add_argument("--no-preview", action="store_true")
    o = a.parse_args()
    base = os.path.dirname(os.path.abspath(o.spec)); spec = json.load(open(o.spec, encoding="utf-8")); os.makedirs(o.out, exist_ok=True)
    c = build_assets(spec, base, os.path.abspath(o.out), o.media)
    html, text, parts = V3.render(c, assets=o.assets)
    open(os.path.join(o.out, "email.txt"), "w", encoding="utf-8").write(spec["mail"]["subject"] + "\n\n" + text + "\n")
    eml = build_eml(c, spec["mail"], html, text, parts)
    open(os.path.join(o.out, "email.eml"), "wb").write(bytes(eml))
    prev = html
    for p in parts:   # preview page: point cid references at the files
        if p.get("cid"): prev = prev.replace("cid:" + p["cid"], "file://" + os.path.abspath(p["path"]))
    pp = os.path.abspath(os.path.join(o.out, "email.html")); open(pp, "w", encoding="utf-8").write(prev)
    if not o.no_preview: previews(pp, os.path.abspath(o.out))
    size = os.path.getsize(os.path.join(o.out, "email.eml")) / 1e6
    print(f"built {o.out}: email.eml {size:.1f} MB, {len([p for p in parts if not p.get('attachment')])} embedded images, {len([p for p in parts if p.get('attachment')])} attachments")
    if size > 20: print("WARNING: over 20 MB; many providers reject above 25 MB. Compress the films.")


if __name__ == "__main__":
    main()
