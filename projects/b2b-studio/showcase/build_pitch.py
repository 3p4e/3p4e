#!/usr/bin/env python3
"""Pitch pages + email drafts for the showcase concept films (owner 2 Dec 2026: "proceed with it all and we send tomorrow morning").
Owner 2 Dec: Quick, Dyness, Smokva and Ship in a Bottle are too childish -> not published; only the four below.
Same page as the other concept pitches (cut/new_pitches.py -> pitch_v3.build): the film in 16:9 + 9:16, the offer, an offer PDF.
  PITCH_FIN=<dir with <film>_16x9.mp4 / _9x16.mp4> python3 build_pitch.py [key ...]
  -> /dev/shm/pub/<token>/ (page) and <scratchpad>/email_new/email_<key>.{html,txt,json}
Tokens live in the scratchpad (cut/page_tokens_new.json), never in the repo. Recipients are added at send time from the private
contacts file on the server; nothing is sent here."""
import os, sys, json, shutil
sys.path.insert(0, "/home/user/3p4e/projects/b2b-studio/cut")
import new_pitches as N
S = N.S
FIN = os.environ.get("PITCH_FIN", f"{S}/showcase_cut")
os.makedirs(f"{S}/email_new", exist_ok=True); os.makedirs(f"{S}/cut", exist_ok=True)
EN = dict(greeting="Hello,", cta="Watch the film", role="Founder and creative director", sec="s", voice="music", closing="Best regards,", vw="video")
P3 = ("Nothing here is published as your advertising and nothing will be without your written approval. If you like the direction, we would be glad "
      "to show you in 15 minutes what the same looks like with your real material. A pilot film starts from €900.")
OPT = "This message was sent only to {n}. If you do not want more messages from us, reply with “no, thank you” and we will not write again."
CO = {
 "riviera": dict(name="Riviera", film="riviera", accent="#2bb3b1", cats=["tourism", "product_launch"], tags="#Riviera #MotorYacht #BoatShow #AIfilm",
    title="Drawn by Water", line="A wave sculpts the yacht out of water; the liquid hull becomes white gelcoat, glass and teak, and the finished yacht slides off across a calm bay.",
    p1="We made a short concept film for Riviera: a yacht drawn out of the sea itself, built with AI in a few days, with no shoot.",
    p2="The same method works for every premiere and boat show: from your real photos and renders we make new films in days, landscape for show screens and YouTube and vertical for Reels and Stories."),
 "clonakilty": dict(name="Clonakilty Distillery", film="clonakilty", accent="#d9a441", cats=["beverages", "product_launch"], tags="#Clonakilty #IrishWhiskey #GalleyHead #AIfilm",
    title="A Storm in a Glass", line="Inside the glass lives the coast where it is made: Atlantic waves, cliffs and a lighthouse beam, settling into a calm amber glow, ending on Galley Head.",
    p1="We made a short concept film for Clonakilty Distillery: the West Cork coast and its lighthouse inside a glass of whiskey, built with AI in a few days, with no shoot.",
    p2="From your real bottles and photos we can make new films in days for launches, the US market and the shop, landscape for screens and YouTube and vertical for Reels, TikTok and Stories."),
 "eldrive": dict(name="Eldrive", film="eldrive", accent="#3da9fc", cats=["energy", "automotive"], tags="#Eldrive #EVcharging #ElectricMobility #AIfilm",
    title="Rivers of Light", line="At night a spark leaves a charger and draws a river of light across mountains, coast and cities: the network as a living thing.",
    p1="We made a short concept film for Eldrive: your charging network as rivers of light across the landscape, built with AI in a few days, with no shoot.",
    p2="As the network grows, the same look can carry every new country and location: from your real stations and photos we make new films in days, landscape and vertical."),
 "swissarabian": dict(name="Swiss Arabian", film="swissarabian", accent="#c9a24a", cats=["beauty", "product_launch"], tags="#SwissArabian #Perfume #Fragrance #AIfilm",
    title="Scent You Can See", line="Fragrance made visible: silk smoke shapes dunes and a moonlit oasis, then returns to the bottle.",
    p1="We made a short concept film for Swiss Arabian: fragrance made visible as silk smoke that shapes the desert and returns to the bottle, built with AI in a few days, with no shoot.",
    p2="The method repeats for every launch with a different smoke colour, so it keeps pace with your launch calendar: from your real bottles we make new films in days, landscape and vertical."),
}
for k, c in CO.items():
    n = c["name"]
    N.CO[k] = dict(key=k, name=n, lang="en", accent=c["accent"], cats=c["cats"], tags=c["tags"], site=None, pk=["b5", "b4"], cc=[],
                   dur={f"sc_{k}": 0}, films=[(f"{k}_film", f"sc_{k}", c["title"], c["line"])],
                   subject=f"{n}: a short AI film made only for you (concept)", paras=[c["p1"], c["p2"], P3], note=f"A private page only for {n}: the film in 16:9 and 9:16 and the offer as a PDF.",
                   optout=OPT.format(n=n), pre=f"A short AI film made only for {n}, with no shoot. Private page, 1 minute.", **EN)
# page copy for these pages (the shared English strings are written for the LED makers); the 4-week plan is dropped: with one film it
# repeats the same caption 16 times (review 2 Dec)
UI = dict(lead="BIG DOGMA · AI STUDIO | MK. A concept film made only for you with AI, without a shoot.",
          pts=["A concept film made only for you", "16:9 for screens and the web, 9:16 for social", "The offer as a PDF"],
          nav=[["films", "Film"], ["offer", "Offer"], ["dl", "Download"], ["bd", "BD gallery"]],
          c_e="Offer", h1="A concept film for <em>{c}</em>", sub="Everything on this page is made with AI specially for you.", sub_ns="Everything on this page is made with AI specially for you.",
          f_h="A film for {c}", f_p="The film in 16:9 for screens, trade fairs and the web, and natively in 9:16 for Reels, TikTok and Stories.",
          f_p_nv="The film in 16:9 for screens, trade fairs and the web.", end_p="Online. Tell us what you think and we will show you the same with your real material.")
_orig_build = N.PV.build
def _build(key, out):
    if key in CO:
        f = N.PV.COMPANIES[key]; N.PV.COMPANIES[key] = lambda: dict(f(), ui=UI)
    r = _orig_build(key, out)
    if key in CO:
        import re
        p = f"{out}/index.html"; h = open(p, encoding="utf-8").read()
        h = re.sub(r'<section id="campaign".*?</section>', "", h, count=1, flags=re.S)
        h = h.replace('<a class="btn b" href="#campaign">', '<a class="btn b" href="#offer">')
        open(p, "w", encoding="utf-8").write(h)
    return r
N.PV.build = _build
if __name__ == "__main__":
    import subprocess
    keys = sys.argv[1:] or list(CO)
    stage = "/dev/shm/sc_fin"; os.makedirs(stage, exist_ok=True)
    for k in keys:
        for ar in ("16x9", "9x16"): shutil.copy(f"{FIN}/{CO[k]['film']}_{ar}.mp4", f"{stage}/sc_{k}_{ar}.mp4")
        d = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f"{stage}/sc_{k}_16x9.mp4"], capture_output=True, text=True).stdout)
        N.CO[k]["dur"] = {f"sc_{k}": round(d)}
        os.environ["PITCH_FIN"] = stage
        N.main(k)
        sys.path.insert(0, "/home/user/3p4e/projects/b2b-studio/cut"); import offer_pdf; offer_pdf.render([k])
        pub = f"/dev/shm/pub/{json.load(open(f'{S}/cut/page_tokens_new.json'))[k]}"   # hero loop + poster for the page header
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", "1", "-t", "8", "-i", f"{pub}/{k}_film.mp4", "-an", "-vf", "scale=1280:-2", "-c:v", "libx264", "-crf", "27", "-preset", "medium", "-movflags", "+faststart", f"{pub}/hero.mp4"], check=True)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", "4", "-i", f"{pub}/{k}_film.mp4", "-frames:v", "1", "-vf", "scale=1280:-2", f"{pub}/hero.jpg"], check=True)
