"""BIG DOGMA email design v3 ("motion"; owner 23 Dec 2026). The house style for EVERY outbound email: pitches, follow-ups and replies.

What is new compared with v2:
  * hero = animated banner (GIF): the studio logo videos (gold, frost-fire, plasma, chrome) crossfade behind a 3D gold title (outreach/email/motion/make_hero.py)
  * section headings = the site's 3D chapter-title look as images (outreach/email/motion/heading.mjs), with alt text, real text everywhere else
  * delivery modes: assets="hosted" (images served from https://bigdogma.tech/email/motion/ , for bulk pitches) or assets="cid" (everything embedded in the
    message and the films attached, for replies to careful recipients who open no links)
What stays: 600 px dark card, light-mode support, bulletproof button, facts row, signature with the BD lockup, footer with the AI line and the opt-out.

Email clients cannot play video (Gmail, Outlook and Apple Mail strip <video>, CSS animation and scripts). The only moving picture that really plays is an animated GIF.
Outlook desktop shows frame 1 only, so frame 1 of the banner is always a finished still. Text is real text (readable with images off); only titles are images and each has alt text.

content = dict(lang, subject, preheader, greeting, paras=[p1, p2, ...], closing, sign=dict(name, role), optout,
      hero=dict(file=<gif path>, alt=<title>),
      headings=[dict(file=<png path>, alt=<text>, w=<css px>)]      # optional; first one is placed above the films block
      films=[dict(title, meta, img=<jpg path>, href=<url or None>, attach=<filename or None>)],   # optional
      facts=[(value, label)]*3 (optional), cta=dict(label, href) (mailto: is fine), ps (optional), attachments=[dict(path, filename)] (cid mode, the films))
html, text, parts = render(content, assets="hosted"|"cid")   # parts = [dict(cid, path, mime, filename)] to embed (cid mode) """
import os, html as _h
import bd_email as B
T, E = B.T, B.E
HOSTED = "https://bigdogma.tech/email/motion"


class Assets:
    """Maps a local file to the URL used in the HTML: a hosted URL, or a cid: reference that is also returned as an embedded part."""
    def __init__(self, mode):
        self.mode, self.parts, self._n = mode, [], 0

    def src(self, path):
        if path.startswith("http"):                       # already a hosted URL (e.g. a film thumbnail on the company's private page)
            return path
        if self.mode == "hosted":
            return f"{HOSTED}/{os.path.basename(path)}"
        self._n += 1
        cid = f"bd{self._n}-{os.path.basename(path)}".replace(" ", "_")
        mime = {"gif": "image/gif", "png": "image/png", "jpg": "image/jpeg", "jpeg": "image/jpeg"}[path.rsplit(".", 1)[-1].lower()]
        self.parts.append(dict(cid=cid, path=path, mime=mime, filename=os.path.basename(path)))
        return "cid:" + cid


def hero(h, A, href):
    img = (f'<img src="{E(A.src(h["file"]))}" width="{T["w"]}" alt="{E(h["alt"])}" '
           f'style="display:block;width:100%;max-width:{T["w"]}px;height:auto;border:0;border-radius:14px 14px 0 0;background:#000;color:{T["gold"]};font:700 20px {T["font"]}">')
    return (f'<tr><td style="padding:0;line-height:0;font-size:0;background:#000;border-radius:14px 14px 0 0">'
            + (f'<a href="{E(href)}" style="text-decoration:none">{img}</a>' if href else img) + '</td></tr>')


def heading(h, A):   # 3D title image (dark card) + a light-mode twin; the alt text carries the words
    w = h.get("w", 536)
    st = f'display:block;width:100%;max-width:{w}px;height:auto;border:0;color:{T["gold"]};font:700 24px {T["font"]}'
    dark = f'<img class="xdk" src="{E(A.src(h["file"]))}" width="{w}" alt="{E(h["alt"])}" style="{st}">'
    light = ""
    if h.get("file_light"):
        light = (f'<!--[if !mso]><!--><div class="xlt" style="display:none;max-height:0;overflow:hidden;mso-hide:all">'
                 f'<img src="{E(A.src(h["file_light"]))}" width="{w}" alt="{E(h["alt"])}" style="{st}"></div><!--<![endif]-->')
    return f'<p style="margin:0 0 12px;line-height:0;font-size:0">{dark}{light}</p>'


def film_cards(items, A):
    if not items:
        return ""
    n = 2 if len(items) == 4 else max(1, min(len(items), 3)); cw = f"{100 // n}%"; iw = (536 - 12 * n) // n
    cells = []
    for f in items:
        im = (f'<img src="{E(A.src(f["img"]))}" width="{iw}" alt="{E(f["title"])}" '
              f'style="display:block;width:100%;height:auto;border:0;border-radius:10px;background:#000">')
        if f.get("href"):
            im = f'<a href="{E(f["href"])}" style="text-decoration:none">{im}</a>'
        cells.append(f'<td class="col" width="{cw}" valign="top" style="padding:0 6px 16px">{im}'
                     f'<p class="xfg" style="margin:10px 0 0;font:700 15px/1.35 {T["font"]};color:{T["fg"]}">{E(f["title"])}</p>'
                     f'<p class="xmu" style="margin:2px 0 0;font:13px/1.4 {T["font"]};color:{T["mu"]}">{f.get("meta_html") or E(f.get("meta", ""))}'
                     + (f' &middot; {E(f["attach"])}' if f.get("attach") else "") + '</p></td>')
    cells += [f'<td class="col" width="{cw}" style="padding:0 6px"></td>'] * (-len(cells) % n)
    rows = "".join(f"<tr>{''.join(cells[i:i + n])}</tr>" for i in range(0, len(cells), n))
    return f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="margin:4px 0 24px">{rows}</table>'


def facts(F):
    cells = "".join(
        f'<td class="col xln" width="33%" valign="top" style="padding:14px 8px 0;border-top:1px solid {T["line"]}">'
        f'<p style="margin:0;font:700 22px/1.2 {T["font"]};color:{T["gold"]}" class="xgd">{E(v)}</p>'
        f'<p class="xmu" style="margin:4px 0 0;font:13px/1.35 {T["font"]};color:{T["mu"]}">{E(l)}</p></td>' for v, l in F)
    return f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="margin:6px 0 26px"><tr>{cells}</tr></table>'


def bundles(items):
    """Offer cards: [{name, price, lines:[...], tag?}] (3 per row). Prices come from offer/catalog.json for the recipient's market."""
    n = max(1, min(len(items), 3)); cw = f"{100 // n}%"; cells = []
    for b in items:
        hot = bool(b.get("tag")); bd = T["gold"] if hot else T["line"]
        tag = (f'<p style="margin:0 0 6px;font:700 11px/1 {T["font"]};letter-spacing:1px;color:{T["gold"]}" class="xgd">{E(b["tag"]).upper()}</p>' if hot else "")
        lines = "".join(f'<p class="xmu" style="margin:0 0 4px;font:13px/1.4 {T["font"]};color:{T["mu"]}">{E(x)}</p>' for x in b.get("lines", []))
        cells.append(f'<td class="col" width="{cw}" valign="top" style="padding:0 6px 12px"><table role="presentation" width="100%" cellpadding="0" cellspacing="0" '
                     f'style="border:1px solid {bd};border-radius:10px"><tr><td class="xov2" style="padding:14px 12px;background-color:rgba(255,255,255,0.04);border-radius:10px">{tag}'
                     f'<p class="xmu" style="margin:0;font:700 12px/1.2 {T["font"]};letter-spacing:1px;color:{T["mu"]}">{E(b["name"]).upper()}</p>'
                     f'<p style="margin:4px 0 10px;font:700 24px/1.1 {T["font"]};color:{T["gold"]}" class="xgd">{E(b["price"])}</p>{lines}</td></tr></table></td>')
    cells += [f'<td class="col" width="{cw}" style="padding:0 6px"></td>'] * (-len(cells) % n)
    rows = "".join(f"<tr>{''.join(cells[i:i + n])}</tr>" for i in range(0, len(cells), n))
    return f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="margin:4px 0 20px">{rows}</table>'


def render(c, assets="hosted"):
    A = Assets(assets)
    link = c["cta"]["href"]
    H = c.get("headings") or []
    inner = B.para(c["greeting"]) + "".join(B.para(p, link) for p in c["paras"][:1])
    if H:
        inner += heading(H[0], A)
    inner += film_cards(c.get("films"), A)
    if c.get("channel"):    # outlined secondary button, e.g. the YouTube channel
        inner += (f'<table role="presentation" cellpadding="0" cellspacing="0" style="margin:0 0 24px"><tr><td style="border-radius:999px;border:1px solid {T["gold"]}">'
                  f'<a href="{E(c["channel"]["href"])}" class="xgd" style="display:inline-block;padding:11px 22px;font:700 14px/1 {T["font"]};color:{T["gold"]};text-decoration:none;border-radius:999px">{E(c["channel"]["label"])} &rarr;</a></td></tr></table>')
    inner += "".join(B.para(p, link) for p in c["paras"][1:])
    if c.get("bundles"):
        if len(H) > 1:
            inner += heading(H[1], A)
        inner += bundles(c["bundles"])
    if c.get("facts"):
        inner += facts(c["facts"])
    inner += B.button(c["cta"]["label"], link)
    if c.get("ps"):
        inner += (f'<p class="xmu xln" style="margin:0 0 22px;padding-top:18px;border-top:1px solid {T["line"]};font:14px/1.6 {T["font"]};color:{T["mu"]}">{E(c["ps"])}</p>')
    inner += (f'<p class="xfg" style="margin:6px 0 10px;font:{T["size"]}/{T["lh"]} {T["font"]};color:{T["fg"]}">{E(c.get("closing", "Со почит,"))}</p>'
              + B.signature(c["sign"]))
    pre = (f'<div style="display:none;max-height:0;overflow:hidden;opacity:0;color:transparent">{E(c["preheader"])}' + "&#847; &zwnj; " * 40 + "</div>")
    html, _ = B.render(dict(c, paras=[], films=[], note=None, greeting="", cta=c["cta"]))          # reuse the shell: head, light-mode CSS, footer
    a = html.index('<tr><td class="in xcard"'); b = html.index('<tr><td class="xbg xft"', a)
    top = html.index("<tr><td class=\"xbg\" style=\"padding:6px 4px 20px")                          # drop the header lockup: the banner carries the logo
    html = html[:top] + html[a:]
    a = html.index('<tr><td class="in xcard"'); b = html.index('<tr><td class="xbg xft"', a)
    card = (f'<tr><td class="xcard" style="padding:0;background:{T["card"]};border-radius:14px;border:1px solid {T["line"]}">'
            f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0">{hero(c["hero"], A, c["hero"].get("href"))}'
            + (f'<tr><td class="xbgimg" background="{E(A.src(c["bg"]["file"]))}" style="padding:0;background-color:{T["card"]};background-image:url({E(A.src(c["bg"]["file"]))});background-size:cover;background-position:center top;background-repeat:no-repeat">'
               f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0"><tr><td class="in xov" style="padding:28px {T["pad"]}px {T["pad"]}px;background-color:rgba(11,11,13,0.80)">{inner}</td></tr></table></td></tr></table></td></tr>'
               if c.get("bg") else f'<tr><td class="in" style="padding:28px {T["pad"]}px {T["pad"]}px">{inner}</td></tr></table></td></tr>'))
    html = html[:a] + card + html[b:]
    i = html.index('<div style="display:none;max-height:0'); j = html.index("</div>", i) + 6
    html = html[:i] + pre + html[j:]
    tx = [c["hero"]["alt"], "", c["greeting"], ""] + [p.replace("{link}", link) for p in c["paras"][:1]] + [""]
    tx += [f'- {f["title"]} ({f.get("meta", "")})' + (f' [{f["attach"]}]' if f.get("attach") else "") + (f' {f["href"]}' if f.get("href") else "") for f in c.get("films", [])] + [""]
    if c.get("channel"):
        tx += [f'{c["channel"]["label"]}: {c["channel"]["href"]}', ""]
    tx += [p.replace("{link}", link) for p in c["paras"][1:]] + [""]
    tx += [f"{v}: {l}" for v, l in c.get("facts", [])] + ["", f'{c["cta"]["label"]}: {link}', ""] + ([c["ps"], ""] if c.get("ps") else [])
    tx += [c.get("closing", "Со почит,")] + [x for x in (c["sign"].get("name"), c["sign"].get("role")) if x]
    tx += ["BIG DOGMA · AI STUDIO | MK", "inf.unit@bigdogma.tech · bigdogma.tech", "", c["optout"]]
    if assets == "cid":     # signature logos: embed the brand files too, so nothing is fetched from the web
        for name in ("bd_logo_sig", "bd_logo_sig_light"):
            url = f"{B.ASSETS}/{name}.png"
            if url in html:
                html = html.replace(url, A.src(os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets", name + ".png")))
    A.parts += [dict(cid=None, path=B_["path"], mime="application/octet-stream", filename=B_["filename"], attachment=True) for B_ in c.get("attachments", [])]
    return html, "\n".join(tx), A.parts
