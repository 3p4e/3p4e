#!/usr/bin/env python3
"""Standard banner + heading images for the pitch emails: one animated banner and one 3D heading (dark + light) per language and kind.
Output: motion/dist/hero_<kind>_<lang>.gif, h_films_<kind>_<lang>.png, h_films_<kind>_<lang>_light.png   (not committed; upload to https://bigdogma.tech/email/motion/ )
usage: make_standard_assets.py [--media DIR] [--langs en,mk,sr,sq,hr,sl] [--kinds sector,concept]"""
import argparse, os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); DIST = os.path.join(HERE, "dist")
TITLES = {  # (banner title, heading above the films)
 "sector": {"en": ("AI films for your sector", "Your films"), "mk": ("AI филмови за Вашиот сектор", "Вашите филмови"),
            "sr": ("AI filmovi za Vaš sektor", "Vaši filmovi"), "sq": ("Filma AI për sektorin tuaj", "Filmat tuaj"),
            "hr": ("AI filmovi za Vaš sektor", "Vaši filmovi"), "sl": ("Filmi AI za vaš sektor", "Vaši filmi")},
 "concept": {"en": ("AI films made for you", "Your films"), "mk": ("AI филмови направени за Вас", "Вашите филмови"),
             "sr": ("AI filmovi napravljeni za Vas", "Vaši filmovi"), "sq": ("Filma AI të bërë për ju", "Filmat tuaj"),
             "hr": ("AI filmovi napravljeni za Vas", "Vaši filmovi"), "sl": ("Filmi AI, narejeni za vas", "Vaši filmi")}}
def main():
    a = argparse.ArgumentParser(); a.add_argument("--media"); a.add_argument("--langs", default="en,mk,sr,sq,hr,sl"); a.add_argument("--kinds", default="sector,concept"); o = a.parse_args()
    os.makedirs(DIST, exist_ok=True)
    for k in o.kinds.split(","):
        for l in o.langs.split(","):
            t, h = TITLES[k][l]
            cmd = [sys.executable, os.path.join(HERE, "make_hero.py"), "--title", t, "--out", os.path.join(DIST, f"hero_{k}_{l}.gif")] + (["--media", o.media] if o.media else [])
            subprocess.run(cmd, check=True)
            for light in (False, True):
                p = os.path.join(DIST, f"h_films_{k}_{l}{'_light' if light else ''}.png")
                subprocess.run(["node", os.path.join(HERE, "heading.mjs"), h, p, "--w", "536", "--size", "34"] + (["--light"] if light else []), check=True, stdout=subprocess.DEVNULL)
if __name__ == "__main__":
    main()
