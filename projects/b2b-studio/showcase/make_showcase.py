#!/usr/bin/env python3
"""Showcase films (owner 1 Dec 2026: "innovative, interesting animations that show off what our AI can do"), top 8 of
leads_research/SHOWCASE_CONCEPTS_2026-12-01.md. Single source for every film's jobs.json, keyframes/kf_prompts.json and README.md.
  python3 make_showcase.py      -> films/<film>/...  and prints the clip counts
Job format = render/ltx_batch.py (top-level fps, steps, cfg, strength, negative + jobs) plus per-job model/steps/cfg, read by
ltx_showcase.py (dev shots: LTX-2.5 dev transformer, more steps + CFG; distilled shots: 8 steps, CFG 1).
Prompts use positive wording only (describe what is in the frame). Logos, names and any text are added in post from official files."""
import json, os
HERE = os.path.dirname(os.path.abspath(__file__))
FPS, FRAMES = 24, 121                     # 121 frames = 5.04 s at 24 fps, as in every LTX job so far
DEV = dict(model="dev", steps=30, cfg=3.5)
DIS = dict(model="distilled", steps=8, cfg=1.0)
SIZE = {"h": (1280, 704), "v": (704, 1280)}
NEG = ("blurry, low detail, flicker, jitter, warped geometry, morphing objects, melting shapes, extra limbs, deformed hands, faces in "
       "objects, letters, words, subtitles, watermark, logo, cartoonish low quality, oversaturated")
STY = " Smooth continuous motion, stable shapes, premium cinematic lighting, crisp detail."
TR = " One smooth continuous transformation from the first frame to the last frame, same camera path."

# per shot: (keyframe prompt, motion prompt, camera, dev?, end-keyframe prompt or None, product reference key or None)
F = {}
F["riviera"] = dict(n=1, brand="Riviera", title="Drawn by Water", look="water sculpture (fluid)",
 refs={"yacht": ("https://www.rivieraaustralia.com/models/6200-sport-yacht-platinum-edition/",
                 "official exterior photo of the 6200 Sport Yacht Platinum Edition (side or three-quarter view, white hull, dark glass) as the image-edit reference for shots 2-5")},
 music="cinematic ambient, warm strings, soft piano, gentle swell, 90 bpm, D major, airy, premium, ocean",
 shots=[
  ("A calm turquoise sea at dawn, glassy surface, soft pink sky, sunlight glittering on gentle ripples, wide low angle",
   "The water surface slowly rises and shapes itself into the full hull of a sleek motor yacht made entirely of clear sparkling water, light refracting through it",
   "slow orbit", True, "A sleek motor yacht shape made entirely of clear sparkling water standing on a calm turquoise sea at dawn, light refracting through the liquid hull", None),
  ("=prev_end",
   "The liquid hull turns into a white gelcoat hull with dark tinted glass and teak decks, from the waterline upward, the water running off as it solidifies",
   "locked orbit", True, "The real motor yacht with a white hull, dark tinted windows and teak decks floating on a calm turquoise sea at dawn", "end:yacht"),
  ("The white motor yacht cruising on a calm turquoise bay in morning sun, side view at water level", "The yacht glides forward, its wake curling in silver ribbons behind it, sunlight sparkling on the water",
   "tracking alongside", False, None, "yacht"),
  ("High aerial view of a quiet blue bay with green headlands, the white motor yacht small on deep blue water", "The camera rises smoothly as the yacht carves a soft white curve across the deep blue bay",
   "drone rise", False, None, "yacht"),
  ("The white motor yacht at anchor in a calm cove at dusk, warm deck lights glowing, purple sky", "Gentle swell rocks the yacht slightly, the deck lights shimmer on the still water as the sky deepens",
   "locked", False, None, "yacht")],
 end="Riviera logo + model name from official files", v916="bow-on, vertical framing", spin="shot 1 (water hull rising)", bumper="wake curling into the logo position")
F["smokva"] = dict(n=2, brand="Smokva Bay", title="The Fig Opens", look="macro nature",
 refs={}, music="mediterranean ambient, nylon guitar, soft percussion, warm pads, 84 bpm, A minor, sunset, intimate",
 shots=[
  ("Macro photo of a ripe dark purple fig resting on a sun-warmed stone wall, golden late-afternoon light, shallow depth of field",
   "The fig slowly splits open, revealing glowing pink flesh and golden seeds that catch the light", "slow push-in", True,
   "Macro photo of an opened ripe fig showing glowing pink flesh and glittering golden seeds, warm light, shallow depth of field", None),
  ("=prev_end",
   "The pink interior of the fig transforms into a small bay with rosy water and green hills, the golden seeds becoming warm lights along the shore",
   "morph and crane up", True, "A small Mediterranean bay at golden hour with rosy reflections on the water, green hills, warm points of light along the shoreline", None),
  ("A golden-hour Adriatic bay, hillside of olive and fig trees, calm sea, wide aerial view", "The camera glides along the shoreline above olive and fig trees, the sea calm and glowing",
   "drone glide", False, None, None),
  ("An empty beach-club deck with white parasols and wooden loungers at sunset, calm sea beyond", "Soft breeze moves the parasol fringes as the camera dollies slowly across the deck toward the sea",
   "slow dolly", False, None, None),
  ("Night over a calm bay, warm lights twinkling along the shore like fig seeds, deep purple sky", "The shore lights twinkle and their reflections ripple gently on the dark water",
   "locked", False, None, None)],
 end="Smokva Bay and Nammos logos + client-approved opening line from official files", v916="a tall fig, then a tall bay", spin="shots 1-2 (fig to bay, 8 s)", bumper="the fig opens, logo appears")
F["dyness"] = dict(n=3, brand="Dyness", title="The City Inside the Battery", look="glowing circuit-city at night",
 refs={"battery": ("https://www.dyness.com/dl5-0f-low-voltage-storage-batteries-household-use",
                   "official product photo of the DL5.0F residential battery (front view) as the image-edit reference for shots 1 and 5")},
 music="electronic cinematic, pulsing synth arpeggio, warm bass, rising energy, 110 bpm, E minor, hopeful, clean",
 shots=[
  ("A sleek home battery unit mounted on a clean garage wall in bright sunlight, minimalist interior", "The camera pushes in toward a seam in the battery casing, a soft blue glow appearing inside",
   "push-in", True, None, "battery"),
  ("Inside the battery: a miniature night city of glowing blocks with streets of flowing blue and gold light", "The camera glides along the main avenue between the glowing blocks, light pulsing along the streets",
   "FPV glide", False, None, None),
  ("A miniature night city of dark glowing blocks under a dark ceiling", "Sunlight pours in from above like golden rain and the buildings fill with warm light floor by floor",
   "slow rise", True, "A miniature city of blocks brightly lit from within with warm golden light, golden particles drifting down", None),
  ("A miniature glowing city at night with a row of small houses beyond its edge", "Streams of warm light flow out of the city along the ground toward the row of houses, their windows lighting up one by one",
   "pull-back", False, None, None),
  ("The home battery on a garage wall at night, a warm lit house visible through the open garage door", "The status light on the battery glows softly as the house lights stay warm and steady",
   "locked", False, None, "battery")],
 end="Dyness logo from official files + multi-language market lines", v916="a vertical stack of glowing towers inside", spin="shot 3 (sunlight pouring in)", bumper="the push into the casing")
F["clonakilty"] = dict(n=4, brand="Clonakilty Distillery", title="A Storm in a Glass", look="seascape inside a glass",
 refs={"bottle": ("https://shop.clonakiltydistillery.ie/products/galley-head-single-malt-70cl",
                  "official bottle photo of Galley Head Single Malt (or https://shop.clonakiltydistillery.ie/products/galley-head-70cl for the Rhum Cask) as the image-edit reference for shot 5; the label is replaced in post")},
 music="celtic cinematic, low whistle, cello, deep drums, storm swell then calm, 76 bpm, D minor to D major, atlantic",
 shots=[
  ("Macro of amber whiskey pouring into a crystal tumbler on dark wood, warm side light, black background", "The pouring whiskey swirls in the glass and the swirl turns into rolling waves",
   "locked macro", True, "Inside a crystal tumbler: an amber sea with rolling waves, warm light, black background", None),
  ("=prev_end",
   "The waves roll and break against the tiny cliff while the lighthouse beam sweeps across the amber sea", "slow orbit", True, None, None),
  ("Inside a crystal tumbler: an amber sea under a clearing sky, a small lighthouse on a cliff", "The waves slow and settle, the sky clears into a glowing amber sunset",
   "slow push", False, None, None),
  ("A rugged Atlantic coast at golden hour, a white lighthouse on a green headland, calm sea, aerial view", "The camera drifts along the headland toward the lighthouse as soft waves wash the rocks",
   "drone drift", False, None, None),
  ("A crystal tumbler of amber whiskey on a dark wooden bar next to a whiskey bottle, warm light, still liquid", "Warm light glints on the still amber whiskey as the camera holds",
   "locked", False, None, "bottle")],
 end="Clonakilty logo + Galley Head bottle from official files; market-required alcohol responsibility line", v916="a tall glass, centred", spin="shot 1 (pour into storm)", bumper="the lighthouse beam")
F["eldrive"] = dict(n=5, brand="Eldrive", title="Rivers of Light", look="long-exposure light painting",
 refs={"station": ("https://www.eldrive.eu/bg-zaryadni-stantsii/sofia-xopark",
                   "official station photos on Eldrive's own location pages (also https://www.eldrive.eu/bg-en/home) as the image-edit reference for shots 1 and 5; the charger hardware look comes from these photos")},
 music="ambient electronic, glassy synth pads, soft pulse, slow build, 100 bpm, C major, night drive, flowing",
 shots=[
  ("A quiet night car park with a modern EV charging station, its status light glowing green, wet asphalt reflections", "A bright spark rises from the charger and draws a curving line of light into the night sky",
   "rising", True, None, "station"),
  ("A winding mountain road at night seen from above, dark forest on both sides", "A glowing ribbon of light follows the road around the curves, painting long luminous trails",
   "FPV follow", False, None, None),
  ("A coastline at blue hour with a long beach and a calm sea, aerial view", "Several streams of light arrive from different directions and meet along the shore, glowing brighter where they join",
   "drone pull-back", False, None, None),
  ("A dark landscape seen from very high above at night, faint terrain relief, scattered points of light", "Glowing streams link the points of light into a living network that pulses softly",
   "slow rise", False, None, None),
  ("An electric car connected to the charging station in the night car park, a calm steady glow around the charger", "The flowing light settles into a steady soft glow around the charger and the car",
   "locked", False, None, "station")],
 end="Eldrive logo from official files", v916="the mountain road framed vertically", spin="shots 1-2 (the spark that draws the road)", bumper="a network of dots lighting up")
F["swissarabian"] = dict(n=6, brand="Swiss Arabian", title="Scent You Can See", look="silk smoke",
 refs={"bottle": ("https://uae.swissarabian.com/products/shaghaf-oud-marine",
                  "official product photo of SHAGHAF OUD MARINE (newest launch, 1 Oct 2026; chosen 1 Dec per the owner's default 'newest launch'): teal rectangular glass bottle, faceted gold cap, white lettering, as the image-edit reference for shots 1 and 5; bottle and cap must match exactly")},
 music="arabic cinematic, oud, soft frame drum, airy strings, slow sensual, 72 bpm, D phrygian, night desert",
 shots=[
  ("A teal rectangular perfume bottle with a faceted gold cap on a black reflective surface, a thin wisp of pale smoke rising beside it, dramatic rim light", "The thin wisp of smoke rises and curls slowly in the light",
   "locked macro", True, None, "bottle"),
  ("Pale smoke ribbons floating in darkness above a black surface", "The smoke turns into flowing silk ribbons that sweep and settle into soft golden dune shapes",
   "slow orbit", True, "Soft golden dunes formed of flowing silk and smoke in darkness, warm moonlight", None),
  ("=prev_end", "The silk ribbons bloom upward into desert flowers made of smoke, petals unfolding slowly",
   "push", False, None, None),
  ("A moonlit desert oasis with palm silhouettes and a still pool, soft mist drifting over the water", "Mist glides across the still water as the moonlight shimmers",
   "glide", False, None, None),
  ("The teal perfume bottle with the faceted gold cap on a black reflective surface with a ribbon of smoke curling toward it", "The smoke ribbon flows back and gathers around the bottle, settling into stillness",
   "locked", False, None, "bottle")],
 end="Swiss Arabian logo + SHAGHAF OUD MARINE name from official files", v916="a tall smoke column", spin="shots 1-2 (smoke into silk)", bumper="a single wisp of smoke")
F["shipbottle"] = dict(n=7, brand=None, title="Ship in a Bottle", look="diorama to full-scale break (non-branded)",
 refs={}, music="adventure cinematic, sweeping strings, french horn, taiko, wonder and lift, 96 bpm, F major, ocean",
 shots=[
  ("Macro of a wooden sailing ship model inside a glass bottle on an antique wooden desk, tiny painted waves inside, warm lamp light",
   "Tiny waves move inside the bottle and the little ship rocks gently as the camera pushes in", "push-in", True, None, None),
  ("A ship in a glass bottle on a wooden desk, tiny waves inside", "The glass dissolves into fine sea spray and the sea spills out across the desk and beyond, the ship riding the flowing water",
   "pull-back", True, "A small sailing ship on real sea water spreading across a wooden desk into open ocean, sea spray in warm light", None),
  ("=prev_end", "The sailing ship grows to full scale on the open ocean as the camera lifts away",
   "drone lift", True, "A full-size tall sailing ship on the open ocean, white sails, golden afternoon light, aerial view", None),
  ("A tall sailing ship on the open sea heading toward green islands at sunset, view from just behind the stern", "The ship sails toward the islands, its wake glowing in the sunset light",
   "tracking", False, None, None),
  ("A tall sailing ship anchored in a calm island cove at dusk, sails furled, lantern glow", "Gentle swell rocks the ship as lantern light shimmers on the still water",
   "locked", False, None, None)],
 end="our end card (BIG DOGMA · AI STUDIO | MK)", v916="the bottle upright, the ship rising vertically", spin="shots 1-2 (bottle into sea)", bumper="the glass dissolving")
F["quick"] = dict(n=8, brand="Quick Sigorta", title="Old Toy, New Shine", look="vintage tin-toy cars",
 refs={}, music="playful orchestral, pizzicato strings, glockenspiel, light swing, 108 bpm, G major, warm, nostalgic",
 shots=[
  ("Macro of a red vintage tin toy car with slightly worn paint and a wind-up key on top, on a warm wooden floor, lamp light",
   "The wind-up key turns and the tin car rolls forward, tiny sparkles trailing behind it", "low tracking", True, None, None),
  ("A tin-toy street with colourful tin buildings and tin trees, warm lamp light, toy-scale camera height", "The red tin car drives past the tin buildings at a gentle pace",
   "tracking", False, None, None),
  ("A tin-toy crossing with a red tin car and a small blue tin truck, warm light", "The tin truck gently taps the red car's fender, the car bounces softly and a ring of soft light appears around it",
   "slow orbit", False, None, None),
  ("A red tin toy car inside a soft ring of light on a tin-toy street", "The ring of light passes over the car and its paint becomes glossy and new as it rolls on",
   "tracking", False, None, None),
  ("A shiny red tin toy car parked under a small tin streetlamp, warm glow", "The wind-up key slows to a stop as the polished car rests under the lamp",
   "locked", False, None, None)],
 end="Quick Sigorta and KASKONOMİQ logos from official files", v916="a toy street with tall buildings", spin="shots 3-4 (the dent that heals)", bumper="the wind-up key")

# ------------------------------------------------------------------ v2 remakes (owner 2 Dec 2026: quick, dyness, smokva and shipbottle
# were "too childish" -> new scripts in a modern, photoreal, premium commercial style: real materials, real scale, real light; no toys,
# miniatures, tilt-shift, cartoon props or object-to-object morphs. Hero moments use what LTX does best: light sweeps, liquids, macro,
# slow camera moves, day-to-night light changes. Hard cuts between shots in the edit, so no end-keyframe morph chains.
F["quick2"] = dict(n=11, brand="Quick Sigorta", title="Second Shine", look="black-studio automotive commercial, light-sweep reveal",
 refs={}, music="modern cinematic electronic, deep pulse, clean synth stabs, confident build, 100 bpm, D minor, sleek automotive commercial",
 shots=[
  ("Extreme macro of the slightly faded, dusty red paint of an older family hatchback, fine swirl scratches, a single drop of water on the paint, dark studio, one soft key light",
   "The single water drop slowly runs down the curved red paint, catching the light, as the camera glides along the body line", "slow macro glide", False, None, None),
  ("A ten-year-old red family hatchback with faded paint standing alone in a dark minimalist studio, glossy black floor, one soft overhead light, three-quarter front view, plain number plate",
   "The camera orbits slowly around the car as soft light moves across its body, revealing its honest, well-used paint", "slow orbit", True, None, None),
  ("Side view of a red family hatchback in a dark studio, a thin vertical line of bright white light standing at the front of the car, black glossy floor",
   "The thin wall of white light sweeps slowly from the front to the back of the car, and behind it the paint turns deep, glossy and flawless with crisp reflections", "locked side view", True, None, None),
  ("A glossy red family hatchback driving through a wet city street at night, neon and street-light reflections on the asphalt, low tracking angle",
   "The car drives steadily forward, reflections sliding over its polished paint and the wet road", "low tracking", False, None, None),
  ("A glossy red family hatchback parked in a dark studio, rim light tracing its silhouette, polished black floor reflecting it, front three-quarter hero view",
   "The rim light slowly brightens along the roofline as the camera eases in toward the car", "slow push-in", False, None, None)],
 end="Quick Sigorta and KASKONOMİQ logos from official files", v916="the car framed tall from the front corner, light sweep vertical", spin="shot 3 (the light sweep)", bumper="the rim light tracing the silhouette")
F["dyness2"] = dict(n=12, brand="Dyness", title="Lights Stay On", look="architectural day-to-night, premium product macro",
 refs={"battery": ("https://www.dyness.com/dl5-0f-low-voltage-storage-batteries-household-use",
                   "official product photo of the DL5.0F residential battery (front view) as the image-edit reference for shots 1 and 5")},
 music="modern ambient electronic, warm analog pads, soft piano, gentle pulse, hopeful build, 96 bpm, C major, clean technology",
 shots=[
  ("The home battery from image 1 mounted on a clean white wall, soft morning sunlight raking across its smooth casing, macro close-up with shallow depth of field",
   "Soft sunlight slides slowly across the battery casing as the camera glides along it", "slow lateral glide", False, None, "battery"),
  ("Aerial view of a modern house roof covered in dark solar panels in bright midday sun, green garden around it",
   "The camera drifts slowly over the solar panels as sunlight glints across them one row after another", "drone drift", False, None, None),
  ("A modern single-storey house with large glass windows at sunset, neighbouring houses along the street, calm suburban street, wide view",
   "The sky turns from sunset to deep blue night; the neighbouring houses go dark while this house stays warmly lit from inside", "locked wide", True, None, None),
  ("A warm minimalist living room at night seen through a large window, soft lamps on, wooden floor, plants, nobody inside",
   "The camera glides slowly toward the window, the warm light steady and calm inside", "slow dolly-in", True, None, None),
  ("The home battery from image 1 on a garage wall at night, its small status light glowing softly, warm light spilling in from the house",
   "The status light pulses gently as the camera eases in toward the battery", "slow push-in", False, None, "battery")],
 end="Dyness logo + DL5.0F model name from official files", v916="the battery and the lit window framed tall", spin="shot 3 (the street goes dark, the house stays lit)", bumper="the status light pulse")
F["smokva2"] = dict(n=13, brand="Smokva Bay", title="Morning in the Bay", look="luxury travel cinematography, natural light",
 refs={}, music="modern mediterranean chill, warm nylon guitar, soft deep house groove, airy pads, 96 bpm, A minor, sunlit, elegant",
 shots=[
  ("Still life of a few ripe purple figs on white linen beside a glass of water, early morning sun through a window, soft shadows, shallow depth of field",
   "Morning sunlight slowly moves across the figs and the glass, light dancing through the water onto the linen", "slow push-in", False, None, None),
  ("Aerial view of a turquoise Adriatic bay at sunrise, pale limestone cliffs, pine and olive trees, perfectly calm clear water",
   "The camera glides forward over the clear turquoise water toward the cliffs as the first sunlight touches them", "drone glide", True, None, None),
  ("The edge of an infinity pool merging with the calm sea at golden hour, stone deck, nobody around",
   "Tiny ripples move across the pool toward the edge where the water meets the sea, the light glowing gold", "slow dolly", True, None, None),
  ("White linen curtains in an open stone doorway, a sunlit terrace and the blue sea beyond, nobody inside",
   "A gentle sea breeze lifts the linen curtains as the camera moves slowly through the doorway toward the sea", "slow dolly-through", False, None, None),
  ("The calm bay at blue hour seen from high above, warm lights scattered along the wooded shoreline, first stars",
   "The camera pulls back slowly and rises as the shoreline lights reflect on the still water", "drone pull-back", False, None, None)],
 end="Smokva Bay and Nammos logos + client-approved opening line from official files", v916="the doorway and the cliffs framed tall", spin="shots 2-3 (bay to pool edge)", bumper="the curtains lifting")
F["onedrop"] = dict(n=14, brand=None, title="One Drop", look="photoreal nature, macro to aerial scale",
 refs={}, music="modern cinematic, felt piano, deep strings, airy synth swells, slow build to wide, 80 bpm, D major, awe, nature",
 shots=[
  ("Extreme macro of a single clear water droplet hanging from the tip of a green leaf at dawn, soft golden backlight, dark blurred forest behind",
   "The droplet slowly grows heavier and trembles on the leaf tip, light refracting through it", "locked macro", False, None, None),
  ("Extreme macro of a clear water droplet falling onto a still dark water surface, golden backlight, high-speed photography",
   "In slow motion the drop hits the surface, a perfect crown splash rises and rings spread outward", "locked macro slow motion", True, None, None),
  ("Underwater view looking up at the sunlit surface of a clear sea, light rays streaming down through blue water",
   "The camera rises slowly toward the shimmering surface as sun rays sway through the water", "slow rise", True, None, None),
  ("Aerial view of powerful ocean waves rolling onto a black volcanic sand beach, white foam patterns on dark sand",
   "Waves roll in and spread white lace-like foam across the black sand as the camera drifts overhead", "top-down drift", False, None, None),
  ("Vast open ocean at sunset from high above, golden light path on the water, scattered clouds",
   "The camera pulls back and rises slowly, the golden light path shimmering across the endless ocean", "drone pull-back", False, None, None)],
 end="our end card (BIG DOGMA · AI STUDIO | MK)", v916="the drop and the light rays framed tall", spin="shots 1-2 (the drop falls)", bumper="the crown splash")
ORDER2 = ["quick2", "dyness2", "smokva2", "onedrop"]

ORDER = ["riviera", "smokva", "dyness", "clonakilty", "eldrive", "swissarabian", "shipbottle", "quick"]
def build(fid):
    f = F[fid]; D = os.path.join(HERE, "films", fid); os.makedirs(os.path.join(D, "keyframes"), exist_ok=True)
    jobs, kfs = [], []
    for i, (kf, mo, cam, dev, endkf, ref) in enumerate(f["shots"], 1):
        rs, re_ = (None, ref[4:]) if ref and ref.startswith("end:") else (ref, None)
        for asp in ("h", "v"):
            w, h = SIZE[asp]; sid = f"{fid}_s{i}_{asp}"
            vert = " Vertical 9:16 composition, subject centred." if asp == "v" else " Wide 16:9 composition."
            if kf == "=prev_end": start = f"{fid}_s{i - 1}_{asp}_e.png"          # continuous take: this shot starts where the last one ended
            else:
                start = f"{sid}.png"
                kfs.append(dict(file=start, w=w, h=h, prompt=kf + vert + " Photorealistic, high detail.", mode="edit" if rs else "t2i", ref=rs))
            if endkf: kfs.append(dict(file=f"{sid}_e.png", w=w, h=h, prompt=endkf + vert + " Photorealistic, high detail.", mode="edit" if re_ else "t2i", ref=re_))
            # 9:16 always distilled (concept rule); dev hero shots get 2 candidates in 16:9
            cands = [1, 2] if (dev and asp == "h") else [1]
            for c in cands:
                m = DEV if (dev and asp == "h") else DIS
                j = dict(id=f"{sid}" + (f"_c{c}" if len(cands) > 1 else ""), w=w, h=h, frames=FRAMES, seed=9100 + 20 * f["n"] + i + 10 * (c - 1),
                         start=start, prompt=f"{mo}. Camera: {cam}." + (TR if endkf else "") + STY, strength=.8 if endkf else .85, **m)
                if endkf: j["end"] = f"{sid}_e.png"
                jobs.append(j)
    json.dump({"fps": FPS, "steps": 8, "cfg": 1.0, "strength": .85, "negative": NEG, "film": fid, "jobs": jobs}, open(f"{D}/jobs.json", "w"), indent=1, ensure_ascii=False)
    json.dump({"film": fid, "references": {k: {"url": u, "use": x} for k, (u, x) in f["refs"].items()}, "keyframes": kfs}, open(f"{D}/keyframes/kf_prompts.json", "w"), indent=1, ensure_ascii=False)
    nd = sum(1 for j in jobs if j["model"] == "dev"); ns = len(jobs) - nd
    t = [f"# {f['title']}" + (f" · {f['brand']}" if f["brand"] else " · non-branded showcase"), "",
         f"Visual language: {f['look']}. Concept: `leads_research/SHOWCASE_CONCEPTS_2026-12-01.md`.", "",
         f"Clips: {len(jobs)} ({nd} dev, {ns} distilled) = 5 shots × 16:9 + 9:16; dev hero shots have 2 candidates in 16:9, every 9:16 clip is distilled.",
         f"Keyframes: {len(kfs)} (`keyframes/kf_prompts.json`; `edit` = Qwen-Image-Edit on the official product photo, `t2i` = Qwen-Image).", "",
         "| Shot | Model (16:9) | Camera | Motion |", "|---|---|---|---|"]
    for i, (kf, mo, cam, dev, endkf, ref) in enumerate(f["shots"], 1):
        t.append(f"| {i} | {'dev ×2' if dev else 'distilled'}{' · starts on shot ' + str(i - 1) + ' end frame' if kf == '=prev_end' else ''}{' + end kf' if endkf else ''}{' · product ref' if ref else ''} | {cam} | {mo} |")
    t += ["", f"- End frame: {f['end']}.", f"- 9:16: {f['v916']}.", f"- Spin-off (6–10 s): {f['spin']}.", f"- Bumper (6 s): {f['bumper']}.",
          f"- Music (ACE-Step tags): `{f['music']}`.", "- Sound: generated ambient/foley from the clips; no voice-over unless the client asks."]
    if f["refs"]: t += ["", "Official references (download on the box at run time; never store in the repo):"] + [f"- {k}: {u} — {x}" for k, (u, x) in f["refs"].items()]
    if f["brand"]: t += ["", f"End card: \"Concept film · not commissioned by {f['brand']}\" + BIG DOGMA · AI STUDIO | MK. AI disclosure from frame 1."]
    else: t += ["", "End card: BIG DOGMA · AI STUDIO | MK. AI disclosure from frame 1."]
    open(f"{D}/README.md", "w").write("\n".join(t) + "\n")
    return len(jobs), nd, ns, len(kfs)
if __name__ == "__main__":
    import sys
    T = [0, 0, 0, 0]
    for fid in (sys.argv[1:] or ORDER):
        r = build(fid); T = [a + b for a, b in zip(T, r)]; print(f"{fid:13s} clips {r[0]:3d}  dev {r[1]:2d}  distilled {r[2]:2d}  keyframes {r[3]:2d}")
    print(f"{'TOTAL':13s} clips {T[0]:3d}  dev {T[1]:2d}  distilled {T[2]:2d}  keyframes {T[3]:2d}")
