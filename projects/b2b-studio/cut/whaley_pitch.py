# Whaley LED (owner 2 Dec 2026: address from the maker's sales page on Facebook, "use this email"). Whaley has no films of its own yet, so
# its page is a clone of the LED-maker page with the ten general LED concept films (mk_whaley.py on the server); this writes the offer PDF and
# the email draft. Token in the scratchpad (cut/page_tokens_new.json), recipient in the private file; nothing is sent here.
#   python3 whaley_pitch.py            -> /dev/shm/pub/<token>/offer.pdf + email/*.jpg, <scratchpad>/email_new/email_whaley.{html,txt,json}
import json, os, sys, shutil
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import new_pitches as N, offer_pdf
S = N.S; K = "whaley"; NAME = "Whaley LED"
N.CO[K] = dict(N._led(K, NAME, "support@whaley-led.com"),
    subject=f"{NAME}: ten short AI films for flexible and creative LED screens (concept)",
    paras=[f"We put together a private page for {NAME} with ten short concept films made with AI for flexible, curved and creative LED screens: "
           "columns and cylinders, curved walls, spheres, ceilings and shop windows. No shoot, all original content.",
           "Most makers show the same stock loops at fairs and in showrooms. We make original content for each screen shape, so your demo is not the one "
           "everybody else is playing. We also make commercials for the brand itself.",
           "Nothing here is published and nothing will be without your written approval. If you like the direction, we would be glad to make the same for "
           "your own screens, including your cylinder and ceiling screens. A pilot film starts from €900."],
    note=f"A private page only for {NAME}: the films, a publishing plan and the offer as a PDF.",
    pre=f"Ten short AI concept films for flexible and creative LED screens, prepared for {NAME}. Private page, 2 minutes.")
FILMS = [("flexled_motion", "Light in Motion", 26), ("flexled_shapes", "Spheres, modules and totems", 19), ("led_showreel", "Content for transparent and flexible LED", 29)]
if __name__ == "__main__":
    T = json.load(open(f"{S}/cut/page_tokens_new.json")); tok = T[K]; pub = f"/dev/shm/pub/{tok}"; os.makedirs(f"{pub}/email", exist_ok=True)
    offer_pdf.render([K])
    posters = sys.argv[1] if len(sys.argv) > 1 else f"{S}/ledpub"          # 16:9 posters of the three films named in the email
    for fid, _, _ in FILMS: N.thumb(f"{posters}/{fid}.jpg", f"{pub}/email/{fid}.jpg")
    c = N.CO[K]; page = f"https://pitch.bigdogma.tech/{tok}/"
    items = [dict(title=t, meta=f"{d} s · music", img=f"{page}email/{fid}.jpg", href=page + "#films") for fid, t, d in FILMS]
    content = dict(lang="en", subject=c["subject"], preheader=c["pre"], greeting=c["greeting"], paras=c["paras"], films=items, cta=dict(label=c["cta"], href=page),
                   note=c["note"], sign=dict(name="Blagoj N.", role=c["role"]), closing=c["closing"], optout=c["optout"], video_word=c["vw"])
    h, t = N.M.render(content)
    for ext, body in (("html", h), ("txt", t)): open(f"{S}/email_new/email_{K}.{ext}", "w", encoding="utf-8").write(body)
    json.dump({"subject": c["subject"], "lang": "en", "name": NAME, "films": [t for _, t, _ in FILMS]}, open(f"{S}/email_new/email_{K}.json", "w"), ensure_ascii=False)
    print("whaley", tok[:4] + "…", "pdf + email draft")
