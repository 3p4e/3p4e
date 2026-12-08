# A4 offer PDF (reportlab) in the page language: dark header band, gold accents, itemised table, notes, terms, acceptance block, QR to the page.
import os, datetime
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib import colors
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import BaseDocTemplate, Frame, PageTemplate, Paragraph, Table, TableStyle, Spacer, KeepTogether
from reportlab.lib.styles import ParagraphStyle
from reportlab.graphics.barcode.qr import QrCodeWidget
from reportlab.graphics.shapes import Drawing
from xml.sax.saxutils import escape as X

HERE = os.path.dirname(os.path.abspath(__file__))
DARK = colors.HexColor("#0b0b0d"); GOLD = colors.HexColor("#f2c14e"); INK = colors.HexColor("#1b1b1f"); MUTE = colors.HexColor("#6b6b73"); LINE = colors.HexColor("#e4e0d6"); SOFT = colors.HexColor("#faf7ef")
FONT_DIRS = [os.environ.get("FONT_DIR", ""), os.path.join(HERE, "fonts"), "/usr/share/fonts/truetype/dejavu", "/usr/share/fonts/dejavu", "/usr/share/fonts/TTF",
             "/usr/share/fonts/truetype/wqy", "/usr/share/fonts/wqy-zenhei", "/usr/share/fonts/truetype/noto", "/usr/share/fonts/noto"]
def _find(*names):
    for d in FONT_DIRS:
        for n in names:
            p = os.path.join(d, n)
            if d and os.path.exists(p): return p
    raise FileNotFoundError("font not found: " + ", ".join(names))
_REG = {}
def fonts(lang):
    """(regular, bold) font names for the language; registers them once."""
    if lang == "zh":
        if "zh" not in _REG:
            p = _find("wqy-zenhei.ttc", "NotoSansCJK-Regular.ttc", "NotoSansSC-Regular.ttf")
            pdfmetrics.registerFont(TTFont("BDzh", p, subfontIndex=0) if p.endswith(".ttc") else TTFont("BDzh", p)); _REG["zh"] = 1
        return "BDzh", "BDzh"
    if "lat" not in _REG:
        pdfmetrics.registerFont(TTFont("BD", _find("DejaVuSans.ttf"))); pdfmetrics.registerFont(TTFont("BDb", _find("DejaVuSans-Bold.ttf"))); _REG["lat"] = 1
    return "BD", "BDb"

def money(n, lang):
    s = f"{abs(int(n)):,}"
    if lang == "fr": return ("−" if n < 0 else "") + s.replace(",", "\u202f") + " €"
    return ("−" if n < 0 else "") + "€" + (s if lang in ("en", "zh") else s.replace(",", "."))
def dfmt(d, lang):
    if lang == "fr": return d.strftime("%d/%m/%Y")
    return d.strftime("%Y-%m-%d") if lang in ("zh",) else d.strftime("%d.%m.%Y") if lang != "en" else d.strftime("%d %b %Y")

from reportlab.pdfgen import canvas as _canvas
class NumCanvas(_canvas.Canvas):
    """Two-pass canvas: writes "page x / y" in the footer once the page count is known."""
    def __init__(self, *a, **k): super().__init__(*a, **k); self._pages = []
    def showPage(self): self._pages.append((dict(self.__dict__), getattr(self, "_bd_footer", None))); self._startPage()
    def save(self):
        n = len(self._pages)
        for state, foot in self._pages:
            self.__dict__.update(state)
            if foot:
                x, y, txt, font = foot; self.setFont(font, 7.5); self.setFillColor(MUTE); self.drawRightString(x, y, f"{txt}{n}")
            super().showPage()
        super().save()

def render(path, cat, lang, offer):
    """offer: dict(number, issued (date), pkg_name, lines, total, quote_only, client{company,name,email,country,address,vat,phone,notes}, brief, page_url, include[])"""
    if lang not in cat["langs"]: lang = "en"
    T = cat["langs"][lang]["pdf"]; R, B = fonts(lang)
    W, H = A4; M = 16 * mm
    st = lambda **k: ParagraphStyle("s", fontName=k.pop("f", R), fontSize=k.pop("s", 9), leading=k.pop("l", 12.5), textColor=k.pop("c", INK), **k)
    p_n, p_b, p_m, p_h = st(), st(f=B), st(c=MUTE, s=8, l=11), st(f=B, s=10, l=13, c=INK, spaceBefore=5, spaceAfter=2)
    BUL = "· " if lang == "zh" else "• "
    issued = offer["issued"]; valid = issued + datetime.timedelta(days=cat.get("validity_days", 30))

    def header(c, doc):
        c.saveState()
        bh = 44 * mm if doc.page == 1 else 18 * mm
        c.setFillColor(DARK); c.rect(0, H - bh, W, bh, fill=1, stroke=0)
        c.setFillColor(GOLD); c.rect(0, H - bh - 1.2 * mm, W, 1.2 * mm, fill=1, stroke=0)
        # bd_logo_header.png = light letters for this dark band (bd_logo_header_light.png has dark letters: only for white backgrounds)
        logo = os.path.join(HERE, "assets", "bd_logo_header.png")
        if doc.page == 1:
            lw = 46 * mm; lh = lw * 164 / 432; ly = H - 9 * mm - lh          # logo top 9 mm below the page edge
            if os.path.exists(logo): c.drawImage(logo, M, ly, width=lw, height=lh, mask="auto")
            # the logo already carries "BIG DOGMA / AI STUDIO | MK": only the website (big, gold) and the contact line below it
            c.setFillColor(GOLD); c.setFont(B, 12); c.drawString(M, ly - 7 * mm, cat["site"])
            c.setFillColor(colors.HexColor("#d8d4c8")); c.setFont(R, 8); c.drawString(M, ly - 11.5 * mm, f'{T["studio"]} · {cat["email"]}')
            c.setFillColor(GOLD); c.setFont(B, 22); c.drawRightString(W - M, H - 17 * mm, T["title"])
            c.setFillColor(colors.white); c.setFont(B, 11); c.drawRightString(W - M, H - 24.5 * mm, offer["number"])
            c.setFont(R, 8.5); c.setFillColor(colors.HexColor("#d8d4c8"))
            c.drawRightString(W - M, H - 31 * mm, f'{T["date"]}: {dfmt(issued, lang)}')
            c.drawRightString(W - M, H - 35.5 * mm, f'{T["valid"]}: {dfmt(valid, lang)}')
        else:
            c.setFillColor(colors.white); c.setFont(B, 9); c.drawString(M, H - 11 * mm, f'{cat["brand"]} · {cat["site"]}')
            c.setFillColor(GOLD); c.drawRightString(W - M, H - 11 * mm, f'{T["title"]} {offer["number"]}')
        c.setFillColor(MUTE); c.setFont(R, 7.5)
        c.drawString(M, 9 * mm, f'{cat["brand"]} · {cat["site"]} · {cat["email"]}')
        c._bd_footer = (W - M, 9 * mm, f'{offer["number"]} · {T["page"]} {doc.page} {T.get("of", "/")} ', R)   # total pages filled in by NumCanvas
        c.setStrokeColor(LINE); c.setLineWidth(0.5); c.line(M, 13 * mm, W - M, 13 * mm)
        c.restoreState()

    doc = BaseDocTemplate(path, pagesize=A4, leftMargin=M, rightMargin=M, topMargin=52 * mm, bottomMargin=18 * mm,
                          title=f'{T["title"]} {offer["number"]}', author=cat["brand"], subject=offer["pkg_name"])
    f1 = Frame(M, 18 * mm, W - 2 * M, H - 52 * mm - 18 * mm, id="f1"); f2 = Frame(M, 18 * mm, W - 2 * M, H - 26 * mm - 18 * mm, id="f2")
    doc.addPageTemplates([PageTemplate(id="first", frames=[f1], onPage=header, autoNextPageTemplate="rest"), PageTemplate(id="rest", frames=[f2], onPage=header)])
    S = []
    cl = offer["client"]
    to = [f'<font name="{B}">{X(cl.get("company", ""))}</font>', X(cl.get("name", "")), X(cl.get("email", ""))]
    for k in ("address", "vat", "phone"):
        if cl.get(k): to.append(X(cl[k]))
    if cl.get("country"): to.append(X(cl["country"]))
    # issuer (owner 2026-11-28): online business, no city / address / registration numbers
    fr = [f'<font name="{B}">{X(cat["brand"])}</font>', X(cat.get("issuer", "")), X(cat["email"]), X(cat["site"])]
    box = lambda title, rows: [Paragraph(f'<font color="#b8860b">{X(title).upper()}</font>', st(f=B, s=7.5, l=10)), Spacer(1, 2)] + [Paragraph(r, p_n) for r in rows]
    t = Table([[box(T["from_"], fr), box(T["to"], to)]], colWidths=[(W - 2 * M) / 2] * 2)
    t.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"), ("BACKGROUND", (0, 0), (-1, -1), SOFT), ("BOX", (0, 0), (-1, -1), 0.5, LINE), ("LINEBEFORE", (1, 0), (1, 0), 0.5, LINE),
                           ("LEFTPADDING", (0, 0), (-1, -1), 9), ("TOPPADDING", (0, 0), (-1, -1), 8), ("BOTTOMPADDING", (0, 0), (-1, -1), 8)]))
    S += [t, Spacer(1, 10)]
    S.append(Paragraph(X(offer["pkg_name"]), st(f=B, s=14, l=18, spaceAfter=3)))
    # owner 2026-11-28: a package row lists what the package contains, inside the table (not as a separate line)
    in_row = bool(offer.get("include")) and any(l.get("kind") == "base" for l in offer["lines"])
    if offer.get("include") and not in_row and offer.get("mode") != "alacarte":
        S.append(Paragraph(f'<font color="#6b6b73">{X(T["incl"])}:</font> ' + X(" · ".join(offer["include"])), st(s=8.5, l=12, spaceAfter=6)))
    if offer.get("quote_only"):
        S.append(Paragraph(X(T["quote"]), st(f=B, s=10, c=colors.HexColor("#8a6a12"), spaceAfter=6)))
    # itemised table
    cw = [W - 2 * M - 16 * mm - 26 * mm - 28 * mm, 16 * mm, 26 * mm, 28 * mm]
    hdr = [Paragraph(f'<font color="#f2c14e">{X(h)}</font>', st(f=B, s=8.5, alignment=a)) for h, a in ((T["desc"], 0), (T["qty"], 1), (T["unit"], 2), (T["line"], 2))]
    rows = [hdr]
    for l in offer["lines"]:
        d = Paragraph(X(l["d"]), p_n)
        if in_row and l.get("kind") == "base":
            d = [Paragraph(X(l["d"]), st(f=B, s=9, l=12)), Paragraph(f'<font color="#6b6b73">{X(T["incl"])}:</font>', st(s=7.5, l=10, spaceBefore=2))] + \
                [Paragraph(("· " if lang == "zh" else "• ") + X(x), st(s=7.5, l=10, leftIndent=6, c=colors.HexColor("#3a3a40"))) for x in (offer["include"][:-1] + [y.strip() for y in offer["include"][-1].split("·") if y.strip()])]
        rows.append([d, Paragraph(str(l["q"]), st(alignment=1)), Paragraph(money(l["u"], lang), st(alignment=2)), Paragraph(money(l["a"], lang), st(alignment=2))])
    n = len(rows)
    if not offer.get("quote_only"):
        rows.append([Paragraph(X(T["total"]), st(f=B, s=11, alignment=2)), "", "", Paragraph(money(offer["total"], lang), st(f=B, s=12, alignment=2, c=colors.HexColor("#8a6a12")))])
    tb = Table(rows, colWidths=cw, repeatRows=1)
    ts = [("BACKGROUND", (0, 0), (-1, 0), DARK), ("VALIGN", (0, 0), (-1, -1), "MIDDLE"), ("LINEBELOW", (0, 1), (-1, n - 1), 0.4, LINE),
          ("TOPPADDING", (0, 0), (-1, -1), 4), ("BOTTOMPADDING", (0, 0), (-1, -1), 4), ("LEFTPADDING", (0, 0), (-1, -1), 6), ("RIGHTPADDING", (0, 0), (-1, -1), 6)]
    ts += [("BACKGROUND", (0, i), (-1, i), SOFT) for i in range(2, n, 2)]
    if not offer.get("quote_only"):
        ts += [("SPAN", (0, n), (2, n)), ("LINEABOVE", (0, n), (-1, n), 1.4, GOLD), ("BACKGROUND", (0, n), (-1, n), colors.HexColor("#fff6dc"))]
    tb.setStyle(TableStyle(ts)); S += [tb, Spacer(1, 4)]
    if offer.get("saving") and offer.get("mode") == "package" and not offer.get("quote_only"):   # v4: the package saving is visible
        S.append(Paragraph(f'<font color="#2e7d32">{X(cat["langs"][lang]["ui"].get("saving", "Package saving"))}: {money(offer["saving"], lang)}</font>', st(f=B, s=8.5, alignment=2)))
    S.append(Spacer(1, 6))
    if offer.get("brief") or cl.get("notes"):
        txt = "<br/>".join(X(x).replace("\n", "<br/>") for x in (offer.get("brief"), cl.get("notes")) if x)
        S += [Paragraph(X(T["brief"]), p_h), Paragraph(txt, st(s=8.5, l=12))]
    S += [Paragraph(X(T["notes"]), p_h)] + [Paragraph(BUL + X(x), st(s=8, l=10.5)) for x in T["n"]]
    S += [Paragraph(X(T["terms"]), p_h)] + [Paragraph(BUL + X(x), st(s=7.6, l=9.8)) for x in T["t"]]
    # acceptance + QR
    qr = None
    if offer.get("page_url"):
        w = QrCodeWidget(offer["page_url"]); b = w.getBounds(); sz = 24 * mm
        qr = Drawing(sz, sz, transform=[sz / (b[2] - b[0]), 0, 0, sz / (b[3] - b[1]), 0, 0]); qr.add(w)
    sigl = lambda lab: [Spacer(1, 11), Table([[""]], colWidths=[62 * mm], style=[("LINEABOVE", (0, 0), (-1, -1), 0.6, INK)]), Paragraph(X(lab), p_m)]
    sigw = (W - 2 * M - 40 * mm - 18) / 3
    sigl = lambda lab: [Spacer(1, 16), Table([[""]], colWidths=[sigw - 8], style=[("LINEABOVE", (0, 0), (-1, -1), 0.6, INK)]), Paragraph(X(lab), p_m)]
    sigs = Table([[sigl(T["by"]), sigl(T["sig"]), sigl(T["dt"])]], colWidths=[sigw] * 3, style=[("LEFTPADDING", (0, 0), (-1, -1), 0), ("VALIGN", (0, 0), (-1, -1), "TOP")])
    acc = [Paragraph(X(T["accept"]), p_h), Paragraph(f'{X(T["num"])}: {offer["number"]}', p_m), sigs, Spacer(1, 6),
           Paragraph(f'<font name="{B}">{X(T.get("signoff", ""))}</font>', st(s=8.5, l=11))]
    right = [qr, Paragraph(X(T["scan"]), st(s=7, l=9, c=MUTE, alignment=1)), Paragraph(f'<font size="6.5">{X(offer["page_url"])}</font>', st(s=6.5, l=8, c=MUTE, alignment=1))] if qr else [Spacer(1, 1)]
    at = Table([[acc, right]], colWidths=[W - 2 * M - 40 * mm, 40 * mm])
    at.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"), ("BOX", (0, 0), (-1, -1), 0.5, LINE), ("LEFTPADDING", (0, 0), (-1, -1), 9), ("TOPPADDING", (0, 0), (-1, -1), 4), ("BOTTOMPADDING", (0, 0), (-1, -1), 9), ("ALIGN", (1, 0), (1, 0), "CENTER")]))
    S += [Spacer(1, 8), KeepTogether([at])]
    doc.build(S, canvasmaker=NumCanvas)
    return path
