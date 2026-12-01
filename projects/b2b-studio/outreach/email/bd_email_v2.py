"""BIG DOGMA email design v2 ("cinematic"; owner 2026-11-30: the follow-up may look better than the first email, and the better
design becomes the house style). Same tokens, light-mode support, logos, signature and footer as bd_email; new layout:
full-width hero still with a play button (one tap to the private page), eyebrow + large headline, two short paragraphs,
a three-fact row, one button, a quieter P.S. with the polite way out, signature.
  html, text = render(c) with c = dict(lang, subject, preheader, eyebrow, headline, greeting, paras=[p1, p2], hero=dict(img, alt),
       facts=[(value, label)]*3, cta=dict(label, href), ps, closing, sign=dict(name, role), optout)"""
import bd_email as B
T, E = B.T, B.E

def hero(h, href):
    return (f'<tr><td style="padding:0;line-height:0;font-size:0"><a href="{E(href)}" style="text-decoration:none">'
            f'<img src="{E(h["img"])}" width="{T["w"]}" alt="{E(h["alt"])}" style="display:block;width:100%;max-width:{T["w"]}px;height:auto;border:0;'
            f'border-radius:14px 14px 0 0;color:{T["gold"]};font:700 16px {T["font"]}"></a></td></tr>')

def facts(F):
    cells = "".join(
        f'<td class="col xln" width="33%" valign="top" style="padding:14px 8px 0;border-top:1px solid {T["line"]}">'
        f'<p style="margin:0;font:700 22px/1.2 {T["font"]};color:{T["gold"]}" class="xgd">{E(v)}</p>'
        f'<p class="xmu" style="margin:4px 0 0;font:13px/1.35 {T["font"]};color:{T["mu"]}">{E(l)}</p></td>' for v, l in F)
    return f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="margin:6px 0 26px"><tr>{cells}</tr></table>'

def render(c):
    link = c["cta"]["href"]
    eyebrow = f'<p style="margin:0 0 10px;font:700 12px/1.2 {T["font"]};letter-spacing:.14em;color:{T["gold"]}" class="xgd">{E(c["eyebrow"])}</p>'
    head = f'<h1 class="xfg" style="margin:0 0 18px;font:700 28px/1.2 {T["font"]};color:{T["fg"]}">{E(c["headline"])}</h1>'
    body = "".join(B.para(p, link) for p in c["paras"])
    ps = f'<p class="xmu xln" style="margin:0 0 22px;padding-top:18px;border-top:1px solid {T["line"]};font:14px/1.6 {T["font"]};color:{T["mu"]}">{E(c["ps"])}</p>'
    inner = (eyebrow + head + B.para(c["greeting"]) + body + facts(c["facts"]) + B.button(c["cta"]["label"], link) + ps
             + f'<p class="xfg" style="margin:6px 0 10px;font:{T["size"]}/{T["lh"]} {T["font"]};color:{T["fg"]}">{E(c["closing"])}</p>' + B.signature(c["sign"]))
    pre = (f'<div style="display:none;max-height:0;overflow:hidden;opacity:0;color:transparent">{E(c["preheader"])}' + "&#847; &zwnj; " * 40 + '</div>')
    html, _ = B.render(dict(c, paras=[], films=[], note=None, greeting="", cta=c["cta"]))   # reuse the page shell (head/styles/footer)
    a = html.index('<tr><td class="in xcard"'); b = html.index('<tr><td class="xbg xft"', a)
    card = (f'<tr><td class="xcard" style="padding:0;background:{T["card"]};border-radius:14px;border:1px solid {T["line"]}">'
            f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0">{hero(c["hero"], link)}'
            f'<tr><td class="in" style="padding:28px {T["pad"]}px {T["pad"]}px">{inner}</td></tr></table></td></tr>')
    html = html[:a] + card + html[b:]
    html = html.replace(html[html.index('<div style="display:none;max-height:0'):html.index('</div>', html.index('<div style="display:none;max-height:0')) + 6], pre, 1)
    tx = [c["headline"], "", c["greeting"], ""] + [p.replace("{link}", link) for p in c["paras"]] + [""]
    tx += [f"{v} {l}" for v, l in c["facts"]] + ["", f'{c["cta"]["label"]}: {link}', "", c["ps"], "", c["closing"]]
    tx += [x for x in (c["sign"].get("name"), c["sign"].get("role")) if x] + ["BIG DOGMA · AI STUDIO | MK", "inf.unit@bigdogma.tech · bigdogma.tech", "", c["optout"]]
    return html, "\n".join(tx)
