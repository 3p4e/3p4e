#!/usr/bin/env python3
"""Pitch pages + email drafts for the showcase concept films (owner 2 Dec 2026: "proceed with it all and we send tomorrow morning").
Owner 2 Dec: three films per company; the first Quick, Dyness, Smokva and Ship in a Bottle films were too childish and are replaced by photoreal remakes.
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
EN = dict(greeting="Hello,", cta="Watch the films", role="Founder and creative director", sec="s", voice="music", closing="Best regards,", vw="video")
P3 = ("Nothing here is published as your advertising and nothing will be without your written approval. If you like the direction, we would be glad "
      "to show you in 15 minutes what the same looks like with your real material. A pilot film starts from €900.")
OPT = "This message was sent only to {n}. If you do not want more messages from us, reply with “no, thank you” and we will not write again."
# owner 2 Dec: every company gets three concept films (the first film + two v3 films; Quick, Dyness and Smokva use their photoreal remakes)
CO = {
 "riviera": dict(name="Riviera", accent="#2bb3b1", cats=["tourism", "product_launch"], tags="#Riviera #MotorYacht #BoatShow #AIfilm",
    films=[("riviera", "Drawn by Water", "A wave sculpts the yacht out of water and the finished yacht slides off across a calm bay."),
           ("riviera_b", "Golden Hour Lines", "Hull lines, teak and a long golden wake: the yacht at sunset and under the stars."),
           ("riviera_c", "Into the Cove", "From turquoise shallows into a cliff-lined cove, ending on a sunset silhouette.")],
    p1="We made three short concept films for Riviera: the yacht drawn out of the sea, golden-hour cruising and a cove journey, built with AI in a few days, with no shoot.",
    p2="The same method works for every premiere and boat show: from your real photos and renders we make new films in days, landscape for show screens and YouTube and vertical for Reels and Stories."),
 "clonakilty": dict(name="Clonakilty Distillery", accent="#d9a441", cats=["beverages", "product_launch"], tags="#Clonakilty #IrishWhiskey #GalleyHead #AIfilm",
    films=[("clonakilty", "A Storm in a Glass", "The West Cork coast and its lighthouse inside a glass, ending on Galley Head."),
           ("clonakilty_b", "From Barley to Bottle", "Coastal barley, a copper still and an oak cask: the craft behind the bottle."),
           ("clonakilty_c", "Atlantic Light", "Atlantic waves, the lighthouse beam and a warm glass by the fire.")],
    p1="We made three short concept films for Clonakilty Distillery: the coast inside a glass, the craft from barley to bottle and the Atlantic light, built with AI in a few days, with no shoot.",
    p2="From your real bottles and photos we can make new films in days for launches, the US market and the shop, landscape for screens and YouTube and vertical for Reels, TikTok and Stories."),
 "eldrive": dict(name="Eldrive", accent="#3da9fc", cats=["energy", "automotive"], tags="#Eldrive #EVcharging #ElectricMobility #AIfilm",
    films=[("eldrive", "Rivers of Light", "A spark leaves a charger and draws a river of light across mountains, coast and cities."),
           ("eldrive_b", "Charged at Dawn", "Your stations at dawn, a city waking up and an electric drive along the coast."),
           ("eldrive_c", "Four Seasons", "Spring, autumn, snow and summer: the network through the whole year.")],
    p1="We made three short concept films for Eldrive: the network as rivers of light, a city charged at dawn and the stations through four seasons, built with AI in a few days, with no shoot.",
    p2="As the network grows, the same look can carry every new country and location: from your real stations and photos we make new films in days, landscape and vertical."),
 "swissarabian": dict(name="Swiss Arabian", accent="#c9a24a", cats=["beauty", "product_launch"], tags="#SwissArabian #Perfume #Fragrance #AIfilm",
    films=[("swissarabian", "Scent You Can See", "Silk smoke shapes dunes and a moonlit oasis, then returns to the bottle."),
           ("swissarabian_b", "Oud", "Agarwood smoke, golden liquid, rose petals and desert sand."),
           ("swissarabian_c", "Marine", "Turquoise light, a curling wave and sea spray around the Shaghaf Oud Marine bottle.")],
    p1="We made three short concept films for Swiss Arabian: fragrance made visible as silk smoke, an oud story and a marine story, built with AI in a few days, with no shoot.",
    p2="The method repeats for every launch, so it keeps pace with your launch calendar: from your real bottles we make new films in days, landscape and vertical."),
 "dyness": dict(name="Dyness", accent="#3ddc97", cats=["energy", "product_launch"], tags="#Dyness #HomeBattery #SolarStorage #AIfilm",
    films=[("dyness2", "Lights Stay On", "Day turns to night and the street goes dark, but this house stays lit."),
           ("dyness_b", "Quiet Power", "Sunrise on the panels, a warm kitchen in the rain and the DL5.0F on the wall."),
           ("dyness_c", "Through the Storm", "A storm rolls in, one house stays warm, and the sun returns to the roof.")],
    p1="We made three short concept films for Dyness: a house that stays lit, quiet everyday power and a home through the storm, built with AI in a few days, with no shoot.",
    p2="From your real products and photos we make new films in days for every market and launch, landscape for screens and trade fairs and vertical for Reels and Stories."),
 "quick": dict(name="Quick Sigorta", accent="#e63946", cats=["insurance", "automotive"], tags="#QuickSigorta #Kasko #CarInsurance #AIfilm",
    films=[("quick2", "Second Shine", "A family car in a black studio, a sweep of light and a drive through the night city."),
           ("quick_b", "Rain Check", "Rain on the paint, a drive through the storm and a car that comes home clean."),
           ("quick_c", "Every Mile", "Mountain roads, autumn lanes and the seaside: the car that has been with you for years.")],
    p1="We made three short concept films for Quick Sigorta: a well-loved family car in a studio light sweep, through the rain and along every mile, built with AI in a few days, with no shoot.",
    p2="From your real material we make new films in days for campaigns, landscape for TV screens and YouTube and vertical for Reels, TikTok and Stories."),
 "smokva": dict(name="Smokva Bay", accent="#c98bdb", cats=["real_estate", "tourism"], tags="#SmokvaBay #Montenegro #Adriatic #AIfilm",
    films=[("smokva2", "Morning in the Bay", "Figs in morning light, a turquoise bay, an infinity edge and the bay at blue hour."),
           ("smokva_b", "Stone and Sea", "Limestone, a turquoise cove, an olive grove and a terrace at sunset."),
           ("smokva_c", "Slow Days", "Morning espresso, a hammock in the pines, a sailboat at sunset and lanterns at dusk.")],
    p1="We made three short concept films for Smokva Bay: a morning in the bay, stone and sea, and slow days on the coast, built with AI in a few days, with no shoot.",
    p2="Before anything is built, mood films sell the place: from your renders and photos we make new films in days, landscape for sales offices and fairs and vertical for Reels and Stories."),
}
for k, c in CO.items():
    n = c["name"]
    N.CO[k] = dict(key=k, name=n, lang="en", accent=c["accent"], cats=c["cats"], tags=c["tags"], site=None, pk=["b5", "b4"], cc=[],
                   dur={f"sc_{fid}": 0 for fid, _, _ in c["films"]}, films=[(f"{fid}_film", f"sc_{fid}", t, l) for fid, t, l in c["films"]],
                   subject=f"{n}: three short AI films made only for you (concept)", paras=[c["p1"], c["p2"], P3],
                   note=f"A private page only for {n}: the three films in 16:9 and 9:16 and the offer as a PDF.",
                   optout=OPT.format(n=n), pre=f"Three short AI films made only for {n}, with no shoot. Private page, 2 minutes.", **EN)
# page copy for these pages (the shared English strings are written for the LED makers); the 4-week plan is dropped: with one film it
# repeats the same caption 16 times (review 2 Dec)
UI = dict(lead="BIG DOGMA · AI STUDIO | MK. Three concept films made only for you with AI, without a shoot.",
          pts=["Three concept films made only for you", "16:9 for screens and the web, 9:16 for social", "The offer as a PDF"],
          nav=[["films", "Films"], ["offer", "Offer"], ["dl", "Download"], ["bd", "BD gallery"]],
          c_e="Offer", h1="Concept films for <em>{c}</em>", sub="Everything on this page is made with AI specially for you.", sub_ns="Everything on this page is made with AI specially for you.",
          f_h="Three films for {c}", f_p="The films in 16:9 for screens, trade fairs and the web, and natively in 9:16 for Reels, TikTok and Stories.",
          f_p_nv="The films in 16:9 for screens, trade fairs and the web.", end_p="Online. Tell us what you think and we will show you the same with your real material.")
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
        for fid, _, _ in CO[k]["films"]:
            for ar in ("16x9", "9x16"): shutil.copy(f"{FIN}/{fid}_{ar}.mp4", f"{stage}/sc_{fid}_{ar}.mp4")
            d = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f"{stage}/sc_{fid}_16x9.mp4"], capture_output=True, text=True).stdout)
            N.CO[k]["dur"][f"sc_{fid}"] = round(d)
        os.environ["PITCH_FIN"] = stage
        N.main(k)
        sys.path.insert(0, "/home/user/3p4e/projects/b2b-studio/cut"); import offer_pdf; offer_pdf.render([k])
        pub = f"/dev/shm/pub/{json.load(open(f'{S}/cut/page_tokens_new.json'))[k]}"   # hero loop + poster from the first film
        h1 = f"{pub}/{CO[k]['films'][0][0]}_film.mp4"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", "1", "-t", "8", "-i", h1, "-an", "-vf", "scale=1280:-2", "-c:v", "libx264", "-crf", "27", "-preset", "medium", "-movflags", "+faststart", f"{pub}/hero.mp4"], check=True)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", "4", "-i", h1, "-frames:v", "1", "-vf", "scale=1280:-2", f"{pub}/hero.jpg"], check=True)
