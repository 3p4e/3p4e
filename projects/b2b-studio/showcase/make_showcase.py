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
# v2 (5 Dec 2026 bake-off, docs/METHOD_model_judging_2026-12-05.md): every shot on the full-precision dev model, 30 steps, CFG 3.5, at
# 1536x864 (3.6 min per clip on an RTX PRO 6000; fewer steps smeared moving objects); SHOWCASE_LEGACY=1 = old 8-step distilled at 1280x704.
LEGACY = os.environ.get("SHOWCASE_LEGACY") == "1"
DEV = dict(model="dev", steps=30, cfg=3.5)
DIS = dict(model="distilled", steps=8, cfg=1.0) if LEGACY else DEV
SIZE = {"h": (1280, 704), "v": (704, 1280)} if LEGACY else {"h": (1536, 864), "v": (864, 1536)}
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

# ------------------------------------------------------------------ v3: three films per company (owner 2 Dec: "all the companies have three
# videos each"). Same photoreal premium style; one dev hero shot per film (2 candidates), the rest distilled; products from the official photos.
def _f(n, brand, title, look, refs, music, shots, end, v916, spin, bumper):
    return dict(n=n, brand=brand, title=title, look=look, refs=refs, music=music, shots=shots, end=end, v916=v916, spin=spin, bumper=bumper)
_YACHT = {"yacht": ("https://www.rivieraaustralia.com/models/6200-sport-yacht-platinum-edition/", "official exterior photo of the Riviera motor yacht")}
_WSK = {"bottle": ("https://clonakiltydistillery.ie/", "official photo of the Clonakilty Galley Head bottle")}
_EV = {"station": ("https://www.eldrive.eu/", "official photo of an Eldrive charging station")}
_SA = {"bottle": ("https://uae.swissarabian.com/products/shaghaf-oud-marine", "official photo of the Shaghaf Oud Marine bottle")}
_BAT = {"battery": ("https://www.dyness.com/dl5-0f-low-voltage-storage-batteries-household-use", "official photo of the DL5.0F battery")}
_CAR = {"car": ("(the approved unbranded car keyframe of quick2, shot 2)", "the same generic red hatchback in every Quick film")}
F["riviera_b"] = _f(21, "Riviera", "Golden Hour Lines", "product cinematography at golden hour", _YACHT,
 "luxury cinematic ambient, warm strings, soft piano, slow build, 84 bpm, D major, golden hour sea", [
  ("Macro of the white gelcoat hull curve of the yacht from image 1, golden sunlight and water reflections dancing on the hull", "Golden water reflections ripple slowly across the white hull as the camera glides along its curve", "slow macro glide", False, None, "yacht"),
  ("Teak deck and polished stainless steel rail of a luxury motor yacht at golden hour, calm sea beyond, nobody on deck", "Soft golden light slides along the teak and the rail as the camera glides slowly toward the bow", "slow glide", False, None, None),
  ("Aerial view of the yacht from image 1 cruising across a calm sea at sunset, a long white wake behind it", "The camera orbits slowly around the cruising yacht as its wake glows gold in the low sun", "aerial orbit", True, None, "yacht"),
  ("Low angle at the waterline, the bow of the yacht from image 1 cutting through calm blue water, fine spray in the sunlight", "The bow slices smoothly through the water, fine spray sparkling in the sunlight", "low tracking", False, None, "yacht"),
  ("The yacht from image 1 at anchor at night under a starry sky, turquoise underwater lights glowing around the hull", "The underwater lights shimmer on the gentle swell as the stars turn slowly overhead", "locked", False, None, "yacht")],
 "Riviera logo + model name from official files", "the hull and the wake framed tall", "shot 3 (sunset orbit)", "the underwater lights")
F["riviera_c"] = _f(22, "Riviera", "Into the Cove", "aerial travel cinematography", _YACHT,
 "modern cinematic electronic, airy pads, soft pulse, adventurous build, 98 bpm, A major, sunlit sea", [
  ("Top-down aerial view of the yacht from image 1 gliding over clear turquoise shallows above white sand", "The yacht glides over the turquoise shallows, its shadow sliding across the white sand below", "top-down follow", False, None, "yacht"),
  ("Aerial view of the yacht from image 1 entering a cove between tall limestone cliffs, deep blue water, morning sun", "The camera follows the yacht slowly into the cove as sunlight reaches the cliffs", "drone follow", True, None, "yacht"),
  ("The swim platform of a luxury motor yacht at water level, clear sea glittering, teak steps, nobody around", "Small waves lap at the swim platform and the sunlight glitters on the clear water", "locked low", False, None, None),
  ("Underwater view looking up at the white hull of a motor yacht floating on clear turquoise water, sun rays around it", "Sun rays sway through the water around the floating hull as the camera drifts slowly", "underwater drift", False, None, None),
  ("The yacht from image 1 silhouetted against a red sunset on a calm sea, wide view", "The yacht cruises slowly across the sunset reflection on the calm sea", "slow pan", False, None, "yacht")],
 "Riviera logo from official files", "the cliffs and the cove framed tall", "shot 2 (into the cove)", "the sunset silhouette")
F["clonakilty_b"] = _f(23, "Clonakilty Distillery", "From Barley to Bottle", "craft cinematography, warm natural light", _WSK,
 "celtic modern cinematic, low whistle, warm strings, soft frame drum, 80 bpm, D major, craft and land", [
  ("A field of golden barley on the Atlantic coast at golden hour, sea and cliffs beyond, wind moving the stalks", "Wind moves through the golden barley in slow waves as the camera glides low over the field", "low glide", False, None, None),
  ("Extreme macro of golden barley grains with dew drops in the early morning light, shallow depth of field", "Dew drops glisten on the barley grains as soft morning light grows", "slow macro push", False, None, None),
  ("A gleaming copper pot still in a dark distillery, warm light on the copper, a soft wisp of steam rising", "Warm light glides across the curved copper as a soft wisp of steam rises", "slow orbit", True, None, None),
  ("Macro of an oak cask with a single drop of amber whiskey running down the dark wood, warm light", "The amber drop runs slowly down the oak grain, catching the warm light", "macro locked", False, None, None),
  ("The bottle from image 1 standing on the head of an oak barrel in a warm dim warehouse, soft window light", "Dust motes drift through the window light as the camera eases toward the bottle", "slow push-in", False, None, "bottle")],
 "Clonakilty logo + Galley Head from official files", "the still and the bottle framed tall", "shot 3 (copper still)", "the amber drop")
F["clonakilty_c"] = _f(24, "Clonakilty Distillery", "Atlantic Light", "moody coastal cinematography", _WSK,
 "atmospheric celtic cinematic, cello, low whistle, deep drums, storm then warmth, 72 bpm, D minor, atlantic night", [
  ("Powerful Atlantic waves crashing against dark rocks on a rugged coast at dusk, spray in the wind", "Slow-motion waves crash and burst into white spray against the dark rocks", "locked wide slow motion", True, None, None),
  ("A white lighthouse on a cliff at night, its beam sweeping through sea mist over the dark ocean", "The lighthouse beam sweeps slowly through the drifting sea mist", "locked", False, None, None),
  ("Rain running down a cottage window at night, a warm fire glowing inside, a crystal glass of amber whiskey on the sill", "Raindrops run down the window as the firelight flickers through the whiskey", "slow push-in", False, None, None),
  ("Extreme macro of amber whiskey swirling in a crystal glass, light refracting through it, dark background", "The amber whiskey swirls slowly, light refracting through the curves of the liquid", "macro orbit", False, None, None),
  ("The bottle from image 1 on a stone windowsill at dusk, the stormy sea beyond the glass, warm lamp light", "The lamp light glows steadily on the bottle as the waves roll outside", "slow push-in", False, None, "bottle")],
 "Clonakilty logo + Galley Head from official files", "the lighthouse and the window framed tall", "shot 1 (the waves)", "the lighthouse beam")
F["eldrive_b"] = _f(25, "Eldrive", "Charged at Dawn", "urban dawn cinematography", _EV,
 "modern electronic, warm pads, soft pulse, sunrise build, 100 bpm, C major, clean energy", [
  ("The charging station from image 1 standing in a quiet parking area at dawn, light mist, soft pink sky", "The mist drifts slowly around the charging station as the sky brightens", "slow push-in", False, None, "station"),
  ("Aerial view of a city at dawn, soft light trails of early traffic on the boulevards, mountains on the horizon", "The camera glides over the waking city as light trails flow along the boulevards", "drone glide", True, None, None),
  ("Close-up of a charging connector plugged into an electric car's port, a ring of blue light glowing around it, nobody in frame", "The blue light ring pulses gently as the charge flows", "macro locked", False, None, None),
  ("A white electric car of generic design with no badges driving along a coastal road at sunrise, blank plate", "The car drives smoothly along the coastal road as the sun rises over the sea", "tracking", False, None, None),
  ("A row of the charging stations from image 1 at night, their lights reflected in wet asphalt", "Reflections ripple softly in the wet asphalt as the station lights glow", "slow lateral dolly", False, None, "station")],
 "Eldrive logo from official files", "the station and the city framed tall", "shot 2 (the waking city)", "the blue light ring")
F["eldrive_c"] = _f(26, "Eldrive", "Four Seasons", "seasonal landscape cinematography", _EV,
 "ambient electronic, glassy pads, soft piano, steady pulse, 92 bpm, E minor, journey through the year", [
  ("The charging station from image 1 by a mountain road in spring, blossoming trees, soft morning light", "Petals drift slowly past the charging station in the light breeze", "slow orbit", False, None, "station"),
  ("A winding mountain pass in autumn, golden forests, a single electric car of generic design driving through", "The camera follows the car along the winding pass through the golden forest", "drone follow", True, None, None),
  ("The charging station from image 1 in falling snow at night, its lights glowing softly through the snowflakes", "Snow falls softly past the glowing station", "locked", False, None, "station"),
  ("A highway at night seen from above, long light trails of traffic flowing through a valley", "Light trails flow smoothly along the highway through the dark valley", "top-down drift", False, None, None),
  ("The charging station from image 1 on a summer evening by the sea, warm sunset light, calm water", "The warm light fades slowly as the station lights come on", "slow push-in", False, None, "station")],
 "Eldrive logo from official files", "the mountain road framed tall", "shot 2 (the autumn pass)", "snow on the station")
F["swissarabian_b"] = _f(27, "Swiss Arabian", "Oud", "dark luxury macro", _SA,
 "arabic modern cinematic, oud, soft frame drum, deep strings, slow and sensual, 70 bpm, D minor, luxury night", [
  ("Macro of dark agarwood chips on black stone, a thin wisp of fragrant smoke rising, warm rim light", "The thin smoke rises and curls slowly in the warm light", "macro locked", False, None, None),
  ("Golden perfume liquid swirling in slow motion inside a faceted glass vessel, warm light refracting through it, black background", "The golden liquid swirls slowly, light refracting through every facet", "slow orbit", True, None, None),
  ("Deep red rose petals with dew falling slowly onto black glass, soft light", "The rose petals drift down and settle softly on the black glass", "locked slow motion", False, None, None),
  ("Desert dunes at sunrise, wind lifting fine sand from the crests, warm long shadows", "Wind lifts fine golden sand off the dune crests as the sun rises", "slow pan", False, None, None),
  ("The perfume bottle from image 1 on black reflective glass, golden light rising behind it", "The golden light slowly rises behind the bottle, its reflection deepening", "slow push-in", False, None, "bottle")],
 "Swiss Arabian logo from official files", "the vessel and the bottle framed tall", "shot 2 (the golden swirl)", "the rose petals")
F["swissarabian_c"] = _f(28, "Swiss Arabian", "Marine", "fresh aquatic luxury", _SA,
 "modern ambient, airy synths, soft oud phrases, gentle waves, 84 bpm, A minor, fresh sea", [
  ("Underwater view of clear turquoise sea with sun rays streaming down, a few bubbles rising", "Sun rays sway through the turquoise water as bubbles rise slowly", "slow rise", False, None, None),
  ("A turquoise wave curling in slow motion, sunlight shining through the water, white spray at the crest", "The wave curls slowly, sunlight glowing through the turquoise water", "locked slow motion", True, None, None),
  ("Macro of water droplets on teal glass, soft light, shallow depth of field", "The droplets slide slowly down the teal glass, catching the light", "macro glide", False, None, None),
  ("White sand and sea foam at sunset, a thin wave spreading across the sand", "The thin wave spreads and retreats across the white sand, the foam glowing in the sunset", "top-down locked", False, None, None),
  ("The perfume bottle from image 1 on a wet dark rock with fine sea spray, cool blue light", "Fine sea spray drifts past the bottle as the light shimmers", "slow push-in", False, None, "bottle")],
 "Swiss Arabian logo + Shaghaf Oud Marine from official files", "the wave and the bottle framed tall", "shot 2 (the wave)", "droplets on teal glass")
F["dyness_b"] = _f(29, "Dyness", "Quiet Power", "clean technology cinematography", _BAT,
 "modern minimal electronic, soft piano, warm pads, gentle pulse, 92 bpm, C major, calm confidence", [
  ("Macro of the brushed white casing of the battery from image 1, a soft light line moving across it", "A soft line of light travels slowly across the smooth casing", "macro glide", False, None, "battery"),
  ("Sunrise over a modern house roof covered in dark solar panels, light sweeping across the panels", "The rising sun sweeps golden light across the solar panels row by row", "drone drift", True, None, None),
  ("A modern kitchen at night, warm light on, heavy rain on the large window, city lights blurred beyond, nobody inside", "Rain streams down the window as the kitchen stays warm and bright", "slow dolly", False, None, None),
  ("A clean modern garage at night with a generic white electric car charging, warm light, no badges, blank plate", "The charging light glows softly as the camera glides along the car", "slow glide", False, None, None),
  ("The battery from image 1 on a clean wall in soft morning light, a green plant beside it", "Soft morning light grows slowly across the wall and the battery", "slow push-in", False, None, "battery")],
 "Dyness logo + DL5.0F from official files", "the battery and the roof framed tall", "shot 2 (sunrise on the panels)", "the light line on the casing")
F["dyness_c"] = _f(30, "Dyness", "Through the Storm", "weather drama, architectural night", _BAT,
 "cinematic electronic, low pulse, tense pads, release into warm chords, 88 bpm, E minor to E major, storm and calm", [
  ("Dark storm clouds rolling over a row of modern suburban houses at dusk, distant lightning", "The storm clouds roll in fast over the houses as distant lightning flickers", "locked wide timelapse", False, None, None),
  ("A rainy suburban street at night during a storm, every house dark except one modern house glowing warmly", "Rain sweeps across the dark street while the one house stays warmly lit", "slow push-in", True, None, None),
  ("Inside a warm living room at night, a lamp glowing, rain on the window, nobody inside", "The lamp glows steadily as rain runs down the window", "locked", False, None, None),
  ("Morning after the storm, sunlight breaking through clouds over a modern house roof with solar panels, wet surfaces glistening", "Sunbeams break through the clouds and the wet roof glistens", "drone rise", False, None, None),
  ("The battery from image 1 on a garage wall, its status light glowing, morning light coming through the door", "The status light glows calmly as the morning light spreads", "slow push-in", False, None, "battery")],
 "Dyness logo from official files", "the lit house framed tall", "shot 2 (the house that stays lit)", "the status light")
F["quick_b"] = _f(31, "Quick Sigorta", "Rain Check", "night city automotive", _CAR,
 "modern cinematic electronic, deep pulse, rain ambience, confident build, 96 bpm, D minor, night city", [
  ("Extreme macro of rain drops beading on glossy red car paint at night, city lights blurred in the drops", "Rain drops bead and roll slowly over the glossy paint", "macro glide", False, None, None),
  ("The car from image 1 driving through heavy rain on a city street at night, neon reflections, blank plate", "The car drives steadily through the rain, reflections sliding over its paint", "low tracking", True, None, "car"),
  ("Rain on a windshield seen from outside at night, wipers sweeping, soft city bokeh behind", "The wipers sweep the rain away in a steady rhythm", "locked", False, None, None),
  ("The car from image 1 parked under a streetlight as the rain stops, wet asphalt shining, blank plate", "The last drops fall as the streetlight glows on the wet car", "slow push-in", False, None, "car"),
  ("The car from image 1 in a dark studio, glossy and clean, soft rim light, blank plate", "The rim light brightens along the roofline as the camera eases in", "slow push-in", False, None, "car")],
 "Quick Sigorta and KASKONOMİQ logos from official files", "the car framed tall in the rain", "shot 2 (through the rain)", "rain drops on the paint")
F["quick_c"] = _f(32, "Quick Sigorta", "Every Mile", "road-trip landscape automotive", _CAR,
 "uplifting modern acoustic electronic, guitar, soft drums, warm build, 104 bpm, G major, open road", [
  ("Low macro of a car tyre rolling over wet autumn leaves on a quiet road, soft light", "The tyre rolls slowly over the wet leaves", "low tracking", False, None, None),
  ("The car from image 1 on a winding mountain road at sunset, golden light, blank plate", "The camera follows the car along the winding road as the sun sets", "drone follow", True, None, "car"),
  ("The car from image 1 on a quiet tree-lined road in autumn, golden leaves falling, blank plate", "Golden leaves fall slowly as the car drives through", "slow tracking", False, None, "car"),
  ("The car from image 1 parked by the sea at golden hour, calm water, blank plate", "Small waves roll in as the golden light warms the car", "slow orbit", False, None, "car"),
  ("The car from image 1 under a carport at night, warm house light, blank plate", "The warm light glows steadily on the parked car", "locked", False, None, "car")],
 "Quick Sigorta and KASKONOMİQ logos from official files", "the mountain road framed tall", "shot 2 (the mountain road)", "the tyre on the leaves")
F["smokva_b"] = _f(33, "Smokva Bay", "Stone and Sea", "luxury travel cinematography", {},
 "modern mediterranean chill, nylon guitar, soft house groove, airy pads, 98 bpm, D minor, sunlit stone", [
  ("Sunlit pale limestone wall with the shadows of fig leaves moving on it, warm morning light", "The fig-leaf shadows sway softly across the warm stone", "locked", False, None, None),
  ("Aerial view of a turquoise cove on the Montenegro coast, a small boat leaving a white wake, pine-covered cliffs", "The camera glides over the cove as the boat's wake spreads across the turquoise water", "drone glide", True, None, None),
  ("An olive grove at golden hour, low sun shining through silver leaves, dry grass", "Light flickers through the olive leaves as the camera moves slowly between the trees", "slow dolly", False, None, None),
  ("A terrace dinner table set with white linen and glasses at sunset by the sea, nobody seated", "The tablecloth moves softly in the sea breeze as the sun sets", "slow push-in", False, None, None),
  ("A pool glowing turquoise at night under the stars on a stone terrace above the sea", "The pool light ripples gently under the stars", "slow pull-back", False, None, None)],
 "Smokva Bay and Nammos logos from official files", "the cove framed tall", "shot 2 (the cove)", "fig-leaf shadows")
F["smokva_c"] = _f(34, "Smokva Bay", "Slow Days", "lifestyle still-life cinematography", {},
 "warm mediterranean acoustic, nylon guitar, light percussion, airy, 90 bpm, A minor, slow summer", [
  ("An espresso cup on a stone terrace table in early morning sun, the calm sea behind, soft shadows", "Steam rises slowly from the espresso as the morning light grows", "slow push-in", False, None, None),
  ("An empty white hammock between two pine trees above the sea, swaying gently in the breeze", "The hammock sways gently as the pine branches move in the breeze", "locked", False, None, None),
  ("A white sailboat gliding across a calm bay at sunset, golden light, wooded hills", "The sailboat glides slowly across the golden water", "drone orbit", True, None, None),
  ("Lanterns glowing on a stone terrace at dusk, bougainvillea, the sea fading to blue", "The lantern flames flicker softly as dusk falls", "slow dolly", False, None, None),
  ("The calm bay at night from above, scattered warm lights along the shore, moon reflection", "The moon's reflection shimmers on the still water", "slow pull-back", False, None, None)],
 "Smokva Bay and Nammos logos from official files", "the hammock and the sail framed tall", "shot 3 (the sailboat)", "the lanterns")
ORDER3 = ["riviera_b", "riviera_c", "clonakilty_b", "clonakilty_c", "eldrive_b", "eldrive_c", "swissarabian_b", "swissarabian_c",
          "dyness_b", "dyness_c", "quick_b", "quick_c", "smokva_b", "smokva_c"]

# ------------------------------------------------------------------ flexible-LED concept films 4 and 5 (owner 2 Dec: "2 more concept flexled
# videos and deploy them"): generic (no maker named), photoreal premium, screens show abstract content only (no text, no logos).
F["flexled_d"] = _f(41, None, "Light in Motion", "photoreal LED installations, abstract content", {},
 "modern cinematic electronic, glassy synth arpeggio, deep pulse, sleek build, 104 bpm, F minor, technology showcase", [
  ("Extreme macro of a thin flexible LED module curving gently on a black surface, tiny RGB pixels glowing in a smooth colour gradient", "The colour gradient flows slowly across the curved module, pixels shimmering", "macro glide", True, None, None),
  ("A huge curved LED wall in a dark exhibition hall showing slow flowing liquid waves of blue and violet light, polished floor reflecting it, nobody inside", "The liquid light waves flow across the curved wall and shimmer in the floor reflection", "slow dolly", False, None, None),
  ("A tall cylindrical LED column in a modern mall atrium showing deep blue ocean waves wrapping around it, soft daylight, empty atrium", "The ocean waves roll around the cylindrical screen as the camera circles slowly", "slow orbit", False, None, None),
  ("A glass shopfront at night with a transparent LED film showing soft glowing abstract jellyfish shapes floating in the window, street reflections", "The glowing shapes drift slowly across the transparent screen while the street lights reflect in the glass", "slow push-in", False, None, None),
  ("An empty virtual production stage with a curved LED volume showing a vast sunlit desert landscape, dark studio floor, film lights", "The desert scene on the LED volume shifts slowly as the camera tracks across the empty stage", "tracking", False, None, None)],
 "our end card (BIG DOGMA · AI STUDIO | MK)", "the column and the shopfront framed tall", "shots 1-2 (pixels to wall)", "the colour gradient on the module")
F["flexled_e"] = _f(42, None, "Shape of Light", "sculptural LED forms, abstract content", {},
 "ambient modern electronic, airy pads, soft pulse, elegant build, 96 bpm, C major, sculptural light", [
  ("A thin flexible LED panel draped in a soft S-curve over a black acrylic stand in a dark studio, glowing with a warm amber to teal gradient", "The gradient slowly travels along the S-curve of the panel", "slow orbit", False, None, None),
  ("A large spherical LED display hanging in a dark museum hall showing a slowly turning textured sphere of swirling clouds and oceans, nobody around", "The sphere's image turns slowly as the camera moves gently around it", "slow orbit", True, None, None),
  ("A wave-shaped LED ceiling in an elegant hotel lobby glowing with soft green and violet aurora light, marble floor, empty lobby", "The aurora light ripples slowly along the wavy ceiling", "slow dolly", False, None, None),
  ("A flexible LED ribbon spiralling around a white spiral staircase in a modern atrium, glowing with a slow rising wave of light", "A wave of light rises slowly up the LED ribbon along the staircase", "crane up", False, None, None),
  ("A curved corner LED billboard on a city rooftop at night showing glossy abstract 3D shapes appearing to float out of the corner, no text", "The abstract 3D shapes rotate and seem to float out of the curved corner screen", "slow push-in", False, None, None)],
 "our end card (BIG DOGMA · AI STUDIO | MK)", "the staircase and the billboard framed tall", "shot 2 (the sphere)", "the light wave on the staircase")
ORDER4 = ["flexled_d", "flexled_e"]
# Wave 2 sector films (owner 3 Dec 2026: "do and create all that you suggest"): eight non-branded demo films for the sectors the 400-company
# research asked for most (clinics 20, furniture 15, banking 14, education 13, spa/mountain hotels 9, water 7, cosmetics, heat pumps).
# Shot lists from leads research SECTORS_consumer.md / SECTORS_industrial.md (banking and education written to the same rules):
# photoreal only, no readable text or logos, no close-up faces or hands, people only as distant silhouettes.
F["sec_cosmetics"] = _f(43, None, "First Light", "luxury still-life cinematography, morning light", {},
 "soft sustained piano and airy pads, slow tempo, clean and calm, no percussion, 70 bpm, E major, morning skincare", [
  ("A clear glass dropper bottle with amber serum standing on pale stone in darkness, a blade of warm sunrise light falling across it, no label", "A blade of warm sunrise light slides slowly across the glass bottle", "locked", False, None, None),
  ("Extreme macro of amber serum inside a clear glass bottle, a single air bubble suspended in the liquid, soft warm backlight", "A single air bubble rises slowly through the amber liquid as the camera pushes in", "slow macro push", False, None, None),
  ("A drop of amber serum falling from a glass pipette tip into a shallow pool of the same liquid on pale stone, soft light", "The drop falls in slow motion and fine ripples spread outwards across the liquid", "macro locked slow motion", True, None, None),
  ("The unlabelled glass dropper bottle on wet pale stone with fine water mist drifting behind it, soft daylight", "Fine mist drifts behind the bottle as the camera makes a slow quarter orbit", "slow quarter orbit", False, None, None),
  ("Wide still life of the unlabelled glass bottle beside a sprig of green leaves and a folded linen cloth on pale stone in full morning light", "Morning light fills the scene as the camera pulls back very slowly", "slow pull back", False, None, None)],
 "our end card (BIG DOGMA · AI STUDIO | MK)", "the bottle framed tall", "shot 3 (the drop)", "the rising bubble")
F["sec_furniture"] = _f(44, None, "The Kitchen at Seven", "architectural interior cinematography, natural light", {},
 "warm upright piano with soft brushed rhythm, relaxed and domestic, medium-slow, 82 bpm, F major, home morning", [
  ("A dark handleless modern kitchen with a veined stone island before sunrise, tall window, the first pale daylight entering, nobody in the room", "The first daylight enters through the tall window and travels slowly across the stone worktop", "slow push-in", False, None, None),
  ("Close view of a veined white stone worktop edge meeting matt oak cabinetry, soft morning light", "The camera slides slowly along the joint between the stone and the oak", "slow lateral slide", False, None, None),
  ("Steam rising from a plain steel kettle on a black hob in a shaft of morning sunlight, modern kitchen, nobody in frame", "Steam curls up slowly through the shaft of sunlight", "locked", False, None, None),
  ("A half-open drawer of a kitchen island showing neat wooden organisers and ceramic bowls, warm light", "The camera drifts slowly past the open drawer at counter height", "slow drift", False, None, None),
  ("Wide view of a modern oak and stone kitchen in full warm morning light, a bowl of lemons on the island, nobody in the room", "Warm morning light settles over the kitchen as the camera pulls back slowly", "slow pull back", True, None, None)],
 "our end card (BIG DOGMA · AI STUDIO | MK)", "the island and the window framed tall", "shot 5 (the full kitchen)", "the kettle steam")
F["sec_water"] = _f(45, None, "Source", "nature cinematography, aerial to macro", {},
 "open ambient strings with a soft high piano figure, pure and spacious, slow build, 76 bpm, D major, mountain spring", [
  ("A high mountain valley at dawn with snow on the peaks and mist over a pine forest, aerial view", "The camera drifts slowly forwards over the misty valley as dawn light reaches the peaks", "slow aerial drift", True, None, None),
  ("Close view of a clear mountain stream running over smooth round stones, sunlight on the water", "Sunlight flickers on the clear water as it runs over the stones in slow motion", "locked low slow motion", False, None, None),
  ("Clear water welling up through pale sand at a mountain spring, fine grains of sand in the flow, sunlight", "Fine grains of sand dance slowly in the welling spring water", "macro locked", False, None, None),
  ("An unlabelled clear glass bottle standing on a wet rock in a mountain stream, water flowing around its base, no label", "The clear water flows steadily around the base of the bottle", "locked", False, None, None),
  ("An unlabelled clear glass bottle covered in cold condensation on a stone ledge, the mountain valley out of focus behind it", "Condensation drops slide slowly down the glass as the camera pushes in", "slow push-in", False, None, None)],
 "our end card (BIG DOGMA · AI STUDIO | MK)", "the stream and the bottle framed tall", "shot 1 (the valley)", "the welling spring")
F["sec_spa"] = _f(46, None, "Steam", "winter wellness cinematography", {},
 "slow warm pads with a distant soft piano, deep and restful, 64 bpm, A major, winter thermal spa", [
  ("An outdoor thermal pool surrounded by snow-covered pine trees at dawn, thick steam rising from the water, nobody in the pool, aerial view", "The camera descends slowly towards the pool as thick steam rises into the cold air", "slow aerial descent", True, None, None),
  ("The surface of a steaming thermal pool at eye level in winter, snow on the stone edge, first sunlight", "Steam drifts across the water and the first sunlight breaks through it", "locked low", False, None, None),
  ("Warm water running over the smooth stone edge of a thermal pool into a channel, steam, snow around", "The warm water runs over the stone edge in slow motion, steam rising", "close slow motion", False, None, None),
  ("Two folded white robes and rolled towels on a wooden lounger beside a steaming pool, snow and pines behind, nobody around", "Steam drifts slowly past the lounger in the cold morning air", "locked", False, None, None),
  ("Wide view of a steaming outdoor pool and a timber spa building with warm lit windows against blue winter light, snow everywhere", "The warm windows glow as the camera pulls back slowly through the steam", "slow pull back", False, None, None)],
 "our end card (BIG DOGMA · AI STUDIO | MK)", "the pool and the pines framed tall", "shot 1 (the descent)", "the warm water over the stone")
F["sec_clinic"] = _f(47, None, "The Clinic", "calm architectural cinematography, clean light", {},
 "light clean piano with soft warm pads, reassuring and modern, medium-slow, 78 bpm, G major, modern clinic", [
  ("A bright clinic reception area with pale wood, white stone and a large green plant in morning light, glass doors, nobody present", "The camera pushes in slowly through the glass doors into the bright reception", "slow push-in", True, None, None),
  ("A calm clinic corridor with soft indirect ceiling light and frosted glass doors, polished floor, nobody present", "The camera glides slowly forwards along the quiet corridor", "slow glide", False, None, None),
  ("An empty modern treatment room with a white treatment chair and an overhead lamp, daylight through a blind drawing stripes across the floor", "The light stripes rest on the floor as the camera makes a slow half orbit", "slow half orbit", False, None, None),
  ("Sterile steel instruments laid in a neat row on a white tray under clean white light, shallow depth of field", "The camera slides slowly along the row of instruments", "slow macro slide", False, None, None),
  ("A quiet clinic waiting lounge with soft armchairs and a large window onto a tree-lined street, morning light, nobody present", "Soft light falls across the armchairs as the camera pulls back slowly", "slow pull back", False, None, None)],
 "our end card (BIG DOGMA · AI STUDIO | MK)", "the corridor and the reception framed tall", "shot 1 (the reception)", "the light stripes")
F["sec_heatpump"] = _f(48, None, "Quiet Winter", "architectural winter cinematography", {},
 "hushed felt piano and soft air pads, almost silent, warming toward the end, 66 bpm, D major, winter home", [
  ("A modern house in deep snow at blue hour, large windows glowing warm amber, snow falling", "The camera pushes in slowly through the falling snowflakes towards the glowing house", "slow push-in", True, None, None),
  ("A sleek matte grey outdoor heat pump unit standing beside a house wall, frost on the ground around it, light snow, no logo", "Light snow settles slowly as the camera makes a slow orbit around the unit", "slow orbit", False, None, None),
  ("Inside a modern home, a bare oak floor in warm morning light with a sleeping dog stretched across it", "Warm light rests on the floor as the camera slides gently at low height", "low slide", False, None, None),
  ("A steamed bathroom mirror and a heated towel rail in soft warm light, condensation on the glass", "Condensation runs slowly down the mirror as the camera pushes in slightly", "slight push-in", False, None, None),
  ("Wide exterior of a modern snowy house at sunrise, the snow turning gold, a thin trail of vapour rising from an outdoor unit beside the wall", "The snow turns gold in the sunrise as the camera lifts slowly", "slow crane up", False, None, None)],
 "our end card (BIG DOGMA · AI STUDIO | MK)", "the house and the unit framed tall", "shot 1 (the house in snow)", "the vapour trail")
F["sec_bank"] = _f(49, None, "Morning in the City", "urban lifestyle cinematography, morning light", {},
 "modern warm cinematic, soft piano, light strings, gentle pulse, confident and calm, 88 bpm, C major, city morning", [
  ("A modern city skyline at dawn seen from high above, soft golden light on glass towers and old roofs, light haze", "The camera drifts slowly over the city as the dawn light grows", "slow aerial drift", True, None, None),
  ("A bright modern bank branch interior with pale wood, stone floor and soft daylight, empty armchairs, nobody present, no signs", "Soft daylight moves across the calm interior as the camera glides slowly forwards", "slow glide", False, None, None),
  ("A set of new house keys on a wooden table in an empty sunlit new apartment, large windows, nobody present", "Sunlight moves slowly across the keys on the table", "slow push-in", False, None, None),
  ("A small bakery in an old street at sunrise, shutters half open, warm light inside, wide view from across the street, no signs", "The warm light inside the bakery grows as morning comes", "locked wide", False, None, None),
  ("A city riverside promenade at golden hour, people as small distant silhouettes walking, bridges and lights coming on", "The city lights come on one by one as the camera pulls back slowly", "slow pull back", False, None, None)],
 "our end card (BIG DOGMA · AI STUDIO | MK)", "the skyline and the keys framed tall", "shot 1 (the city at dawn)", "the keys in the sunlight")
F["sec_education"] = _f(50, None, "First Day", "campus cinematography, natural light", {},
 "uplifting modern cinematic, piano, warm strings, light percussion, hopeful build, 92 bpm, G major, campus morning", [
  ("A university campus at dawn seen from above, modern and old buildings among tall trees, soft mist, nobody visible", "The camera drifts slowly over the campus as the morning mist lifts", "slow aerial drift", True, None, None),
  ("An empty lecture hall with rows of wooden seats and sunlight streaming through tall windows", "Shafts of sunlight move slowly across the empty seats", "slow push-in", False, None, None),
  ("A quiet university library with long wooden tables, green reading lamps and tall shelves of books, nobody present", "The camera glides slowly along the long tables under the reading lamps", "slow glide", False, None, None),
  ("A clean university laboratory bench with glassware and a microscope in bright daylight, nobody present", "Daylight glints on the glassware as the camera slides slowly along the bench", "slow slide", False, None, None),
  ("A campus courtyard at sunset, students as small distant silhouettes walking between buildings, long shadows", "The long shadows stretch across the courtyard as the camera pulls back slowly", "slow pull back", False, None, None)],
 "our end card (BIG DOGMA · AI STUDIO | MK)", "the library and the courtyard framed tall", "shot 1 (the campus)", "the light in the lecture hall")
ORDER5 = ["sec_cosmetics", "sec_furniture", "sec_water", "sec_spa", "sec_clinic", "sec_heatpump", "sec_bank", "sec_education"]

# ---- Branded concept films for the 20 top prospects (owner 3 Dec 2026: "generate all films"); refs = official product photos (box only) ----
# Branded concept films, agent 1 (a1), n = 101-115. Companies: Domes Resorts, Pearl Yachts, Numarine, Amrut Distilleries, Nishane.
# Refs saved in scratchpad/branded/refs/<film_id>/<key>.png (same official image for the three films of one company).

# ------------------------------------------------------------------ Domes Resorts (Domes Zeen Chania, Crete): the reflecting pool with thatched parasols and palms
# direct image: https://domesresorts.com/domeszeenchania/wp-content/uploads/2026/05/DZC.webp
_R_domes_a = {"resort": ("https://domesresorts.com/domeszeenchania/", "official photo of the Domes Zeen Chania pool with thatched parasols, loungers and palms")}
_R_domes_b = _R_domes_a
_R_domes_c = _R_domes_a
F["domes_a"] = _f(101, "Domes Resorts", "Still Water", "architectural resort cinematography, golden hour", _R_domes_a,
 "mediterranean cinematic ambient, warm strings, soft nylon guitar, gentle piano, 76 bpm, A major, calm luxury golden hour", [
  ("The resort pool from image 1 at sunrise, perfectly still water mirroring the palms and the thatched parasols, soft pink sky, nobody around", "The camera glides slowly along the pool edge as the mirror-still water reflects the brightening sky", "slow lateral glide", False, None, "resort"),
  ("Aerial view of the resort from image 1 by the sea at golden hour, the long pool reflecting the palms, turquoise sea and a rocky coast beyond, empty", "The camera rises slowly over the palms, revealing the pool, the coast and the open sea", "drone rise", True, None, "resort"),
  ("Low angle across the still water of the pool from image 1, the thatched parasols and palms reflected, warm late sunlight, nobody around", "A faint breath of wind sends a soft ripple across the reflections, the light glowing warm", "locked low", False, None, "resort"),
  ("Palm fronds moving gently against a deep blue evening sky, warm last sunlight on the leaves", "The palm fronds sway slowly in the evening breeze", "slow tilt up", False, None, None),
  ("The resort pool from image 1 at blue hour, soft warm lights glowing under the thatched parasols, the water reflecting a violet sky, empty", "The warm lights glow steadily as the sky deepens over the still water", "slow push-in", False, None, "resort")],
 "Domes Resorts logo from official files", "the palms and their reflections framed tall", "shot 2 (the rise over the palms)", "the mirror-still pool at sunrise")
F["domes_b"] = _f(102, "Domes Resorts", "Aegean Day", "sunlit lifestyle travel cinematography, no people", _R_domes_b,
 "modern mediterranean chill, soft house groove, bouzouki-like plucked strings, warm pads, 104 bpm, D major, sunny summer day", [
  ("Clear turquoise sea water over pale pebbles in a quiet bay in bright morning sun, seen from above", "Sunlight ripples dance across the pebbles under the clear water", "top-down drift", False, None, None),
  ("The pool from image 1 at midday, rolled white towels on a lounger in the foreground, the thatched parasols beyond, empty", "Parasol shadows sway softly on the lounger as the water sparkles behind", "slow push-in", False, None, "resort"),
  ("A lunch table set under a pergola by the sea with linen, ceramic plates, olives, ripe tomatoes and a carafe of water, nobody present", "Dappled sunlight moves gently across the linen tablecloth", "slow orbit", False, None, None),
  ("Aerial view of the resort from image 1 in full afternoon sun, the long pool and the palms beside the turquoise sea, empty", "The camera glides slowly along the coastline above the pool and the palms", "drone glide", True, None, "resort"),
  ("A white linen curtain moving in the breeze at an open terrace door, the sea glittering beyond, nobody present", "The linen curtain billows slowly in the sea breeze", "locked", False, None, None)],
 "Domes Resorts logo from official files", "the pool and the sea framed tall", "shot 4 (the coastline glide)", "the billowing linen curtain")
F["domes_c"] = _f(103, "Domes Resorts", "Blue Hour", "quiet evening resort cinematography, warm practical light", _R_domes_c,
 "minimal cinematic, soft piano, warm cello, distant waves, 66 bpm, F major, quiet evening", [
  ("Macro of a thatched parasol of dried reeds against a warm sunset sky, the fibres glowing in backlight", "The reed fibres tremble softly in the breeze, glowing in the low sun", "macro glide", False, None, None),
  ("The pool from image 1 just after sunset, the water a deep mirror of an orange and violet sky, the palms in silhouette, empty", "The colours in the sky fade slowly across the still water", "locked wide", False, None, "resort"),
  ("Small lanterns glowing on a stone path between olive trees and lavender at dusk, nobody around", "The lantern flames flicker softly as the camera glides along the path", "slow dolly", False, None, None),
  ("The resort from image 1 at night, the pool lit from below in soft turquoise, warm lights under the parasols, stars above, empty", "The turquoise pool light shimmers gently on the parasols as the stars glow", "slow pull back", True, None, "resort"),
  ("Calm sea at night under a rising full moon, a silver path of moonlight on the water, a rocky coast in silhouette", "The moonlight path shimmers slowly on the gentle swell", "locked", False, None, None)],
 "Domes Resorts logo from official files", "the lantern path and the lit pool framed tall", "shot 4 (the lit pool at night)", "the moonlight path")

# ------------------------------------------------------------------ Pearl Yachts: Pearl 63 flybridge motor yacht
# direct image: https://www.pearlyachts.com/wp-content/uploads/2024/11/Pearl-63-Static_0037-scaled.jpg
_R_pearl_a = {"yacht": ("https://www.pearlyachts.com/yacht/pearl-63/", "official exterior photo of the Pearl 63 flybridge motor yacht")}
_R_pearl_b = _R_pearl_a
_R_pearl_c = _R_pearl_a
F["pearl_a"] = _f(104, "Pearl Yachts", "Pearl Hour", "product cinematography at golden hour", _R_pearl_a,
 "luxury cinematic ambient, warm strings, soft piano, slow swell, 82 bpm, E major, golden hour at sea", [
  ("The yacht from image 1 at anchor beneath warm limestone cliffs at golden hour, deep blue calm water, nobody on deck", "Golden light ripples on the water around the hull as the camera glides slowly past", "slow lateral glide", False, None, "yacht"),
  ("Macro of a white gelcoat hull and dark tinted glazing of a luxury motor yacht, golden water reflections dancing across it", "Golden water reflections ripple slowly across the hull and the glass", "macro glide", False, None, None),
  ("Aerial view of the yacht from image 1 cruising along a rocky Mediterranean coast at sunset, a long white wake on calm blue water", "The camera orbits slowly around the cruising yacht as its wake glows in the low sun", "aerial orbit", True, None, "yacht"),
  ("The empty flybridge of a luxury motor yacht at sunset, white cushions and a hardtop, calm sea and a distant headland beyond", "Warm sunlight slides slowly across the cushions as the sea glitters beyond", "slow glide", False, None, None),
  ("Low angle at the waterline, the yacht from image 1 at anchor in a calm bay at dusk, warm interior lights glowing", "The warm lights glow steadily as gentle ripples move across the water", "locked low", False, None, "yacht")],
 "Pearl Yachts logo + Pearl 63 from official files", "the hull and the cliffs framed tall", "shot 3 (sunset orbit)", "golden reflections on the hull")
F["pearl_b"] = _f(105, "Pearl Yachts", "Open Water", "dynamic aerial sea cinematography, bright day", _R_pearl_b,
 "modern cinematic electronic, driving pulse, airy pads, bright strings, 108 bpm, A major, freedom at sea", [
  ("Aerial view of the yacht from image 1 running fast across deep blue open sea, a wide white wake behind it, bright sun", "The camera tracks alongside the running yacht as the white wake spreads behind it", "drone tracking", True, None, "yacht"),
  ("Low angle close to the water, white spray and foam of a bow wave in bright sunlight, deep blue sea", "White spray bursts and sparkles in slow motion in the sunlight", "low locked slow motion", False, None, None),
  ("Top-down aerial view of the yacht from image 1 crossing deep blue water, its foaming wake drawing a long curve", "The yacht moves slowly through the frame as the wake draws a long curve behind it", "top-down follow", False, None, "yacht"),
  ("Polished stainless steel bow rail and teak foredeck of a luxury motor yacht, open sea and bright sky ahead, nobody on deck", "Sunlight glints along the rail as the sea slides past ahead", "slow push-in", False, None, None),
  ("The yacht from image 1 at anchor in a turquoise bay beside a rocky island, late afternoon light, calm water", "The camera drifts slowly upward as the turquoise water sparkles around the yacht", "drone rise", False, None, "yacht")],
 "Pearl Yachts logo + Pearl 63 from official files", "the yacht and the wake framed tall", "shot 1 (running tracking)", "the bow spray")
F["pearl_c"] = _f(106, "Pearl Yachts", "After Dark", "night at anchor, warm interior glow", _R_pearl_c,
 "slow cinematic lounge, warm rhodes piano, soft bass, brushed drums, 72 bpm, D flat major, night at anchor", [
  ("The yacht from image 1 at anchor in a dark calm bay at blue hour, warm interior lights glowing through the glazing, underwater lights on", "The turquoise underwater lights shimmer softly on the gentle swell", "slow push-in", False, None, "yacht"),
  ("A modern yacht saloon at night with pale wood, cream sofas and soft indirect light, dark sea beyond the large windows, nobody present", "Soft light rests on the sofas as the camera glides slowly through the saloon", "slow glide", False, None, None),
  ("Aerial view of the yacht from image 1 at anchor at night under a starry sky, a halo of turquoise light in the water around the stern", "The camera orbits slowly around the glowing yacht under the stars", "aerial orbit", True, None, "yacht"),
  ("Close-up of a calm night sea surface reflecting warm lights and the moon, gentle ripples", "Warm reflections stretch and ripple slowly on the dark water", "locked", False, None, None),
  ("The yacht from image 1 at anchor at first light, mist on the bay, the sky turning pale gold, nobody on deck", "Thin mist drifts slowly across the bay as the sky brightens", "slow pull back", False, None, "yacht")],
 "Pearl Yachts logo from official files", "the glowing yacht framed tall", "shot 3 (night orbit)", "the underwater lights")

# ------------------------------------------------------------------ Numarine: 32XP explorer yacht
# direct image: https://numarine.com//storage/84/6866da87841fb_detail-hero.jpg
_R_numarine_a = {"yacht": ("https://numarine.com/yachts/32xp", "official exterior photo of the Numarine 32XP explorer yacht at anchor")}
_R_numarine_b = _R_numarine_a
_R_numarine_c = _R_numarine_a
F["numarine_a"] = _f(107, "Numarine", "Effortless Exploration", "epic aerial expedition cinematography", _R_numarine_a,
 "epic cinematic orchestral ambient, low strings, french horn, soft taiko, slow build, 80 bpm, D minor to D major, exploration", [
  ("Aerial view of the explorer yacht from image 1 cruising through a vast fjord between steep green mountains, calm dark water, morning light", "The camera follows the yacht slowly along the fjord as the morning light reaches the peaks", "drone follow", True, None, "yacht"),
  ("A waterfall falling down a sheer mountain wall into a calm fjord, mist drifting, soft morning light", "The waterfall pours steadily and mist drifts slowly over the water", "slow push-in", False, None, None),
  ("The explorer yacht from image 1 at anchor in a still remote bay, mountains reflected in the water, low sun", "Gentle ripples move across the mirrored mountains around the yacht", "slow lateral glide", False, None, "yacht"),
  ("The high bow of an explorer yacht from the foredeck looking ahead over calm open water toward distant islands, nobody on deck", "The calm sea slides slowly toward the bow under a wide sky", "slow push-in", False, None, None),
  ("The explorer yacht from image 1 small in a wide seascape of rugged islands at sunset, golden light on the water", "The yacht moves slowly across the golden water as the camera pulls back", "drone pull-back", False, None, "yacht")],
 "Numarine logo + 32XP from official files", "the fjord and the yacht framed tall", "shot 1 (through the fjord)", "the mirrored mountains")
F["numarine_b"] = _f(108, "Numarine", "Warm Waters", "sunlit Aegean cinematography", _R_numarine_b,
 "modern cinematic ambient, warm pads, plucked strings, soft pulse, 92 bpm, G major, calm summer sea", [
  ("The explorer yacht from image 1 at anchor in a calm bay at dawn, pine-covered hills and soft blue mountains behind, mirror-like sea", "Soft light grows on the hull as gentle ripples move toward the camera", "slow push-in", False, None, "yacht"),
  ("Top-down aerial view of clear turquoise water over a white sand seabed and scattered rocks near a pine-covered shore", "Sun ripples drift slowly across the sand under the clear water", "top-down drift", False, None, None),
  ("Aerial view of the explorer yacht from image 1 cruising slowly along a pine-covered coast in the afternoon sun, a soft wake", "The camera orbits slowly around the yacht as it cruises along the coast", "aerial orbit", True, None, "yacht"),
  ("A wide teak aft deck of an explorer yacht at water level with an open swim platform, clear sea glittering beyond, nobody present", "Small waves lap at the swim platform as the sunlight glitters", "locked low", False, None, None),
  ("The explorer yacht from image 1 silhouetted against a red sunset over the sea, wide view", "The sun sinks slowly behind the yacht, the red light shimmering on the sea", "slow pan", False, None, "yacht")],
 "Numarine logo from official files", "the yacht and the bay framed tall", "shot 3 (coastal orbit)", "turquoise water over sand")
F["numarine_c"] = _f(109, "Numarine", "Built to Go Far", "detail and craft cinematography, moody light", _R_numarine_c,
 "dark cinematic ambient, deep cello, soft pulse, metallic textures, 74 bpm, C minor to C major, strength and calm", [
  ("Macro of the white hull plating of an explorer yacht with sea water running down it, overcast soft light", "Sea water runs slowly down the curved white hull", "macro glide", False, None, None),
  ("The explorer yacht from image 1 at anchor in a grey misty bay under heavy clouds, calm dark water", "Mist drifts slowly across the bay around the yacht", "slow lateral glide", False, None, "yacht"),
  ("A heavy swell rolling across the open sea under a dramatic sky, a band of sunlight breaking through the clouds", "The swell rolls slowly as the band of sunlight spreads across the water", "locked wide", False, None, None),
  ("Aerial view of the explorer yacht from image 1 cruising out of the clouds into a band of sunlight on the open sea", "The camera follows the yacht slowly as it moves from shadow into the sunlight", "drone follow", True, None, "yacht"),
  ("The wheelhouse of an explorer yacht at dusk, dark wood and leather, soft instrument glow, the sea beyond the windows, nobody present, no readable screens", "The soft glow holds steady as the camera pushes slowly toward the windows", "slow push-in", False, None, None)],
 "Numarine logo + 32XP from official files", "the yacht in the sun band framed tall", "shot 4 (out of the clouds)", "water on the hull")

# ------------------------------------------------------------------ Amrut Distilleries: Amrut Fusion single malt (bottle with its gift tube in the official photo)
# direct image: https://amrutdistilleries.com/wp-content/uploads/2024/03/ASM-FUSION-50-1.png (transparent PNG, flattened on white)
_R_amrut_a = {"bottle": ("https://amrutdistilleries.com/amrut-fusion-singlemalt-whisky-50-duplicate/", "official photo of the Amrut Fusion single malt bottle with its gift tube")}
_R_amrut_b = _R_amrut_a
_R_amrut_c = _R_amrut_a
F["amrut_a"] = _f(110, "Amrut Distilleries", "Tropical Maturation", "warm craft cinematography, heat and monsoon", _R_amrut_a,
 "indian modern cinematic, sarod, tanpura drone, soft tabla, warm strings, 78 bpm, D minor, heat and patience", [
  ("A dim cask warehouse in a hot climate, long rows of oak casks, shafts of hazy sunlight through high windows, dust in the air, nobody present", "Dust drifts slowly through the shafts of hazy sunlight", "slow dolly", False, None, None),
  ("Macro of an oak cask head with a single bead of amber whisky running along the grain, warm light", "The amber bead runs slowly down the oak grain, catching the light", "macro locked", False, None, None),
  ("Heavy monsoon rain falling over lush green palms and a tiled roof, grey sky, water streaming", "Heavy rain pours steadily over the palms and runs off the roof", "locked wide", True, None, None),
  ("The whisky bottle and gift tube from image 1 standing on an old oak cask in a dim warehouse, a shaft of warm sunlight across them", "Dust motes drift through the sunlight as the camera eases toward the bottle", "slow push-in", False, None, "bottle"),
  ("The whisky bottle from image 1 on dark stone, warm amber light glowing through the whisky, rain on a window behind", "Raindrops run down the window behind as the amber glow holds", "slow orbit", False, None, "bottle")],
 "Amrut logo + Fusion from official files", "the warehouse light and the bottle framed tall", "shot 3 (monsoon rain)", "the amber bead on oak")
F["amrut_b"] = _f(111, "Amrut Distilleries", "Two Barleys", "landscape and grain cinematography", _R_amrut_b,
 "fusion cinematic, bansuri flute, low whistle, warm strings, soft frame drum, 84 bpm, G major, two lands meeting", [
  ("A vast field of golden barley on the plains of northern India at sunrise, warm haze, distant trees", "Wind moves the barley in slow golden waves as the camera glides low over the field", "low glide", False, None, None),
  ("A misty peat moor in Scotland at dawn, heather and dark peat banks, low clouds over the hills", "Low mist drifts slowly across the moor", "slow pan", False, None, None),
  ("Extreme macro of barley grains and a piece of dark peat side by side on rough wood, soft warm light", "A thin wisp of peat smoke curls slowly past the grains", "macro push-in", False, None, None),
  ("The whisky bottle and gift tube from image 1 on a slab of dark stone, barley stalks beside them, warm golden backlight, thin smoke in the air", "The thin smoke drifts slowly through the golden backlight", "slow orbit", True, None, "bottle"),
  ("The whisky bottle from image 1 on a wooden table by a window at golden hour, the barley field beyond out of focus", "The golden light deepens slowly across the bottle", "slow push-in", False, None, "bottle")],
 "Amrut logo + Fusion from official files", "the barley and the bottle framed tall", "shot 4 (bottle in smoke)", "barley meets peat")
F["amrut_c"] = _f(112, "Amrut Distilleries", "Amber Night", "dark luxury macro, warm night light", _R_amrut_c,
 "late night cinematic jazz fusion, sitar phrases, double bass, brushed drums, 70 bpm, B flat minor, warm night", [
  ("Extreme macro of amber whisky in a crystal glass, light refracting through it, dark background", "The amber whisky turns slowly in the glass, light refracting through its curves", "macro orbit", False, None, None),
  ("A gleaming copper pot still in a dark distillery, warm light on the copper, a soft wisp of steam rising, nobody present", "Warm light glides across the curved copper as a soft wisp of steam rises", "slow orbit", True, None, None),
  ("Whole spices, cardamom pods, a cinnamon stick and dried orange peel on dark slate, warm side light", "Warm light slides slowly across the spices", "macro glide", False, None, None),
  ("The whisky bottle from image 1 on black reflective glass, warm amber light rising behind it", "The amber light rises slowly behind the bottle, its reflection deepening", "slow push-in", False, None, "bottle"),
  ("The whisky bottle and gift tube from image 1 on a dark wooden bar top at night, a single warm lamp, blurred city lights beyond", "The city lights shimmer softly behind as the lamp glows", "slow lateral dolly", False, None, "bottle")],
 "Amrut logo + Fusion from official files", "the still and the bottle framed tall", "shot 2 (copper still)", "the amber swirl")

# ------------------------------------------------------------------ Nishane: Hacivat extrait de parfum (cream bottle, gold cap)
# direct image: https://nishane.com/wp-content/uploads/2022/09/a-50ml-19-HACIVAT.jpg
_R_nishane_a = {"bottle": ("https://nishane.com/product/hacivat/", "official photo of the Nishane Hacivat extrait de parfum bottle")}
_R_nishane_b = _R_nishane_a
_R_nishane_c = _R_nishane_a
F["nishane_a"] = _f(113, "Nishane", "Shadow Play", "light and shadow luxury, warm backlit screens", _R_nishane_a,
 "turkish modern cinematic, ney flute, kanun, soft frame drum, deep strings, 72 bpm, D minor, mystery and warmth", [
  ("Warm candlelight behind a carved wooden lattice screen, intricate geometric shadows falling across a cream stone wall", "The candlelight flickers softly and the geometric shadows tremble on the wall", "locked", False, None, None),
  ("The perfume bottle from image 1 on cream stone, geometric lattice shadows across it, warm golden backlight", "The lattice shadows drift slowly across the bottle as the light moves", "slow push-in", True, None, "bottle"),
  ("Macro of a thin wisp of smoke rising through a beam of warm light against a dark background", "The smoke curls slowly upward through the beam of light", "macro locked", False, None, None),
  ("A translucent cream fabric screen glowing with warm light, soft abstract shadows of leaves moving across it, no figures", "Soft leaf shadows sway slowly across the glowing screen", "locked", False, None, None),
  ("The perfume bottle from image 1 on black glass, its gold cap catching a single warm light, deep shadow around", "A soft glint travels slowly across the gold cap", "slow orbit", False, None, "bottle")],
 "Nishane logo + Hacivat from official files", "the lattice shadows and the bottle framed tall", "shot 2 (bottle in lattice light)", "the flickering lattice shadows")
F["nishane_b"] = _f(114, "Nishane", "City of Two Shores", "dawn cityscape and water cinematography", _R_nishane_b,
 "modern cinematic ambient, oud, soft piano, airy strings, gentle pulse, 80 bpm, A minor, dawn over the water", [
  ("A wide strait at dawn between two hilly shores of an old city, domes and slender towers in silhouette, mist on the water, no boats", "Mist drifts slowly over the water as the dawn light grows behind the skyline", "slow pan", True, None, None),
  ("Seagulls gliding over calm water in golden morning light, a soft haze over the far shore", "The gulls glide slowly across the golden haze", "locked slow motion", False, None, None),
  ("The perfume bottle from image 1 on a marble balustrade at dawn, the misty strait and distant domes out of focus behind", "The warm dawn light slowly brightens across the bottle", "slow push-in", False, None, "bottle"),
  ("Morning sunlight on old turquoise and white glazed tiles with a floral pattern, soft shadows", "A band of sunlight slides slowly across the tiles", "slow glide", False, None, None),
  ("The perfume bottle from image 1 on a sunlit stone windowsill, the sparkling water of the strait beyond, gold light", "The sunlight glitters on the water behind as the camera eases closer", "slow push-in", False, None, "bottle")],
 "Nishane logo + Hacivat from official files", "the skyline and the bottle framed tall", "shot 1 (dawn over the strait)", "the tiles in morning light")
F["nishane_c"] = _f(115, "Nishane", "Hacivat Notes", "fresh ingredient macro, bright natural light", _R_nishane_c,
 "fresh modern electronic, light piano, plucked kanun, airy pads, soft pulse, 96 bpm, C major, bright and green", [
  ("Extreme macro of a freshly cut pineapple slice, juice glistening, bright natural light on a cream background", "Tiny drops of juice glisten as the camera glides slowly across the slice", "macro glide", False, None, None),
  ("Pink grapefruit halves on wet stone with fine water droplets, fresh morning light", "Water droplets slide slowly down the grapefruit skin", "slow macro push", False, None, None),
  ("Green oakmoss and cedar wood shavings on a dark wooden board, soft forest light, fine mist", "Fine mist drifts slowly across the moss and the cedar", "macro locked", False, None, None),
  ("The perfume bottle from image 1 on pale stone among pineapple leaves and grapefruit, bright soft daylight", "Soft daylight shifts slowly across the bottle and the leaves", "slow orbit", True, None, "bottle"),
  ("The perfume bottle from image 1 on a cream surface, a few drops of water around it, a clean bright background", "A soft light line travels slowly across the bottle", "slow push-in", False, None, "bottle")],
 "Nishane logo + Hacivat from official files", "the ingredients and the bottle framed tall", "shot 4 (bottle among the ingredients)", "the grapefruit droplets")
# Agent 2 (a2), films n = 121-135. Companies: Zunder, EVN Makedonija, Makedonijaturist, Charge&GO, Atara Development.
# Refs saved in scratchpad/branded/refs/<film_id>/<key>.png (direct image URLs are listed in NOTES_a2.md).

# ------------------------------------------------------------------ Zunder (ES, ultra-fast EV charging hubs)
_R_zunder_a = {"charger": ("https://www.zunder.com/en/partners/", "official photo of a Zunder ultra-fast charging station (blue frame, white dispenser)")}
_R_zunder_b = {"hub": ("https://www.zunder.com/en/press/", "official photo of a Zunder ultra-fast charging hub with solar canopies")}
_R_zunder_c = {"hub": ("https://www.zunder.com/en/press/", "official photo of a Zunder ultra-fast charging hub with solar canopies"),
               "charger": ("https://www.zunder.com/en/partners/", "official photo of a Zunder ultra-fast charging station")}
F["zunder_a"] = _f(121, "Zunder", "Ultra-Fast", "clean product cinematography, crisp daylight", _R_zunder_a,
 "modern minimal electronic, tight pulse, glassy synths, confident build, 110 bpm, F major, speed and clarity", [
  ("The charging station from image 1 standing alone on an empty clean charging bay under a deep blue sky, white clouds, no cars", "Cloud shadows slide slowly across the bay as the camera pushes in toward the station", "slow push-in", False, None, "charger"),
  ("Extreme close-up of the blue metal frame edge of the charging station from image 1, sunlight glinting along it", "A bright glint of sunlight travels slowly along the blue frame", "macro glide", False, None, "charger"),
  ("A straight empty highway across golden Spanish plains at midday, a single white electric car of generic design with no badges driving toward the horizon", "The car glides steadily along the highway as the camera follows from above", "drone follow", False, None, None),
  ("Low angle of the charging station from image 1 with one white electric car of generic design plugged in, cable connected, no people, blank plate, bright sky", "The camera orbits slowly around the station as clouds drift behind it", "slow low orbit", True, None, "charger"),
  ("Close-up of a charging connector plugged into an electric car's port, a ring of soft blue light around it, nobody in frame", "The blue light ring pulses gently as the charge flows", "macro locked", False, None, None)],
 "Zunder logo from official files", "the station and the highway framed tall", "shot 4 (the orbit)", "the blue light ring")
F["zunder_b"] = _f(122, "Zunder", "Sun Roads", "aerial travel cinematography, Iberian light", _R_zunder_b,
 "warm cinematic electronic, spanish guitar harmonics, airy pads, steady pulse, 96 bpm, A major, open road", [
  ("Aerial view of a winding road through olive groves and red earth hills at sunrise, long soft shadows", "The camera glides slowly over the olive groves as the low sun lights the hills", "drone glide", False, None, None),
  ("Aerial view of the charging hub from image 1 beside a highway in open plains, solar canopies shining in the morning sun", "The camera orbits slowly above the hub as sunlight glints off the solar canopies", "aerial orbit", True, None, "hub"),
  ("The charging hub from image 1 at eye level, wide view, empty bays, blue sky, light wind in the young trees", "The young trees sway gently in the breeze as the camera glides along the canopies", "slow lateral dolly", False, None, "hub"),
  ("Close-up of dark solar panels on a canopy roof against a blue sky, a single bird crossing far away", "Sunlight slides slowly across the panels as small clouds drift overhead", "slow tilt", False, None, None),
  ("A coastal road along the Mediterranean at sunset, one white electric car of generic design with no badges, calm sea, warm light", "The car drives smoothly along the coast as the sun sinks into the sea", "tracking", False, None, None)],
 "Zunder logo from official files", "the canopies and the road framed tall", "shot 2 (the hub orbit)", "sun across the panels")
F["zunder_c"] = _f(123, "Zunder", "Night Stop", "night architectural cinematography, cool blue light", _R_zunder_c,
 "nocturnal synthwave, soft arpeggios, warm bass, slow pulse, 88 bpm, D minor, calm night drive", [
  ("A highway at night seen from above, long light trails of traffic flowing through dark hills", "Light trails flow smoothly along the highway through the dark hills", "top-down drift", False, None, None),
  ("The charging hub from image 1 at night, canopies lit from below with cool white light, wet asphalt reflecting it, empty bays", "Reflections ripple softly in the wet asphalt as the camera pushes slowly toward the lit canopies", "slow push-in", True, None, "hub"),
  ("The charging station from image 1 at night under its lit canopy, a light rain falling through the light, no cars", "Fine rain falls through the cool light around the station", "locked", False, None, "charger"),
  ("Rain drops on the dark glass roof of an electric car, blurred blue lights beyond, shallow depth of field", "Rain drops slide slowly across the glass as the blue lights shimmer", "macro locked", False, None, None),
  ("The charging hub from image 1 at blue hour from a distance, its lights glowing beside the empty highway, stars appearing", "The hub lights glow steadily as the sky darkens slowly to night", "slow pull back", False, None, "hub")],
 "Zunder logo from official files", "the lit canopy framed tall", "shot 2 (the wet asphalt push-in)", "rain through the light")

# ------------------------------------------------------------------ EVN Makedonija (MK, electricity supplier; e-mobility network, EVN Green)
_R_evn_a = {"charger": ("https://emobility.evn.mk/Новости/Нов-брз-полнач-за-електрични-возила-во-Охрид!.aspx", "official photo of the EVN fast DC charger (white and grey cabinet, two cables)")}
_R_evn_b = {"charger": ("https://emobility.evn.mk/Новости/Поставени-нови-станици-за-полнење-на-електрични-во.aspx", "official photo of the EVN AC charging column (rounded white column)")}
_R_evn_c = {"storage": ("https://snabduvanje.evn.mk/", "official EVN Supply image of battery storage cabinets beside a solar array")}
F["evn_a"] = _f(124, "EVN Македонија", "Across the Country", "landscape cinematography, Balkan mountains and lakes", _R_evn_a,
 "balkan modern cinematic, kaval flute, warm strings, soft tapan drum, steady build, 90 bpm, D dorian, journey", [
  ("Aerial view of a calm large mountain lake at sunrise, mist on the water, forested mountains around it", "Mist drifts slowly across the lake as the camera glides forward in the morning light", "drone glide", False, None, None),
  ("The fast charger from image 1 standing beside a quiet mountain road in early morning, pine forest and peaks behind, no cars", "Morning mist drifts slowly past the charger as the sun rises behind the peaks", "slow push-in", False, None, "charger"),
  ("A winding mountain road through autumn beech forest, one white electric car of generic design with no badges driving through", "The camera follows the car along the winding road through the golden forest", "drone follow", True, None, None),
  ("The fast charger from image 1 with one white electric car of generic design plugged in at a lakeside parking at golden hour, blank plate, nobody around", "Golden light glides across the charger and the car as the lake shimmers behind", "slow orbit", False, None, "charger"),
  ("The fast charger from image 1 at dusk, its screen softly glowing, the lake and mountains turning blue behind it", "The last light fades slowly over the lake while the charger glows", "locked", False, None, "charger")],
 "EVN logo from official files", "the charger and the mountain road framed tall", "shot 3 (the autumn road)", "mist on the lake")
F["evn_b"] = _f(125, "EVN Македонија", "Energy. Life. Future.", "warm domestic cinematography, soft natural light", _R_evn_b,
 "warm acoustic cinematic, soft piano, felt guitar, light strings, gentle pulse, 84 bpm, G major, everyday warmth", [
  ("A quiet modern kitchen at dawn, an espresso machine with a thin wisp of steam, soft window light, nobody present", "A thin wisp of steam rises slowly from the machine in the morning light", "slow push-in", False, None, None),
  ("A small town at the foot of green hills at sunrise, red tiled roofs, light mist, a river beside it", "The camera drifts slowly over the roofs as the sun lights the mist", "drone drift", False, None, None),
  ("The charging column from image 1 by a riverside road at the edge of a small town, green grass, a tree, morning light, no cars", "Leaves move gently in the breeze as the camera glides slowly toward the column", "slow glide", True, None, "charger"),
  ("The charging column from image 1 with one small white electric car of generic design plugged in, cable connected, blank plate, warm afternoon light, nobody around", "Warm light shifts slowly across the column and the car", "slow push-in", False, None, "charger"),
  ("A cosy living room at night with a single warm reading lamp glowing beside an armchair, rain on the window, nobody present", "The lamp glows steadily as rain runs down the window", "locked", False, None, None)],
 "EVN logo + Energy. Life. Future. from official files", "the column and the town framed tall", "shot 3 (the riverside column)", "steam from the espresso machine")
F["evn_c"] = _f(126, "EVN Македонија", "EVN Green", "clean energy cinematography, wide landscapes", _R_evn_c,
 "uplifting ambient electronic, airy pads, soft piano, light percussion, rising, 100 bpm, C major, clean energy", [
  ("Wind turbines on a green ridge at sunrise, blades turning slowly, mist in the valley below", "The turbine blades turn slowly as the mist drifts through the valley", "slow drone drift", True, None, None),
  ("Aerial view of a large solar array across a green valley, morning sun sweeping across the panels", "The rising sun sweeps golden light across the panels row by row", "drone glide", False, None, None),
  ("The battery storage cabinets from image 1 beside the solar array, clean concrete pad, clear sky, golden hour, nobody around", "Golden light slides slowly across the cabinets as the camera pushes in", "slow push-in", False, None, "storage"),
  ("A modern factory hall at night with warm lights glowing through large windows, nobody outside, calm sky", "The windows glow steadily as clouds drift slowly overhead", "locked wide", False, None, None),
  ("The battery storage cabinets from image 1 at blue hour, soft status lights glowing, the solar field fading into dusk", "The status lights glow softly as the sky slowly darkens", "slow lateral dolly", False, None, "storage")],
 "EVN logo + EVN Green from official files", "the turbines and the cabinets framed tall", "shot 1 (the turbines)", "sun across the solar array")

# ------------------------------------------------------------------ Makedonijaturist (MK, hotel group in Skopje)
_R_maktur_a = {"garden": ("https://makedonijaturist.com.mk/", "official photo of the garden of the hotel group's nature and resort hotel, with a small stone chapel")}
_R_maktur_b = {"hotel": ("https://makedonijaturist.com.mk/", "official front-view photo of the group's modern city hotel at dusk")}
_R_maktur_c = {"room": ("https://makedonijaturist.com.mk/", "official photo of a guest room in the group's central city hotel")}
F["maktur_a"] = _f(127, "Македонијатурист", "Nature & Resort", "green garden cinematography, soft morning light", _R_maktur_a,
 "gentle acoustic cinematic, nylon guitar, soft strings, birdsong-like flute, 76 bpm, D major, calm green retreat", [
  ("A still pond with weeping willows at dawn, light mist on the water, lush green garden around it, nobody present", "Mist drifts slowly over the still water as the willow branches sway", "slow glide", False, None, None),
  ("The garden from image 1 with its small stone chapel among tall trees in morning sun, empty green lawn without chairs or decorations, nobody present", "Soft sunlight moves through the leaves across the lawn as the camera pushes in slowly", "slow push-in", True, None, "garden"),
  ("Close-up of dew on roses in a hotel garden at sunrise, shallow depth of field, the old stone wall blurred behind", "Dew drops glisten as the morning light slowly grows", "macro locked", False, None, None),
  ("An empty garden terrace beside a pond with wooden tables and a pergola, willows reflected in the water, golden afternoon, nobody present", "The willow reflections ripple softly as the camera glides along the terrace", "slow lateral dolly", False, None, None),
  ("The stone chapel from image 1 at blue hour, warm garden lights glowing among the trees, nobody present", "The garden lights glow warmly as the sky slowly darkens", "locked", False, None, "garden")],
 "Makedonijaturist logo + Hotel Bellevue from official files", "the chapel and the willows framed tall", "shot 2 (the chapel garden)", "mist on the pond")
F["maktur_b"] = _f(128, "Македонијатурист", "City Evening", "urban blue-hour cinematography, warm windows", _R_maktur_b,
 "elegant modern jazz, brushed drums, upright bass, soft rhodes, 92 bpm, B-flat major, city evening", [
  ("Aerial view of a city in a wide valley at blue hour, a river running through it, mountains around, city lights coming on", "The camera glides slowly over the river as the city lights come on", "drone glide", False, None, None),
  ("The hotel building from image 1 at dusk, warm light in every window, glass corners glowing, the facade plain with no sign or lettering", "The warm windows glow steadily as the camera pushes slowly toward the entrance", "slow push-in", True, None, "hotel"),
  ("An old stone arch bridge over a calm river at dusk, warm lamps reflected in the water, nobody on the bridge", "The lamp reflections ripple slowly on the river", "locked", False, None, None),
  ("An elegant empty hotel bar with warm amber light, polished dark wood counter, crystal glasses on shelves, nobody present", "Warm light glints softly on the glasses as the camera glides along the counter", "slow lateral dolly", False, None, None),
  ("The hotel building from image 1 at night among dark trees, its glass corners lit, the facade plain with no sign or lettering, quiet street", "The camera pulls back slowly as the hotel glows in the night", "slow pull back", False, None, "hotel")],
 "Makedonijaturist logo + Hotel Karpoš from official files", "the hotel and the bridge framed tall", "shot 2 (the hotel at dusk)", "lamps on the river")
F["maktur_c"] = _f(129, "Македонијатурист", "The Stay", "quiet interior cinematography, soft daylight, linen and texture", _R_maktur_c,
 "intimate piano with warm cello, slow and restful, 66 bpm, F major, a calm morning", [
  ("The guest room from image 1 in early morning, soft daylight through sheer curtains, white pillows, the bedside table bare, nobody present", "Soft daylight grows slowly across the bed as the curtains move gently", "slow push-in", True, None, "room"),
  ("Extreme close-up of crisp white cotton bed linen and a soft beige cushion, morning light grazing the texture", "Light glides slowly across the folds of the linen", "macro glide", False, None, None),
  ("The headboard and bedside lamp of the room from image 1, the lamp warmly lit at dusk, a small green plant on the bare bedside table", "The lamp glows warmly as the daylight outside slowly fades", "slow orbit", False, None, "room"),
  ("A cup of black coffee on a small table by a hotel window, steam rising, a city and mountains softly blurred outside, nobody present", "Steam rises slowly from the cup in the morning light", "locked", False, None, None),
  ("The guest room from image 1 at night, warm reading lights on, curtains drawn, the bed turned down, nobody present", "The camera pulls back slowly through the warmly lit room", "slow pull back", False, None, "room")],
 "Makedonijaturist logo + Hotel Turist from official files", "the bed and the window framed tall", "shot 1 (morning in the room)", "steam from the coffee")

# ------------------------------------------------------------------ Charge&GO (RS, EV chargers, solar carports, installation)
_R_chargego_a = {"charger": ("https://chargego.rs/en/homepage/", "official photo of a Charge&GO fast DC charger at a roadside station")}
_R_chargego_b = {"carport": ("https://chargego.rs/solarne-stanice/", "official photo of a Charge&GO solar carport with chargers")}
_R_chargego_c = {"pedestal": ("https://chargego.rs/punjaci-za-elektricne-automobile/", "official photo of Charge&GO white pedestal AC chargers in a business park")}
F["chargego_a"] = _f(130, "Charge&GO", "Plains", "wide landscape cinematography, summer light", _R_chargego_a,
 "modern cinematic electronic, warm pads, tambura-like plucks, steady pulse, 104 bpm, E major, open plains", [
  ("Aerial view of endless sunflower fields on flat plains at sunrise, a straight road cutting through them", "The camera glides slowly over the sunflowers as the sun rises", "drone glide", False, None, None),
  ("The fast charger from image 1 at a roadside bay in morning light, green trees behind, the charger panels plain without lettering, no cars", "The camera pushes in slowly as the morning light grows on the charger", "slow push-in", False, None, "charger"),
  ("The fast charger from image 1 with one dark electric SUV of generic design with no badges plugged in, cable connected, blank plate, golden hour, nobody around", "The camera orbits slowly around the charger and the car in the golden light", "slow orbit", True, None, "charger"),
  ("A wide calm river at sunset on the plains, a long low bridge far away, warm light on the water", "The warm light shimmers slowly on the wide river", "slow pan", False, None, None),
  ("The fast charger from image 1 at night, its screen glowing softly, quiet roadside, stars above, no cars", "The screen glows steadily as the stars turn slowly overhead", "locked", False, None, "charger")],
 "Charge&GO logo from official files", "the charger and the sunflowers framed tall", "shot 3 (the golden orbit)", "sunrise over the sunflowers")
F["chargego_b"] = _f(131, "Charge&GO", "Sun to Car", "clean architectural cinematography, bright daylight", _R_chargego_b,
 "bright minimal electronic, marimba, soft synth bass, airy pads, 98 bpm, C major, sunny optimism", [
  ("The sun rising over a flat horizon, warm rays across a clean modern business park, nobody around", "The sun rises slowly and warm rays spread across the buildings", "locked wide timelapse", False, None, None),
  ("Aerial view of the solar carport from image 1 beside a modern white building, rows of dark panels, green lawn", "The camera glides slowly above the carport as sunlight glints across the panels", "aerial glide", True, None, "carport"),
  ("The solar carport from image 1 at eye level, the long row of panels overhead, bright clear sky, empty bays", "Sunlight and shadow slide slowly across the bays as the camera dollies along the row", "slow lateral dolly", False, None, "carport"),
  ("Close-up of dark solar cells with fine silver lines, sunlight moving across them, shallow depth of field", "A bright line of sunlight travels slowly across the cells", "macro glide", False, None, None),
  ("The solar carport from image 1 at sunset, one electric car of generic design parked beneath it, blank plate, warm light, nobody around", "The warm sunset light fades slowly beneath the panels", "slow push-in", False, None, "carport")],
 "Charge&GO logo from official files", "the carport and the sun framed tall", "shot 2 (the aerial glide)", "light across the cells")
F["chargego_c"] = _f(132, "Charge&GO", "Every Day", "clean detail cinematography, cool morning light", _R_chargego_c,
 "light urban electronic, soft plucks, warm keys, gentle groove, 94 bpm, A major, everyday rhythm", [
  ("The white pedestal chargers from image 1 in a row across an empty paved parking area at sunrise, long shadows, no cars", "The long shadows slowly shorten as the camera glides along the row of chargers", "slow lateral dolly", True, None, "pedestal"),
  ("Close-up of the rounded white top of a charger from image 1, cool morning light, dew on the surface", "Dew drops glisten as the light grows slowly on the white surface", "macro push-in", False, None, "pedestal"),
  ("Close-up of a charging connector plugged into an electric car's port, a soft green light glowing beside it, nobody in frame", "The green light pulses gently as the charge flows", "macro locked", False, None, None),
  ("Aerial view of a modern business park at golden hour, white buildings, trees and long shadows, no traffic", "The camera drifts slowly over the business park in the warm light", "drone drift", False, None, None),
  ("The pedestal chargers from image 1 at blue hour, their lights glowing softly across the empty parking area", "The charger lights glow steadily as the sky darkens slowly", "slow push-in", False, None, "pedestal")],
 "Charge&GO logo from official files", "the row of chargers framed tall", "shot 1 (the sunrise row)", "the green light pulse")

# ------------------------------------------------------------------ Atara Development (AE, luxury villas and branded residences)
_R_atara_a = {"villa": ("https://atara.ae/projects/luxury-villa-for-sale-pearl-jumeirah-haia/", "official photo of the Haia villa with its pool")}
_R_atara_b = {"villa": ("https://atara.ae/projects/pearl-jumeirah-villa-for-sale-isola/", "official render of the Isola villa")}
_R_atara_c = {"tower": ("https://atara.ae/projects/sheraton-branded-residences-uae/", "official render of the branded residences tower by the sea")}
F["atara_a"] = _f(133, "Atara Development", "Haia", "luxury architectural cinematography, golden hour", _R_atara_a,
 "luxury cinematic ambient, warm strings, soft piano, subtle oud, slow build, 78 bpm, D major, golden hour by the sea", [
  ("Aerial view of a calm turquoise sea along a white sand island shore at sunrise, empty beach", "The camera glides slowly along the shore as soft waves spread over the sand", "drone glide", False, None, None),
  ("The villa from image 1 with its long pool at golden hour, warm light on the stone and wood facade, palms, nobody present", "The pool water ripples softly as the camera glides slowly toward the villa", "slow glide", True, None, "villa"),
  ("Low angle across the still pool surface of the villa from image 1, the facade reflected in the water, warm evening light", "Gentle ripples move the reflection of the facade across the water", "locked low", False, None, "villa"),
  ("Close-up of travertine stone and dark wood panels on a modern facade, sunlight and palm shadows moving across them", "Palm shadows sway slowly across the stone and wood", "macro glide", False, None, None),
  ("The villa from image 1 at blue hour, warm interior lights glowing through the tall glass, the pool lit turquoise, nobody present", "The camera pulls back slowly as the villa glows against the evening sky", "slow pull back", False, None, "villa")],
 "Atara logo + Haia from official files", "the facade and the pool framed tall", "shot 2 (the golden glide)", "the facade reflected in the pool")
F["atara_b"] = _f(134, "Atara Development", "Isola", "sculptural architecture cinematography, light and shadow", _R_atara_b,
 "minimal modern classical, felt piano, low cello, soft synth swells, 72 bpm, E-flat major, calm sculptural", [
  ("The villa from image 1 in soft morning light, its curved white volumes and dark bronze bands, a manicured lawn in front, nobody present", "The camera pushes in slowly as morning light spreads across the curved facade", "slow push-in", False, None, "villa"),
  ("Close-up of a curved white wall meeting a bronze band, a sharp line of sun and shadow moving across it", "The line of sunlight slowly moves along the curve of the wall", "macro locked", False, None, None),
  ("The villa from image 1 at golden hour from a low angle, palms and sculpted trees beside it, long warm shadows", "Long shadows slowly stretch across the lawn as the camera makes a slow half orbit", "slow half orbit", True, None, "villa"),
  ("An empty rooftop terrace with a fire pit at dusk, low lounge seating, the sea glowing on the horizon, nobody present", "The fire pit flames flicker softly as the sky fades to dusk", "locked", False, None, None),
  ("The villa from image 1 at night, warm light glowing through the glass, the curved walls softly lit from below, nobody present", "The warm light glows steadily as the camera pulls back slowly", "slow pull back", False, None, "villa")],
 "Atara logo + Isola from official files", "the curved facade framed tall", "shot 3 (the golden half orbit)", "the line of light on the curve")
F["atara_c"] = _f(135, "Atara Development", "On the Waterfront", "aerial coastal cinematography, soft dawn and dusk", _R_atara_c,
 "modern arabic cinematic, oud, warm strings, deep pulse, elegant build, 86 bpm, A minor to A major, waterfront living", [
  ("Aerial view of calm turquoise water and a white beach at dawn, gentle waves, no boats", "The camera glides slowly over the water as gentle waves roll onto the beach", "drone glide", False, None, None),
  ("The residential tower from image 1 by the sea at sunrise, palm-lined boulevard below, soft pink sky, the facade plain with no sign or lettering", "The camera rises slowly along the tower as the sunrise light grows on its facade", "drone rise", True, None, "tower"),
  ("A high balcony with glass balustrade looking over the sea at golden hour, light curtains moving in the breeze, nobody present", "Sheer curtains move gently in the sea breeze as the light glows on the water", "slow push-in", False, None, None),
  ("The residential tower from image 1 at golden hour from the beach side, an infinity pool in the foreground, nobody present, no sign or lettering", "The pool water ripples softly as the camera glides slowly toward the tower", "slow glide", False, None, "tower"),
  ("The residential tower from image 1 at blue hour, warm lights in the windows, the sea dark blue beside it, no sign or lettering", "The window lights glow steadily as the camera pulls back slowly over the sea", "slow pull back", False, None, "tower")],
 "Atara logo from official files (no third-party hotel brand)", "the tower framed tall", "shot 2 (the sunrise rise)", "curtains in the sea breeze")
# Agent 3 (a3), films 141-150: wave2_top10, one film per company. Format as in make_showcase.py (_f stub).

_R_fairline_a = {"yacht": ("https://fairline.com/yachts/targa-58-gto/", "official photo of the Fairline Targa 58 GTO running at sea")}
F["fairline_a"] = _f(141, "Fairline Yachts", "First Light Run", "British performance cinematography, dawn", _R_fairline_a,
 "modern british cinematic, driving low strings, pulsing synth bass, soft piano, rising build, 104 bpm, E minor, dawn speed", [
  ("A calm grey-blue sea at first light, thin mist on the water, a low headland on the horizon, empty", "Thin mist drifts slowly across the still water as the first light grows on the horizon", "slow push-in", False, None, None),
  ("Low angle at the waterline, the sleek white hull of the yacht from image 1 cutting through calm water at dawn, fine spray lit by the low sun", "The bow slices smoothly through the water, fine spray glowing in the low sun", "low tracking", False, None, "yacht"),
  ("Aerial view of the yacht from image 1 running fast across a calm sea at sunrise, a long white wake curving behind it, warm golden light", "The camera tracks alongside and slowly rises as the yacht carves a long glowing wake", "aerial tracking", True, None, "yacht"),
  ("Teak cockpit and pale leather seating of a luxury sports yacht under an open sunroof at sunrise, nobody aboard, the sea beyond", "Golden light slides slowly across the teak and the leather as the camera glides forward", "slow glide", False, None, None),
  ("The yacht from image 1 at rest on a glassy sea at golden hour, wide view from low on the water, a soft sky", "Gentle ripples catch the golden light as the camera drifts slowly past the yacht", "slow lateral drift", False, None, "yacht")],
 "Fairline logo + Targa 58 GTO from official files", "the wake and the hull framed tall (dealer cut)", "shot 3 (sunrise run)", "spray at the bow")

_R_fountainepajot_a = {"catamaran": ("https://www.catamarans-fountaine-pajot.com/catamarans-a-voile/catamaran-fp48/", "official photo of the Fountaine Pajot FP48 sailing catamaran under sail")}
F["fountainepajot_a"] = _f(142, "Fountaine Pajot", "First Morning Aboard", "sunlit sailing cinematography, French Atlantic light", _R_fountainepajot_a,
 "french modern cinematic, acoustic guitar, airy strings, soft hand percussion, open and light, 92 bpm, G major, morning at anchor", [
  ("Aerial top-down view of the catamaran from image 1 at anchor in a turquoise bay at dawn, white sand below, perfectly calm water", "The camera rises slowly above the anchored catamaran as the dawn light spreads over the bay", "slow aerial rise", False, None, "catamaran"),
  ("The front trampoline net of a sailing catamaran at sunrise, two folded white towels on it, the calm bay beyond, nobody aboard", "Soft morning light grows across the trampoline as the water glitters beyond", "locked low", False, None, None),
  ("The catamaran from image 1 sailing on a deep blue sea with its sails full, sunlight through the sails, a light breeze, wide view", "The camera orbits slowly around the catamaran as its sails fill and the sunlight shines through", "aerial orbit", True, None, "catamaran"),
  ("Close view of a white sail filling with wind against a bright blue sky, the mast rising beyond, sunlight", "The sail ripples and fills slowly in the breeze", "slow tilt up", False, None, None),
  ("The catamaran from image 1 at anchor at sunset off a green island, warm orange sky reflected on still water", "Warm light fades slowly over the still water around the catamaran", "slow push-in", False, None, "catamaran")],
 "Fountaine Pajot logo + FP48 from official files", "the sail and the bay framed tall", "shot 3 (sails full)", "the sail filling")

_R_galeon_a = {"yacht": ("https://www.galeon.yachts/yachts/800-fly", "official photo of the Galeon 800 FLY running at sea")}
F["galeon_a"] = _f(143, "Galeon Yachts", "Flagship at Dawn", "Mediterranean dawn cinematography, aerial", _R_galeon_a,
 "modern cinematic orchestral, warm strings, deep piano, soft electronic pulse, majestic build, 88 bpm, D major, flagship dawn", [
  ("Aerial view of the yacht from image 1 at anchor in a calm Mediterranean bay at dawn, rocky coast and pines, soft pink light, still water", "The camera orbits slowly around the anchored yacht as the pink dawn light grows", "aerial orbit", False, None, "yacht"),
  ("The wide teak swim platform of a large motor yacht lowered to the water at sunrise, clear water lapping at the edge, nobody around", "Small waves lap gently at the platform as the sunlight glitters on the water", "locked low", False, None, None),
  ("Aerial view of the yacht from image 1 cruising across a deep blue sea in the morning sun, a long white wake behind it", "The camera follows and slowly rises as the yacht cruises, its wake spreading across the blue sea", "drone follow", True, None, "yacht"),
  ("The empty flybridge of a luxury motor yacht at golden hour, white sun loungers and a teak table, the open sea beyond", "Golden light moves slowly across the loungers as the camera glides forward", "slow glide", False, None, None),
  ("The yacht from image 1 at anchor at blue hour, warm interior lights glowing, calm water reflecting them", "The reflections of the warm lights shimmer softly on the calm water", "slow push-in", False, None, "yacht")],
 "Galeon logo + 800 FLY from official files", "the yacht and the wake framed tall (dealer cut)", "shot 3 (morning cruise)", "the swim platform")

_R_absolute_a = {"yacht": ("https://www.absoluteyachts.com/en/2026/11/25/absolute-62-fly-new-model/", "official photo of the Absolute 62 FLY at sea")}
F["absolute_a"] = _f(144, "Absolute Yachts", "A Deeper Experience", "Italian coastal cinematography, soft natural light", _R_absolute_a,
 "italian modern cinematic, felt piano, warm cello, soft ambient pads, deep and calm, 76 bpm, F major, still sea", [
  ("Underwater view looking up at the surface of a clear turquoise sea, sun rays streaming down, a calm deep blue below", "Sun rays sway slowly through the water as the camera drifts upward", "slow rise", False, None, None),
  ("The yacht from image 1 leaving a calm bay at dawn under tall limestone cliffs, soft light, still water", "The yacht glides slowly out of the bay as the dawn light reaches the cliffs", "slow aerial follow", False, None, "yacht"),
  ("Aerial view of the yacht from image 1 cruising along a rugged Italian coastline in the morning sun, deep blue water, a gentle wake", "The camera tracks alongside the yacht as it cruises past the cliffs, the wake trailing softly", "aerial tracking", True, None, "yacht"),
  ("An empty flybridge with pale sofas and a teak table at golden hour, the coast beyond, nobody aboard", "Golden light slides across the sofas as the camera glides slowly forward", "slow glide", False, None, None),
  ("The yacht from image 1 at anchor at night in a quiet bay, warm lights glowing, a starry sky, still water", "The warm lights shimmer on the still water as the stars turn slowly overhead", "locked", False, None, "yacht")],
 "Absolute logo + tagline + 62 FLY from official files", "the cliffs and the yacht framed tall", "shot 3 (coastline run)", "sun rays under water")

_R_gulfcraft_a = {"yacht": ("https://gulfcraftgroup.com/news/gulf-craft-takes-centre-stage-at-dibs-2026-with-three-world-debuts", "official photo of the Majesty 100 Terrace running at sea")}
F["gulfcraft_a"] = _f(145, "Gulf Craft", "Arabian Gulf Morning", "Gulf superyacht cinematography, warm haze", _R_gulfcraft_a,
 "arabic modern cinematic, oud phrases, deep strings, soft frame drum, grand and calm, 84 bpm, D minor, gulf morning", [
  ("A calm turquoise Gulf sea at sunrise, warm haze on the horizon, fine golden light on the water, empty", "The golden light spreads slowly across the calm water through the haze", "slow push-in", False, None, None),
  ("Aerial view of the yacht from image 1 cruising across turquoise water at sunrise, a long white wake behind it, warm haze", "The camera orbits slowly around the cruising superyacht as its wake glows in the low sun", "aerial orbit", True, None, "yacht"),
  ("The wide open aft terrace of a superyacht at the waterline, teak deck and white loungers, calm sea beyond, nobody aboard", "Soft light ripples across the teak as small waves glitter beyond the terrace", "slow glide", False, None, None),
  ("Low angle at the waterline, the bow of the yacht from image 1 moving through calm turquoise water, fine spray in the sunlight", "The bow moves smoothly through the water, fine spray sparkling in the sunlight", "low tracking", False, None, "yacht"),
  ("The yacht from image 1 at anchor at dusk off a desert island of pale sand, warm deck lights glowing, still water", "The deck lights glow as the dusk light fades slowly over the still water", "slow aerial drift", False, None, "yacht")],
 "Gulf Craft + Majesty logos from official files", "the superyacht and the wake framed tall (dealer cut)", "shot 2 (sunrise orbit)", "the bow spray")

_R_omniyat_a = {"residence": ("https://www.omniyat.com/news/vela-show-residence-unveiled-at-marasi-bay", "official photo of the VELA show residence living room at sunset")}
F["omniyat_a"] = _f(146, "OMNIYAT", "Waterfront Silence", "ultra-luxury architectural cinematography, golden hour", _R_omniyat_a,
 "minimal luxury cinematic, soft piano, warm pads, low cello, slow and spacious, 66 bpm, B flat major, waterfront dusk", [
  ("Aerial view of a calm city waterway at golden hour, slender glass towers along the water, warm light on the facades, no boats", "The camera glides slowly along the waterway as the golden light reflects on the water", "drone glide", False, None, None),
  ("The living room from image 1 at sunset, warm light pouring through the tall windows across the sofas and stone, nobody present", "The camera pushes in slowly as the warm sunset light moves across the room", "slow push-in", True, None, "residence"),
  ("Macro of a book-matched marble wall with warm light sliding across its veins, shallow depth of field", "A soft line of warm light slides slowly across the marble veins", "macro glide", False, None, None),
  ("A private terrace infinity pool at dusk overlooking the water and the city lights, the surface perfectly still, nobody present", "A gentle ripple crosses the pool as the city lights come on in the distance", "slow lateral dolly", False, None, None),
  ("The living room from image 1 at blue hour, soft lamps glowing, the city lights through the windows, nobody present", "The camera pulls back slowly as the lamps glow and the sky deepens outside", "slow pull back", False, None, "residence")],
 "OMNIYAT logo + VELA from official files", "the window light and the pool framed tall", "shot 2 (sunset living room)", "light on the marble")

_R_andermatt_a = {"village": ("https://www.andermatt-swissalps.ch/en/real-estate/", "official photo of the Andermatt residences by the river with the mountains behind")}
F["andermatt_a"] = _f(147, "Andermatt Swiss Alps", "Four Seasons in the Valley", "alpine seasonal cinematography", _R_andermatt_a,
 "swiss alpine modern cinematic, felt piano, warm strings, soft glockenspiel, steady build, 90 bpm, A major, mountain seasons", [
  ("The apartment buildings from image 1 in summer, the clear mountain river in front, green slopes and peaks, morning sun, nobody around", "The river flows past the stones as the camera glides slowly toward the buildings", "low glide", False, None, "village"),
  ("Aerial view of a high alpine golf course in a green valley at golden hour, mountains around, long shadows, nobody on it", "The camera glides slowly over the fairways as the long shadows stretch", "drone glide", False, None, None),
  ("Aerial view of fresh untouched powder snow on a high mountain ridge under a clear blue sky, fine snow blowing off the crest", "Fine snow blows slowly off the crest in the sunlight as the camera rises", "aerial rise", True, None, None),
  ("An indoor pool with dark water and warm lamps, snow falling outside the tall windows at dusk, nobody present", "Snow falls softly outside as the warm lamp light shimmers on the water", "slow push-in", False, None, None),
  ("The apartment buildings from image 1 in winter at blue hour, snow everywhere, warm windows glowing, the frozen river in front", "Snow falls gently as the warm windows glow in the blue dusk", "slow pull back", False, None, "village")],
 "Andermatt Swiss Alps logo from official files", "the peaks and the residences framed tall", "shot 3 (powder ridge)", "the warm windows in snow")

_R_lanserhof_a = {"room": ("https://lanserhof.com/en/lanserhof-marbella", "official photo of a Lanserhof Marbella guest room in warm light")}
F["lanserhof_a"] = _f(148, "Lanserhof", "Marbella, from 2027", "calm Andalusian wellness cinematography, warm natural light", _R_lanserhof_a,
 "calm cinematic ambient, soft piano, warm pads, distant spanish guitar, deep breath tempo, 62 bpm, D major, mediterranean calm", [
  ("Silhouettes of tall palm trees on a hillside against a soft dawn sky, warm haze over the Mediterranean, empty", "The palm fronds sway slowly in the dawn breeze as the sky warms", "slow pan", False, None, None),
  ("Calm Mediterranean waves spreading over smooth sand at sunrise, foam glowing in the low light, an empty beach", "A thin wave spreads slowly across the sand and retreats, the foam glowing", "top-down locked", False, None, None),
  ("The room from image 1 at sunrise, soft light through sheer curtains across the bed and the pale wood floor, nobody present", "Sheer curtains move gently in the breeze as the morning light grows across the room", "slow push-in", True, None, "room"),
  ("A long still pool lined with pale stone in a quiet garden of olive trees at golden hour, nobody present", "A soft ripple crosses the still pool as the olive leaves move in the breeze", "slow lateral dolly", False, None, None),
  ("The room from image 1 at dusk, a single warm lamp glowing, the garden dark blue through the window, nobody present", "The lamp light glows steadily as the dusk outside deepens slowly", "slow pull back", False, None, "room")],
 "Lanserhof logo + Marbella 2027 from official files", "the curtains and the pool framed tall", "shot 3 (sunrise room)", "the thin wave on the sand")

_R_carpathian_a = {"bottles": ("https://carpathian-singlemalt.com/", "official photo of three Carpathian Single Malt bottles on a cask in the warehouse")}
F["carpathian_a"] = _f(149, "Carpathian Single Malt", "Whisky of the Wild", "Carpathian nature and craft cinematography", _R_carpathian_a,
 "eastern european cinematic folk, cimbalom, low strings, soft frame drum, wooden flute, rising build, 80 bpm, D minor, wild mountains", [
  ("Aerial view of misty Carpathian mountain ridges covered in dark spruce forest at sunrise, clouds in the valleys", "The camera glides slowly over the ridges as the mist drifts through the valleys", "drone glide", True, None, None),
  ("The bottles from image 1 standing on a flat mossy stone beside a clear mountain stream in a green forest gorge, soft light", "The clear water rushes past the stone as the camera drifts slowly toward the bottles", "low drift", False, None, "bottles"),
  ("Macro of the dark oak head of a wine cask with a single drop of amber whisky running down the grain, warm light", "The amber drop runs slowly down the oak grain, catching the warm light", "macro locked", False, None, None),
  ("Long rows of oak casks in a dim stone warehouse, warm light beams through a small window, dust in the air, nobody present", "Dust motes drift slowly through the light beams as the camera glides along the casks", "slow glide", False, None, None),
  ("The bottles from image 1 standing on the head of an oak cask in a warm dim warehouse, soft window light behind them", "Soft light glows through the amber whisky as the camera eases slowly toward the bottles", "slow push-in", False, None, "bottles")],
 "Carpathian logo + 2026 medals from official files", "the ridges and the bottles framed tall", "shot 1 (misty ridges)", "the amber drop")

_R_mammotion_a = {"mower": ("https://mammotion.com/pages/luba-4-awd-robot-lawn-mower", "official photo of the Mammotion LUBA 4 AWD robot mower on a grass slope")}
F["mammotion_a"] = _f(150, "Mammotion", "Perfect Lines", "premium garden cinematography, golden hour, drone", _R_mammotion_a,
 "modern uplifting electronic, plucked synths, warm pads, light percussion, clean build, 100 bpm, C major, spring garden", [
  ("Macro of fresh green grass blades with dew drops at sunrise, shallow depth of field, warm low light", "Dew drops glisten on the grass blades as the low sun brightens", "slow macro push", False, None, None),
  ("The robot mower from image 1 on a steep green lawn slope at golden hour, a modern house blurred behind, warm low light", "The mower climbs slowly up the slope across the grass in the golden light", "low tracking", False, None, "mower"),
  ("Top-down aerial view of a large hillside garden lawn with perfect alternating light and dark mowing stripes at golden hour, the robot mower from image 1 small in the frame", "The camera drifts slowly over the lawn as the small mower moves along a stripe", "top-down drift", True, None, "mower"),
  ("A modern house with large glass windows above a perfectly striped green lawn at sunset, nobody around", "The camera rises slowly as the sunset light spreads across the striped lawn", "drone rise", False, None, None),
  ("The robot mower from image 1 resting on short green grass at dusk, its lights glowing softly, the garden dark blue behind", "The lights glow softly as the dusk deepens slowly around the mower", "slow push-in", False, None, "mower")],
 "Mammotion logo + LUBA 4 AWD from official files", "the stripes and the slope framed tall", "shot 3 (aerial stripes)", "dew on the grass")
ORDER6 = ['domes_a', 'domes_b', 'domes_c', 'pearl_a', 'pearl_b', 'pearl_c', 'numarine_a', 'numarine_b', 'numarine_c', 'amrut_a', 'amrut_b', 'amrut_c', 'nishane_a', 'nishane_b', 'nishane_c', 'zunder_a', 'zunder_b', 'zunder_c', 'evn_a', 'evn_b', 'evn_c', 'maktur_a', 'maktur_b', 'maktur_c', 'chargego_a', 'chargego_b', 'chargego_c', 'atara_a', 'atara_b', 'atara_c', 'fairline_a', 'fountainepajot_a', 'galeon_a', 'absolute_a', 'gulfcraft_a', 'omniyat_a', 'andermatt_a', 'lanserhof_a', 'carpathian_a', 'mammotion_a']

# ---- Wave-5 studio sector films (owner 4 Dec 2026: jewellery, industrial, consumer tech, e-bikes, IT, logistics, fashion); text-to-image, no references ----
F["sec_jewellery"] = _f(51, None, "Fine Light", "luxury still-life cinematography, warm spot light", {},
 "elegant cinematic ambient, soft piano, warm strings, slow build, 72 bpm, E major, fine jewellery", [
  ("Macro of a plain gold ring with a single round diamond resting on dark velvet, a narrow beam of warm light, no engraving, no text", "A narrow beam of light sweeps slowly across the ring and the diamond sparkles", "slow macro push", True, None, None),
  ("A delicate plain gold necklace draped over a smooth grey stone, soft morning light, shallow depth of field", "Soft light glides slowly along the gold chain", "slow glide", False, None, None),
  ("Close-up of an elegant steel wristwatch lying on dark leather, a plain dial with simple hands and no numbers, no text, no logo", "A soft reflection moves slowly across the polished case and glass", "slow orbit", False, None, None),
  ("A pair of pearl earrings on white marble, soft shadows of leaves on the stone", "Leaf shadows sway gently across the marble and the pearls", "locked", False, None, None),
  ("An open dark wooden jewellery box with a few rings and a gold bracelet inside, warm low light, no text", "The camera pushes in slowly as warm light glints on the gold", "slow push", False, None, None)],
 "BIG DOGMA · AI STUDIO | MK", "the ring and the beam framed tall", "shot 1 (the diamond)", "the leaf shadows on the pearls")
F["sec_industrial"] = _f(52, None, "Made Here", "clean industrial cinematography, morning light", {},
 "modern cinematic electronic, steady pulse, warm synth pads, confident build, 96 bpm, D minor, precision manufacturing", [
  ("Wide view of a clean modern factory hall with rows of large grey machines, high windows letting in morning light, nobody present, no signs, no text", "The camera dollies slowly along the rows of machines as light beams fall through the windows", "slow dolly", True, None, None),
  ("Close-up of a machine tool milling a steel part, a fine spray of coolant, metal chips, plain grey machine housing without text", "The spinning cutter moves steadily across the steel as coolant sprays", "locked", False, None, None),
  ("An orange industrial robotic arm in a clean production cell holding a metal part, plain walls, nobody present", "The robotic arm moves smoothly and slowly from left to right", "slow orbit", False, None, None),
  ("Neat stacks of finished metal components on wooden pallets in a bright warehouse, beams of light, no labels", "The camera glides slowly past the stacks through the beams of light", "slow glide", False, None, None),
  ("Exterior of a modern factory building at dusk with warm lit windows and an empty loading bay, plain facade without signs", "The window lights glow as the camera pulls back slowly", "slow pull back", False, None, None)],
 "BIG DOGMA · AI STUDIO | MK", "the factory hall framed tall", "shot 1 (the hall)", "the robotic arm")
F["sec_tech"] = _f(53, None, "Small Wonders", "minimal product cinematography, soft daylight", {},
 "modern minimal electronic, soft synth plucks, light beat, curious and clean, 100 bpm, A major, design gadgets", [
  ("A sleek minimal wireless speaker in light grey fabric and aluminium on a walnut sideboard in a calm living room at dusk, no logo, no text", "The camera pushes in slowly as warm lamp light glows on the speaker", "slow push", True, None, None),
  ("Macro of a fabric speaker grille and a brushed aluminium edge, no logo", "A soft band of light sweeps slowly across the fabric and the metal", "macro glide", False, None, None),
  ("A small white quadcopter drone hovering above a misty lake at sunrise, wide view, no markings", "The drone hovers steadily as mist drifts slowly over the water", "slow orbit", False, None, None),
  ("A compact white 3D printer building a small white object layer by layer in a bright studio, plain casing without text or screen content", "The print nozzle moves back and forth as the object slowly grows", "locked", False, None, None),
  ("A modern living room at night, soft lamps glowing, a small white sensor on the wall, large window with city lights", "The room lights warm up gently as the camera pans slowly", "slow pan", False, None, None)],
 "BIG DOGMA · AI STUDIO | MK", "the speaker framed tall", "shot 1 (the speaker)", "the hovering drone")
F["sec_ebike"] = _f(54, None, "City in Motion", "urban lifestyle cinematography, golden light", {},
 "upbeat modern indie electronic, light guitar, bright pulse, free and urban, 108 bpm, G major, city riding", [
  ("A sleek matte black electric bicycle parked on a quiet cobblestone street at sunrise, old facades in soft focus, no logo, no text", "The camera orbits slowly around the parked e-bike in the low sun", "slow orbit", True, None, None),
  ("Close-up of the rear wheel of an electric bicycle rolling along a smooth city cycle lane, motion blur on the ground", "The wheel spins steadily as the lane slides past", "tracking low", False, None, None),
  ("A cyclist seen from far behind riding an electric bicycle along a riverside path at golden hour, small in the frame", "The cyclist rides slowly away along the path as the camera follows", "slow follow", False, None, None),
  ("An electric bicycle leaning against a wooden fence on a mountain trail, a green valley below, no logo", "Clouds drift slowly over the valley", "locked", False, None, None),
  ("An electric bicycle parked under a street lamp on a wet city street at night, reflections in the puddles, no signs", "Rain ripples move across the puddles under the lamp light", "slow push", False, None, None)],
 "BIG DOGMA · AI STUDIO | MK", "the bike framed tall", "shot 1 (the parked e-bike)", "the rolling wheel")
F["sec_it"] = _f(55, None, "Signal", "cool technology cinematography, blue hour", {},
 "ambient modern electronic, soft arpeggio, deep pads, focused and calm, 90 bpm, C minor, digital work", [
  ("A modern open office at blue hour, rows of empty desks with monitors glowing with soft abstract blue light, nobody present, no text on screens", "The camera dollies slowly between the desks", "slow dolly", True, None, None),
  ("Close-up of a server rack in a dark data room with rows of small blinking green and blue lights, no labels", "The small lights blink as the camera glides slowly along the rack", "slow glide", False, None, None),
  ("Abstract macro of glass fibre cables in the dark with streaks of blue and white light flowing through them", "Pulses of light flow steadily along the fibres", "locked", False, None, None),
  ("A laptop on a wooden desk by a window at dawn, the screen showing a soft abstract gradient, a cup of coffee steaming, no text", "Steam rises slowly from the cup as dawn light grows", "locked", False, None, None),
  ("A city skyline at night seen from a high office window, glass reflections, nobody present", "City lights twinkle as the camera pulls back slowly from the window", "slow pull back", False, None, None)],
 "BIG DOGMA · AI STUDIO | MK", "the office framed tall", "shot 1 (the office)", "the flowing fibres")
F["sec_logistics"] = _f(56, None, "On Time", "wide logistics cinematography, dawn light", {},
 "driving modern cinematic, steady drums, warm strings, forward motion, 104 bpm, E minor, roads and ports", [
  ("Aerial view of a modern logistics hub at dawn, a long warehouse and rows of white trucks without markings, no signs", "The drone glides slowly over the hub as dawn light spreads", "drone glide", True, None, None),
  ("A single white truck without markings driving along an empty highway through green hills in the morning", "The truck drives steadily along the highway as the camera follows from the side", "tracking", False, None, None),
  ("Inside a large clean warehouse, tall racks filled with pallets, beams of light from skylights, nobody present, no labels", "The camera dollies slowly along the aisle through the light beams", "slow dolly", False, None, None),
  ("Stacked shipping containers in plain colours at a port at sunset, tall cranes standing still, calm water, no text", "The camera pans slowly across the containers in the warm light", "slow pan", False, None, None),
  ("A white truck without markings at a lit loading dock at night, nobody around", "The dock lights glow as the camera pushes in slowly", "slow push", False, None, None)],
 "BIG DOGMA · AI STUDIO | MK", "the hub framed tall", "shot 1 (the hub)", "the truck on the highway")
F["sec_fashion"] = _f(57, None, "Thread", "soft editorial cinematography, natural light", {},
 "elegant modern ambient, soft piano, light strings, airy pulse, 84 bpm, F major, fabrics and craft", [
  ("Folds of flowing ivory silk moving in a soft breeze against a warm neutral backdrop", "The silk ripples and flows slowly in the breeze", "locked", True, None, None),
  ("A tailored camel wool coat on a dress form in a bright minimal studio, no head, no people", "Soft window light moves slowly across the wool", "slow orbit", False, None, None),
  ("Spools of coloured thread on a wooden table in a sunlit atelier, dust floating in the light", "Dust drifts slowly through the sunbeam as the camera glides", "slow glide", False, None, None),
  ("A rail of elegant garments in neutral tones in a minimal boutique with stone floor, nobody present, no labels", "The camera dollies slowly along the rail", "slow dolly", False, None, None),
  ("Neatly folded knitwear stacked on a stone table in morning light, soft shadows", "Soft shadows move slowly across the knitwear", "locked", False, None, None)],
 "BIG DOGMA · AI STUDIO | MK", "the silk framed tall", "shot 1 (the silk)", "the thread spools")
ORDER7 = ["sec_jewellery", "sec_industrial", "sec_tech", "sec_ebike", "sec_it", "sec_logistics", "sec_fashion"]

# ---- Wave-5 research sectors (owner 4 Dec 2026: all 10); text-to-image, no references ----
F["sec_tiles"] = _f(58, None, 'Stone, Water, Light', 'quiet architectural cinematography, soft daylight', {},
 'calm modern ambient, soft piano, airy pads, slow build, 70 bpm, D major, stone and water', [
  ('A modern spa bathroom with large marble-effect porcelain wall slabs, a freestanding white bathtub, morning haze through a tall window, no people, no text, no logos', 'Morning light slowly brightens the room as the camera pushes in toward the bathtub', 'slow push', True, None, None),
  ('Extreme close-up of a marble-effect porcelain slab with grey veining, a narrow streak of light across it, no text', 'The streak of light travels slowly across the veining', 'macro glide', False, None, None),
  ('A single water drop falling into a matte white ceramic basin, dark background', 'The drop falls and a ripple spreads slowly across the water in the basin', 'locked', False, None, None),
  ('Top-down view of a pale stone kitchen island worktop with a bowl of lemons, soft daylight, no people, no text, no logos', 'The camera slides slowly over the worktop toward the lemons', 'top-down slide', False, None, None),
  ('A walk-in shower with large grey stone tiles and a glass panel opening onto a calm spa bathroom at dusk, warm lights, no people, no text, no logos', 'The camera pulls back slowly to reveal the whole bathroom', 'slow pull back', False, None, None)],
 'BIG DOGMA · AI STUDIO | MK', 'the bathtub framed tall', 'shot 1 (the bathroom)', 'the water drop')
F["sec_coffee"] = _f(59, None, 'From Cherry to Cup', 'warm sensory cinematography, dawn light', {},
 'warm acoustic modern, soft guitar, light percussion, cosy and slow, 84 bpm, A major, coffee ritual', [
  ('A warm empty café interior at dawn, wooden bar with a steaming white cup of coffee, sunlight through large windows, no people, no text, no logos', 'Steam rises from the cup as the camera dollies slowly toward the bar', 'slow dolly', True, None, None),
  ('Aerial view of green terraced coffee rows on a hillside in morning mist', 'The camera drifts slowly over the terraces as mist moves', 'drone drift', False, None, None),
  ('Close-up of ripe red coffee cherries on a branch with dew drops, soft green background', 'Leaves sway gently as the focus shifts slowly', 'locked', False, None, None),
  ('Freshly roasted dark coffee beans tumbling into a round metal cooling tray, warm light, no text', 'The beans tumble and turn slowly in the tray', 'locked', False, None, None),
  ('Macro of espresso pouring in two thin streams into a white cup with golden crema, dark background, no logo', 'The espresso streams flow and the crema slowly rises', 'macro locked', False, None, None)],
 'BIG DOGMA · AI STUDIO | MK', 'the café framed tall', 'shot 1 (the café)', 'the espresso pour')
F["sec_chocolate"] = _f(60, None, 'Slow Gold', 'dark luxurious food cinematography, warm spot light', {},
 'sensual modern cinematic, soft piano, cello, slow pulse, 68 bpm, C minor, chocolate and gold', [
  ('A ribbon of molten dark chocolate folding over itself, glossy, warm light, dark background', 'The chocolate ribbon flows and folds slowly', 'macro locked', True, None, None),
  ('A cocoa pod split open on dark wood, showing the pale beans inside, warm low light', 'The camera pushes in slowly on the open pod', 'slow push', False, None, None),
  ('A dark chocolate bar broken in two on black slate, small crumbs, no text, no wrapper', 'Small crumbs settle slowly as warm light glints on the edges', 'locked', False, None, None),
  ('Overhead view of an open gift box of round pralines on black marble, no text, no logo', 'The box rotates slowly beneath the camera', 'overhead rotate', False, None, None),
  ('Hazelnuts and flakes of sea salt resting on a glossy smooth chocolate surface, warm light', 'Light moves slowly across the glossy surface', 'locked', False, None, None)],
 'BIG DOGMA · AI STUDIO | MK', 'the chocolate ribbon framed tall', 'shot 1 (the chocolate)', 'the praline box')
F["sec_pet"] = _f(61, None, 'Real Ingredients, Real Joy', 'warm natural cinematography, golden light', {},
 'happy light acoustic, ukulele and soft guitar, gentle claps, warm and playful, 104 bpm, G major, pets at home', [
  ('A golden retriever running through tall grass in a meadow at golden hour, wide view, no people', 'The dog runs across the meadow as the camera tracks alongside', 'tracking', True, None, None),
  ('Top-down view of a fresh salmon fillet, herbs, carrots and peas arranged on dark slate', 'The camera slides slowly over the ingredients', 'top-down slide', False, None, None),
  ('Dry pet food kibble falling into a white ceramic bowl on a wooden floor, no text', 'The kibble pours into the bowl and settles', 'locked', False, None, None),
  ('A grey cat sitting on a windowsill in soft morning light, shallow depth of field', 'The cat slowly turns its head toward the window', 'locked', False, None, None),
  ('A bowl on a wooden floor in a sunny modern living room, a dog bed nearby, no people', 'The camera pushes in slowly toward the bowl in the sunlight', 'slow push', False, None, None)],
 'BIG DOGMA · AI STUDIO | MK', 'the running dog framed tall', 'shot 1 (the meadow)', 'the cat at the window')
F["sec_outdoor"] = _f(62, None, 'The Outdoor Room', 'calm architectural lifestyle cinematography, sun to dusk', {},
 'relaxed modern chill, soft guitar, warm pads, light beat, 92 bpm, F major, summer terrace', [
  ('A modern terrace with an aluminium bioclimatic pergola, lounge furniture and a turquoise infinity pool facing the sea at dusk, warm lights, no people, no text, no logos', 'The pergola lights glow as the camera dollies slowly under the roof', 'slow dolly', True, None, None),
  ('Aerial view of a turquoise infinity pool on a hillside villa terrace overlooking the sea, no people, no text, no logos', 'The camera pulls back slowly into the air', 'drone pull back', False, None, None),
  ('Rain falling on the closed aluminium louvres of a pergola, drops running off the edge, close view', 'Raindrops run slowly off the louvre edge', 'macro locked', False, None, None),
  ('A morning terrace with an aluminium pergola, its louvres half open, sunlight falling in stripes on the floor, no people, no text, no logos', 'The light stripes shift slowly across the floor', 'locked', False, None, None),
  ('A small wooden outdoor sauna cabin in a snowy garden at dusk, warm light in the window, steam drifting, no people, no text, no logos', 'Steam drifts slowly as the camera pushes in', 'slow push', False, None, None)],
 'BIG DOGMA · AI STUDIO | MK', 'the terrace framed tall', 'shot 1 (the terrace)', 'the rain on the louvres')
F["sec_paint"] = _f(63, None, 'Colour Moves In', 'clean colourful interior cinematography, soft daylight', {},
 'bright modern pop ambient, soft synths, light percussion, optimistic, 100 bpm, E major, colour and home', [
  ('A bright modern living room with one wall painted deep sage green, a sofa and plants, soft daylight, no people, no text, no logos', 'Sunlight moves slowly across the green wall', 'slow pan', True, None, None),
  ('Clouds of blue and terracotta pigment blooming in clear water, white background', 'The pigment clouds bloom and swirl slowly', 'macro locked', False, None, None),
  ('Close-up of a warm beige Venetian plaster wall texture under raking side light', 'The camera slides slowly along the textured wall', 'lateral dolly', False, None, None),
  ('Top view of an open tin of thick glossy coral paint swirling, no brush, no label', 'The paint swirls slowly in the tin', 'overhead rotate', False, None, None),
  ('A whitewashed Mediterranean house with blue shutters at golden hour, wide view, no people, no text, no logos', 'The camera rises slowly in front of the house', 'drone rise', False, None, None)],
 'BIG DOGMA · AI STUDIO | MK', 'the green wall framed tall', 'shot 1 (the room)', 'the pigment in water')
F["sec_origin"] = _f(64, None, 'Origin', 'sunlit terroir cinematography, Mediterranean light', {},
 'warm Mediterranean acoustic, guitar, soft strings, gentle and proud, 80 bpm, D major, land and harvest', [
  ('Aerial view of silver-green olive groves on hills leading to the sea at sunrise', 'The camera glides slowly over the groves toward the sea', 'drone glide', True, None, None),
  ('Close-up of a bee landing on a small purple thyme flower, shallow depth of field', 'The bee moves on the flower as the stems sway gently', 'macro locked', False, None, None),
  ('Fresh green and black olives tumbling into a wooden crate in an olive grove', 'The olives tumble and settle in the crate', 'locked', False, None, None),
  ('Green-gold olive oil pouring into a small glass dish, backlit by the sun', 'The oil flows slowly and glows in the backlight', 'macro locked', False, None, None),
  ('A honeycomb frame with golden honey dripping slowly, blurred green hillside behind', 'Honey drips slowly from the comb', 'locked', False, None, None)],
 'BIG DOGMA · AI STUDIO | MK', 'the groves framed tall', 'shot 1 (the groves)', 'the oil pour')
F["sec_agri"] = _f(65, None, 'The Season', 'epic wide agricultural cinematography, low sun', {},
 'epic cinematic orchestral, warm brass, steady drums, wide and proud, 90 bpm, B flat major, farming year', [
  ('A modern red tractor pulling a plough across dark soil at sunrise, wide view, no markings, no text', 'The tractor drives steadily as the camera tracks alongside low', 'tracking low', True, None, None),
  ('Top-down drone view of a seed drill pulled across a brown field, leaving neat parallel lines', 'The machine moves slowly, drawing lines in the soil', 'top-down drone', False, None, None),
  ('A combine harvester in a golden wheat field with dust backlit by the low sun, wide view, no markings', 'Dust drifts slowly through the sunlight as the harvester moves', 'locked wide', False, None, None),
  ('A tractor with a wide sprayer boom at the edge of a green field in morning light, no markings', 'The camera pushes in slowly as morning mist drifts', 'slow push', False, None, None),
  ('A tractor parked in front of a wooden barn at night under a starry sky, warm work lights on, no markings', 'The stars glitter as the camera orbits slowly', 'slow orbit', False, None, None)],
 'BIG DOGMA · AI STUDIO | MK', 'the tractor framed tall', 'shot 1 (the tractor)', 'the seed drill lines')
F["sec_gear"] = _f(66, None, 'Into the Wild', 'vast landscape adventure cinematography', {},
 'adventurous modern cinematic, driving drums, soaring strings, 112 bpm, A minor, mountains and lakes', [
  ('A small orange tent glowing on a mountain ridge at night under the Milky Way, wide view', 'Stars glitter as the camera pushes in slowly', 'slow push', True, None, None),
  ('Close-up of a ski tip cutting through fresh powder snow in sunlight, no logo', 'Snow sprays in slow motion as the ski moves forward', 'tracking', False, None, None),
  ('Overhead drone view of a red kayak gliding across a mirror-calm mountain lake', 'The kayak glides slowly, leaving a thin wake', 'top-down drone', False, None, None),
  ('A hiking backpack resting on a granite summit with clouds rolling below, no logo', 'Clouds roll slowly below as the camera orbits', 'slow orbit', False, None, None),
  ('A tiny distant skier making a turn on a wide sunlit snow slope, far away', 'The skier carves slowly across the slope, snow spraying', 'locked wide', False, None, None)],
 'BIG DOGMA · AI STUDIO | MK', 'the tent framed tall', 'shot 1 (the tent)', 'the kayak on the lake')
F["sec_packaging"] = _f(67, None, 'Made to Hold', 'refined industrial still-life cinematography, warm studio light', {},
 'modern minimal cinematic, warm synth pulse, soft piano, precise and calm, 88 bpm, F minor, glass and craft', [
  ('A row of elegant empty glass bottles with embossed shoulders, backlit on a white plinth, no labels, no text', 'The camera dollies slowly along the row of bottles', 'slow dolly', True, None, None),
  ('A glowing orange gob of molten glass falling into a metal mould, dark factory background', 'The molten glass drops slowly into the mould', 'locked', False, None, None),
  ('A freshly formed glass bottle cooling on a conveyor, glowing orange at the base, dark background, no text', 'The glow fades slowly as the bottle cools', 'macro locked', False, None, None),
  ('Neat stacks of plain kraft paper boxes and moulded fibre trays on a light table, soft light, no text', 'Soft light moves slowly across the boxes', 'slow glide', False, None, None),
  ('Close-up of recycled paper fibre flakes drifting and settling on a beige surface, warm light', 'The fibre flakes drift down slowly and settle', 'macro locked', False, None, None)],
 'BIG DOGMA · AI STUDIO | MK', 'the bottles framed tall', 'shot 1 (the bottles)', 'the molten glass')
ORDER8 = ['sec_tiles', 'sec_coffee', 'sec_chocolate', 'sec_pet', 'sec_outdoor', 'sec_paint', 'sec_origin', 'sec_agri', 'sec_gear', 'sec_packaging']



# ------------------------------------------------------------------ ORDER10 (owner 5 Dec 2026: "start the render batch for the missing sector films").
# Generic studio films for the sectors that still borrowed the closest film: yachts, whisky, EV charging, hotels/resorts, perfume, insurance.
# Written after the 5 Dec video QA: no hands in close-up, no faces, no crowds, no complex pouring liquids, no morphing transitions,
# plain named objects instead of "no logo" (Qwen-Image paints lettering on implied brand surfaces), slow locked or single-axis camera moves.
F["sec_yacht"] = _f(68, None, 'Open Water', 'luxury marine cinematography, golden hour, calm sea', {},
 'elegant cinematic, piano, warm strings, slow swell, 72 bpm, D major, open sea', [
  ('A sleek white motor yacht cruising on a calm turquoise sea at golden hour, aerial three-quarter view, gentle white wake, no people, plain white hull', 'The yacht glides forward as the camera follows from above', 'drone follow', True, None, None),
  ('The empty teak aft deck of a luxury yacht with cream sofa cushions, calm sea behind, warm evening light, no people', 'The camera dollies slowly across the deck', 'slow dolly', False, None, None),
  ('Close view of a polished stainless steel bow rail with calm blue sea passing below, sunlight glints', 'Sea water slides past below the rail', 'locked', False, None, None),
  ('A yacht anchored in a quiet bay with limestone cliffs and clear green water at sunset, wide view, no people', 'The camera rises slowly over the bay', 'drone rise', False, None, None),
  ('A yacht interior saloon with cream leather sofas, walnut panels and wide windows onto the sea, soft daylight, no people', 'Light shimmers slowly on the ceiling from the water', 'slow push', False, None, None)],
 'BIG DOGMA · AI STUDIO | MK', 'the yacht framed tall', 'shot 1 (the yacht)', 'the anchored bay')
F["sec_whisky"] = _f(69, None, 'Patience', 'dark warm cellar cinematography, amber spot light', {},
 'slow soulful blues, warm guitar, double bass, smoky and calm, 70 bpm, E minor, aged spirit', [
  ('Long rows of oak casks stacked in a dim stone cellar, warm amber lamps, dust in the light beams, no people', 'The camera dollies slowly along the rows of casks', 'slow dolly', True, None, None),
  ('A copper pot still in a distillery hall, warm light reflecting on the curved copper, no people, no text', 'The camera arcs slowly around the still', 'slow arc', False, None, None),
  ('A crystal tumbler of amber whisky with one large clear ice sphere on a dark walnut table, warm side light, still liquid', 'Light moves slowly across the glass and the ice', 'macro locked', False, None, None),
  ('Golden barley field under a stormy sky at dusk, wide view, wind moving the ears', 'The barley sways as the camera drifts low over the field', 'low drift', False, None, None),
  ('A plain unlabelled glass decanter of amber spirit beside a closed oak cask end, dark background, warm light', 'The camera pushes in slowly on the decanter', 'slow push', False, None, None)],
 'BIG DOGMA · AI STUDIO | MK', 'the casks framed tall', 'shot 1 (the cellar)', 'the tumbler')
F["sec_evcharge"] = _f(70, None, 'Charged', 'clean modern night cinematography, cool and warm contrast', {},
 'modern electronic, pulsing synth, soft beat, forward motion, 110 bpm, A minor, electric night', [
  ('A modern EV charging station canopy at night with glowing white light strips, wet asphalt reflections, one silver electric car parked, no people, no text', 'The camera dollies slowly under the canopy', 'slow dolly', True, None, None),
  ('A silver electric car driving on an empty coastal road at dusk, side tracking view, no people visible', 'The car drives along the coast as the camera tracks alongside', 'tracking', False, None, None),
  ('Close view of a charging cable plugged into the side port of a silver car, a small green light glowing, night', 'The green light pulses slowly', 'macro locked', False, None, None),
  ('Aerial view of a highway service area with a row of charging pillars lit at night, a few parked cars, no text', 'The camera rises slowly above the service area', 'drone rise', False, None, None),
  ('A row of solar panels on a charging hub roof at sunrise, warm light, wide view, no people', 'The camera slides slowly along the panels', 'lateral dolly', False, None, None)],
 'BIG DOGMA · AI STUDIO | MK', 'the charging canopy framed tall', 'shot 1 (the canopy)', 'the coastal road')
F["sec_hotel"] = _f(71, None, 'Stay', 'warm hospitality cinematography, soft natural light', {},
 'warm modern lounge, soft piano, brushed drums, relaxed, 88 bpm, F major, arrival and rest', [
  ('An elegant hotel lobby with a marble floor, tall windows, warm pendant lights and green plants, empty, soft morning light', 'The camera glides slowly into the lobby', 'slow dolly', True, None, None),
  ('A hotel suite with a crisp white bed, linen curtains moving slightly, a sea view through the open balcony door, no people', 'The curtains move gently as the camera pushes in', 'slow push', False, None, None),
  ('An outdoor infinity pool of a hillside resort at sunset with empty sun loungers and the sea beyond, no people', 'The camera rises slowly over the pool edge', 'drone rise', False, None, None),
  ('A breakfast table on a sunny terrace with fresh fruit, croissants, a white coffee cup and orange juice, no people', 'Sunlight and leaf shadows move slowly over the table', 'locked', False, None, None),
  ('A resort at night with warm lit windows, palm trees and a calm lit pool, wide view, no people', 'The camera pulls back slowly', 'slow pull back', False, None, None)],
 'BIG DOGMA · AI STUDIO | MK', 'the lobby framed tall', 'shot 1 (the lobby)', 'the suite')
F["sec_perfume"] = _f(72, None, 'Essence', 'luxurious still-life cinematography, soft gradient light', {},
 'sensual ambient, airy pads, soft harp, slow, 66 bpm, B minor, fragrance', [
  ('A faceted clear glass perfume bottle with a smooth black cap on a plain pale stone plinth, soft pink gradient background, smooth blank glass', 'The camera arcs slowly around the bottle', 'slow arc', True, None, None),
  ('Fresh white jasmine flowers and orange blossoms with dew, soft morning light, shallow depth of field', 'The petals tremble slightly in a light breeze', 'macro locked', False, None, None),
  ('Wisps of soft white mist drifting slowly over dark water, black background, calm', 'The mist drifts and curls slowly', 'locked', False, None, None),
  ('Dry amber resin pieces, a vanilla pod and dark wood chips arranged on dark slate, warm side light', 'Light sweeps slowly across the ingredients', 'locked', False, None, None),
  ('The same faceted clear glass bottle with a black cap on wet black stone, small water droplets on the glass, a soft beam of light, smooth blank glass', 'The camera pushes in slowly as light glints', 'slow push', False, None, None)],
 'BIG DOGMA · AI STUDIO | MK', 'the bottle framed tall', 'shot 1 (the bottle)', 'the jasmine')
F["sec_insurance"] = _f(73, None, 'Covered', 'warm reassuring lifestyle cinematography, soft daylight', {},
 'hopeful acoustic, piano and soft strings, gentle and steady, 90 bpm, C major, safety and home', [
  ('A family house with a garden at golden hour, warm light in the windows, a bicycle leaning on the fence, wide view, no people', 'The camera rises slowly in front of the house', 'drone rise', True, None, None),
  ('A quiet tree-lined street after rain, wet asphalt shining, a parked car under the trees, no people, no text', 'The camera dollies slowly along the street', 'slow dolly', False, None, None),
  ('A sturdy umbrella open on a wooden porch in light rain, raindrops running off its edge', 'Raindrops fall and run off the umbrella edge', 'locked', False, None, None),
  ('A bright modern kitchen in the morning with a vase of tulips on the table, no people', 'Morning light moves slowly across the room', 'slow pan', False, None, None),
  ('A small sailboat moored safely in a calm harbour at sunset, wide view, no people', 'The boat rocks gently as the camera pulls back', 'slow pull back', False, None, None)],
 'BIG DOGMA · AI STUDIO | MK', 'the house framed tall', 'shot 1 (the house)', 'the harbour')
ORDER10 = ["sec_yacht", "sec_whisky", "sec_evcharge", "sec_hotel", "sec_perfume", "sec_insurance"]

# ------------------------------------------------------------------ Dongfeng (CN car maker; owner 4 Dec: "research this Chinese car manufacturer ... couple of videos
# using the manufacturer's cars"). Pitched twice: Dongfeng international (EN + 中文 page) and the official MK importer ABC Brother (MK page). Cars come from
# the official photos (dongfeng.mk / dongfeng-global.com, research 4 Dec); the edit model keeps each car's real shape, lights and accents. One car per film,
# so a viewer never sees one model turn into another. Plates blank, no other cars, no lettering except the car's own badges.
_R_dongfeng_a = {"gs": ("https://dongfeng.mk/shine-gs/", "official photo of the black Dongfeng Shine GS with orange accent lines, front three-quarter view")}
_R_dongfeng_b = {"mage": ("https://dongfeng.mk/mage-phev/", "official key visual of the white Dongfeng Mage PHEV, front three-quarter view")}
_R_dongfeng_c = {"huge": ("https://dongfeng.mk/huge/", "official photo of the white Dongfeng Huge SUV, front three-quarter view")}
_NC = ", blank number plate, no other cars, no people"
F["dongfeng_a"] = _f(151, "Dongfeng", "Shine GS · After Dark", "night urban and mountain-dawn automotive cinematography, wet reflections, orange accents", _R_dongfeng_a,
 "dark modern cinematic electronic, deep pulse, warm analog synths, rising drums, 104 bpm, E minor, night drive into sunrise", [
  ("Aerial view of a modern city in a wide valley at night, wet streets glowing, mountains dark around it, light rain", "The camera glides slowly over the glowing wet streets toward the mountains", "drone glide", False, None, None),
  ("The black SUV from image 1 parked on a wet empty city street at night, its orange accent lines and LED headlights glowing, neon and street lights reflected on the wet asphalt" + _NC, "Reflections ripple across the wet asphalt as the camera orbits slowly around the SUV", "slow orbit", True, None, "gs"),
  ("Close-up of the front LED headlight and the orange accent line of the black SUV from image 1 in the dark, rain drops on the paint", "The headlight glows on and rain drops slide slowly down the glossy black paint", "macro push-in", False, None, "gs"),
  ("The black SUV from image 1 driving along a winding mountain road at dawn, mist in the valleys below, first sunlight on the peaks" + _NC, "The camera follows the SUV along the winding road as the mist glows in the first light", "drone follow", False, None, "gs"),
  ("The black SUV from image 1 parked at a mountain viewpoint at sunrise, the city far below in the valley, golden light on the glossy paint" + _NC, "The sun rises slowly and golden light slides along the SUV", "slow push-in", False, None, "gs")],
 "Dongfeng logo + Shine GS from official files", "the SUV and the wet street framed tall", "shot 2 (the night orbit)", "the headlight in the rain")
F["dongfeng_b"] = _f(152, "Dongfeng", "Mage PHEV · Quiet Power", "clean architectural automotive cinematography, sea light, reflective surfaces", _R_dongfeng_b,
 "minimal modern cinematic, soft piano, airy pads, gentle electronic pulse, 92 bpm, A major, calm electric future", [
  ("A calm sea at dawn meeting a minimalist white concrete pavilion with a shallow reflecting pool, soft pastel sky, nobody present", "The reflecting pool mirrors the slowly brightening sky", "slow lateral dolly", False, None, None),
  ("The white SUV from image 1 standing on the reflective wet plaza of a minimalist white pavilion by the sea at sunrise, perfect mirror reflection beneath it" + _NC, "The camera orbits slowly around the SUV as its reflection shimmers on the wet plaza", "slow orbit", True, None, "mage"),
  ("Close-up of a charging cable plugged into the side charging port of a white car, a soft green indicator light glowing, sea light behind, shallow depth of field, no text", "The green light pulses gently as soft light moves across the white paint", "macro locked", False, None, None),
  ("The white SUV from image 1 driving along an empty coastal road at golden hour, the sea glittering beside it" + _NC, "The camera tracks alongside the SUV as the sea glitters in the low sun", "tracking", False, None, "mage"),
  ("The white SUV from image 1 parked beside the white pavilion at blue hour, its LED lights on, the sea dark blue behind" + _NC, "The lights glow as the sky slowly deepens to night", "slow pull back", False, None, "mage")],
 "Dongfeng logo + Mage PHEV from official files", "the SUV and its reflection framed tall", "shot 2 (the mirror orbit)", "the charging light")
F["dongfeng_c"] = _f(153, "Dongfeng", "Huge · Roads of Macedonia", "epic landscape automotive cinematography, Balkan lakes, canyons and mountains", _R_dongfeng_c,
 "balkan modern cinematic, kaval flute, warm strings, deep drums, steady build, 96 bpm, D dorian, a journey through mountains", [
  ("Aerial view at sunrise of a large calm mountain lake with a small medieval stone church on a cliff above the water, mist over the lake, mountains beyond", "The camera glides slowly past the church as the mist glows in the sunrise", "drone glide", False, None, None),
  ("The white SUV from image 1 on a lakeside road at sunrise, the calm lake and mountains behind, soft golden light" + _NC, "The camera orbits slowly around the SUV as the golden light grows on the lake", "slow orbit", True, None, "huge"),
  ("The white SUV from image 1 driving along a narrow road through a deep green canyon beside a turquoise river, steep rock walls" + _NC, "The camera follows the SUV through the canyon as the river glitters below", "drone follow", False, None, "huge"),
  ("The white SUV from image 1 on a mountain pass road through golden autumn beech forest, peaks beyond" + _NC, "The SUV climbs the pass slowly as golden leaves drift in the light", "drone follow", False, None, "huge"),
  ("The white SUV from image 1 parked at a viewpoint at dusk above a wide valley, the lights of a small town glowing below" + _NC, "The town lights come on slowly below as the sky darkens", "slow push-in", False, None, "huge")],
 "Dongfeng logo + Huge from official files", "the SUV and the canyon framed tall", "shot 2 (the lake orbit)", "the church above the lake")
ORDER9 = ["dongfeng_a", "dongfeng_b", "dongfeng_c"]

# owner 4 Dec: "Create a video for all the models in the image above" -> one film for each further model in the official photo set
# (Vigo, Box, Mage, Shine, Shine Max, 007, 008, Voyah Courage). Where only a side view exists (global site PNGs) the car is shown
# whole and at a distance; no close-ups of parts the photo does not show.
def _car(k, url, what): return {k: (url, what)}
F["dongfeng_d"] = _f(154, "Dongfeng", "Vigo · Weekend Wild", "outdoor adventure automotive cinematography, forest and lake, morning light",
 _car("vigo", "https://dongfeng.mk/vigo/", "official photo of the green Dongfeng Vigo electric SUV on the road"),
 "upbeat indie cinematic, acoustic guitar, claps, warm bass, bright build, 108 bpm, G major, weekend escape", [
  ("Aerial view of a calm forest lake at sunrise, mist over the water, pine forest all around, nobody present", "Mist drifts slowly over the lake as the camera glides forward", "drone glide", False, None, None),
  ("The green SUV from image 1 parked on a gravel shore by the forest lake at sunrise, soft golden light" + _NC, "The camera orbits slowly around the SUV as the sun lights the mist", "slow orbit", True, None, "vigo"),
  ("The green SUV from image 1 driving along a gravel forest road, dust glowing in the low sun, tall pines" + _NC, "The camera follows the SUV along the forest road", "drone follow", False, None, "vigo"),
  ("A small tent and a folding chair beside a lake at golden hour, a thin wisp of steam from a camping cup, nobody present", "Steam rises slowly from the cup as the lake shimmers", "locked", False, None, None),
  ("The green SUV from image 1 parked by the lake at dusk, its LED lights on, stars appearing above the forest" + _NC, "The stars appear slowly as the lights glow", "slow push-in", False, None, "vigo")],
 "Dongfeng logo + Vigo from official files", "the SUV and the forest road framed tall", "shot 2 (lakeside orbit)", "steam over the lake")
F["dongfeng_e"] = _f(155, "Dongfeng", "Box · City Play", "bright playful urban cinematography, pastel city, crisp daylight", 
 _car("box", "https://dongfeng.mk/box/", "official studio photo of the lime-green Dongfeng Box electric hatchback"),
 "playful modern pop instrumental, bouncy synth bass, plucks, light percussion, 116 bpm, C major, sunny city fun", [
  ("A colourful pastel city street at morning with clean facades, trees and empty cafés, soft sunlight, nobody present", "Soft sunlight moves slowly along the pastel facades", "slow lateral dolly", False, None, None),
  ("The lime-green hatchback from image 1 parked in a small sunny city square with pastel buildings and trees" + _NC, "The camera orbits slowly around the small car in the morning sun", "slow orbit", True, None, "box"),
  ("The lime-green hatchback from image 1 driving through a narrow colourful city street, sunlight and tree shadows" + _NC, "The camera tracks alongside the car through the street", "tracking", False, None, "box"),
  ("Close-up of a charging cable plugged into the side charging port of the lime-green hatchback from image 1, a soft green light glowing at the port, city street softly blurred behind, shallow depth of field, no text", "The green light pulses gently", "macro locked", False, None, "box"),   # kf_fix7: was a generic white car
  ("The lime-green hatchback from image 1 parked on a rooftop car park at sunset, the city skyline glowing behind" + _NC, "The sunset light fades slowly over the city", "slow pull back", False, None, "box")],
 "Dongfeng logo + Box from official files", "the small car and the square framed tall", "shot 2 (square orbit)", "the green charging light")
F["dongfeng_f"] = _f(156, "Dongfeng", "Mage · Alpine Light", "crisp alpine automotive cinematography, clear air, snow peaks",
 _car("mage", "https://dongfeng.mk/mage/", "official photo of the silver-blue Dongfeng Mage SUV, front three-quarter view, mountains behind"),
 "cinematic modern orchestral, soaring strings, pulsing synths, clean drums, 100 bpm, D major, clear mountain air", [
  ("Snow-capped mountain peaks at sunrise above a deep blue alpine lake, clear sky, nobody present", "The first sunlight slides slowly down the peaks", "slow tilt down", False, None, None),
  ("The silver-blue SUV from image 1 on an empty alpine road beside the blue lake, snow peaks behind, morning sun" + _NC, "The camera orbits slowly around the SUV in the clear light", "slow orbit", True, None, "mage"),
  ("The silver-blue SUV from image 1 driving up a series of mountain hairpin bends, green slopes and peaks" + _NC, "The camera follows the SUV through the hairpins from above", "drone follow", False, None, "mage"),
  ("A high mountain pass road disappearing into soft clouds at midday, bright light, nobody present", "Clouds drift slowly across the pass", "locked wide", False, None, None),
  ("The silver-blue SUV from image 1 parked at the top of the pass at golden hour, peaks glowing pink behind" + _NC, "The pink light fades slowly on the peaks", "slow push-in", False, None, "mage")],
 "Dongfeng logo + Mage from official files", "the SUV and the hairpins framed tall", "shot 2 (alpine orbit)", "light on the peaks")
F["dongfeng_g"] = _f(157, "Dongfeng", "Shine · Coastal Lines", "sleek coastal automotive cinematography, side light, long lines",
 _car("shine", "https://www.dongfeng-pv.com/models/SHINE", "official side-view photo of the black Dongfeng Shine with orange accent lines"),
 "sleek modern electronic, deep pulse, warm keys, steady groove, 100 bpm, F minor, coastal drive", [
  ("A modern coastal highway along cliffs at golden hour, the sea glittering below, nobody on the road", "The camera glides slowly along the coastline", "drone glide", False, None, None),
  ("The black car from image 1 seen in full side view parked on a clean concrete pier at golden hour, the sea behind" + _NC, "Golden light slides slowly along the car's long side line", "slow lateral dolly", True, None, "shine"),
  ("The black car from image 1 driving along the cliff road at golden hour, seen whole from a distance" + _NC, "The camera follows the car along the cliffs from high above", "drone follow", False, None, "shine"),
  ("Waves breaking slowly against dark rocks at sunset, spray glowing in warm light", "The waves roll in slowly and the spray glows", "locked", False, None, None),
  ("The black car from image 1 in full side view at blue hour on the pier, harbour lights behind" + _NC, "The harbour lights come on slowly behind the car", "slow push-in", False, None, "shine")],
 "Dongfeng logo + Shine from official files", "the car and the cliffs framed tall", "shot 2 (the pier side line)", "spray on the rocks")
F["dongfeng_h"] = _f(158, "Dongfeng", "Shine Max · Business Class", "polished urban business cinematography, glass towers, dawn",
 _car("shinemax", "https://www.dongfeng-pv.com/models/SHINE-MAX", "official side-view photo of the grey Dongfeng Shine Max sedan"),
 "elegant corporate cinematic, piano ostinato, strings, soft electronic pulse, 96 bpm, B-flat major, confident morning", [
  ("A modern business district at dawn, glass towers reflecting the pink sky, empty plaza, nobody present", "The camera rises slowly between the glass towers", "drone rise", False, None, None),
  ("The grey sedan from image 1 seen in full side view parked in front of a glass office tower at sunrise, reflections on the paint" + _NC, "Sunrise reflections slide slowly along the sedan", "slow lateral dolly", True, None, "shinemax"),
  ("The grey sedan from image 1 driving across an empty modern bridge at morning, seen whole from a distance" + _NC, "The camera follows the sedan across the bridge", "drone follow", False, None, "shinemax"),
  ("A calm modern office lobby with stone floors and morning light through tall glass, nobody present", "Morning light moves slowly across the stone floor", "slow push-in", False, None, None),
  ("The grey sedan from image 1 in full side view at night by the lit glass tower, city lights reflected" + _NC, "The city lights twinkle in the paint as the camera pulls back", "slow pull back", False, None, "shinemax")],
 "Dongfeng logo + Shine Max from official files", "the sedan and the tower framed tall", "shot 2 (sunrise side line)", "light across the lobby")
F["dongfeng_i"] = _f(159, "Dongfeng", "007 · Electric Silhouette", "minimal futuristic automotive cinematography, salt flat, night light",
 _car("e007", "https://www.dongfeng-pv.com/models/007", "official side-view photo of the silver Dongfeng 007 electric fastback sedan"),
 "futuristic minimal electronic, glassy arpeggios, deep sub bass, clean pulse, 110 bpm, A minor, electric precision", [
  ("A vast white salt flat at dawn, a thin layer of water mirroring the pastel sky, nobody present", "The mirror surface glows as the dawn brightens slowly", "slow glide", False, None, None),
  ("The silver fastback from image 1 seen in full side view on the mirror-like salt flat at dawn, perfect reflection beneath" + _NC, "The camera dollies slowly along the car and its reflection", "slow lateral dolly", True, None, "e007"),
  ("The silver fastback from image 1 driving across the salt flat, seen whole from high above, a thin line of spray behind" + _NC, "The camera follows the car across the white flat", "top-down follow", False, None, "e007"),
  ("A long empty tunnel with lines of cool white light at night, polished floor, nobody present", "The light lines stream slowly past the camera", "slow push-in", False, None, None),
  ("The silver fastback from image 1 in full side view in a dark studio, a single line of light sweeping across its body" + _NC, "A line of light sweeps slowly along the body", "locked", False, None, "e007")],
 "Dongfeng logo + 007 from official files", "the car and its reflection framed tall", "shot 2 (salt-flat mirror)", "the light sweep")
F["dongfeng_j"] = _f(160, "Dongfeng", "008 · Family Horizon", "warm family road-trip cinematography, wide landscapes, golden light",
 _car("e008", "https://www.dongfeng-pv.com/models/008", "official side-view photo of the silver Dongfeng 008 family SUV"),
 "warm uplifting cinematic, piano, strings, gentle drums, hopeful build, 90 bpm, E-flat major, family journey", [
  ("Rolling green hills and a long empty road at early morning, soft mist in the valleys, nobody present", "The camera glides slowly over the hills as the mist lifts", "drone glide", False, None, None),
  ("The silver SUV from image 1 seen in full side view parked by a field of tall grass at golden hour, a picnic blanket beside it" + _NC, "The grass sways gently as the camera dollies slowly past the SUV", "slow lateral dolly", True, None, "e008"),
  ("The silver SUV from image 1 driving along a winding country road through the hills, seen whole from above" + _NC, "The camera follows the SUV along the winding road", "drone follow", False, None, "e008"),
  ("A wooden picnic table under a large oak tree at sunset, warm light through the leaves, nobody present", "Warm light flickers slowly through the leaves", "locked", False, None, None),
  ("The silver SUV from image 1 in full side view parked at dusk under a sky full of stars, warm cabin light glowing" + _NC, "The stars turn slowly above the SUV", "slow push-in", False, None, "e008")],
 "Dongfeng logo + 008 from official files", "the SUV and the hills framed tall", "shot 2 (golden field)", "light under the oak")
F["dongfeng_k"] = _f(161, "Dongfeng", "Voyah Courage · Bold Terrain", "dramatic highland automotive cinematography, volcanic landscapes, storm light",
 _car("courage", "https://dongfeng.mk/voyah/", "official photo of the white Voyah Courage electric SUV in a mountain landscape"),
 "epic modern cinematic, big drums, low brass, pulsing synths, rising, 98 bpm, C minor, bold terrain", [
  ("Aerial view of a dramatic highland plateau with an old volcanic hill, golden grass and storm clouds breaking with sunlight", "Sun rays break slowly through the storm clouds over the plateau", "drone glide", False, None, None),
  ("The white SUV from image 1 standing on golden grass below the volcanic hill, storm light breaking through the clouds" + _NC, "The camera orbits slowly around the SUV as the light breaks through", "slow orbit", True, None, "courage"),
  ("The white SUV from image 1 driving along a gravel track across the plateau, dust trailing in the light" + _NC, "The camera follows the SUV across the plateau", "drone follow", False, None, "courage"),
  ("Golden grass bending in strong wind on a highland slope, dark clouds above, nobody present", "The grass bends in waves as the wind blows", "locked", False, None, None),
  ("The white SUV from image 1 on the plateau at sunset, the volcanic hill glowing red behind it" + _NC, "The red light fades slowly on the hill", "slow push-in", False, None, "courage")],
 "Voyah / Dongfeng logo + Courage from official files", "the SUV and the volcanic hill framed tall", "shot 2 (storm-light orbit)", "wind in the grass")
ORDER9 += ["dongfeng_d", "dongfeng_e", "dongfeng_f", "dongfeng_g", "dongfeng_h", "dongfeng_i", "dongfeng_j", "dongfeng_k"]

# ------------------------------------------------------------------ v11 (owner 6 Dec): 40 pitch pages that were already emailed lost every film in the video QA
# retirement ("a major deviation: generate keyframes and at least 2 videos for them, sector content, usable on the studio site too"). Two non-branded
# films per sector, HiDream-O1 keyframes + full-quality LTX dev (v2 settings). Lessons from the QA: calm spaces and objects carry the films; people only
# as small distant figures; vehicles and machines in plain single-colour paint with blank plates; screens show soft abstract colour only; liquids stay still.
_PL = ", plain smooth single-colour bodywork, a clean smooth front bumper and a smooth closed front panel in body colour"
_Q = ", an unoccupied space, calm and quiet, clean surfaces, plain unmarked signage"
F["sec_furniture_a"] = _f(201, None, "Grain", "warm natural-light interior cinematography, solid wood close-ups", {},
 "warm modern acoustic, soft piano, felt guitar, brushed percussion, 80 bpm, D major, craft and home", [
  ("A sunlit dining room with a long solid oak table and six oak chairs, linen curtains, a ceramic vase with olive branches, soft morning light" + _Q, "Morning sunlight slides slowly across the oak grain as the camera glides along the table", "slow lateral dolly", True, None, None),
  ("Extreme close-up of the flat polished surface of a walnut wood tabletop, flowing grain lines with a satin oil finish, warm side light, rich deep brown tones", "Warm light slides slowly along the grain", "macro glide", False, None, None),
  ("A quiet carpenter's workshop with stacked oak planks, a heavy wooden workbench and curled wood shavings, golden dust floating in sunbeams from a high window" + _Q, "Golden dust drifts through the sunbeams as the camera dollies slowly past the planks", "slow dolly", False, None, None),
  ("Close view of a precise hand-cut dovetail joint on the corner of a solid oak drawer, soft daylight, fine wood texture", "The camera arcs slowly around the joint as the light catches the end grain", "slow macro arc", False, None, None),
  ("A wooden lounge chair with a grey wool throw beside a tall window at golden hour, a pine forest outside", "Golden light warms the wood as the camera pushes in slowly", "slow push-in", False, None, None)],
 "BIG DOGMA · AI STUDIO | MK", "the oak table framed tall", "shot 1 (the dining room)", "the walnut grain")
F["sec_furniture_b"] = _f(202, None, "Soft Light", "architectural living-space cinematography, dawn to night", {},
 "modern lounge, warm Rhodes piano, soft pads, gentle beat, 86 bpm, F major, a calm day at home", [
  ("A spacious modern living room with a large low modular sofa in warm grey boucle fabric, a light oak floor and tall windows over a city at dawn" + _Q, "Dawn light slowly fills the room as the camera glides toward the sofa", "slow dolly-in", True, None, None),
  ("Extreme close-up of warm grey boucle upholstery meeting smooth cognac leather along a precise seam, soft daylight", "Soft light sweeps slowly across the fabric texture", "macro glide", False, None, None),
  ("A bright home office with a white height-adjustable desk, a black ergonomic office chair, a green plant and a wide window with trees outside" + _Q, "Leaf shadows move gently across the desk as the camera slides slowly past", "lateral dolly", False, None, None),
  ("Outdoor lounge sofas and armchairs in white and sand tones on a stone terrace beside a turquoise pool, the sea beyond, afternoon sun" + _Q, "The camera rises slowly above the terrace toward the sea", "drone rise", False, None, None),
  ("The same modern living room with the grey sofa at night, warm floor lamps glowing, city lights twinkling through the tall windows", "The city lights twinkle as the camera pulls back slowly", "slow pull back", False, None, None)],
 "BIG DOGMA · AI STUDIO | MK", "the sofa and the windows framed tall", "shot 1 (dawn living room)", "the terrace by the pool")
F["sec_autodealer_a"] = _f(203, None, "The Showroom", "premium automotive retail cinematography, glass, reflections, blue hour", {},
 "modern cinematic electronic, warm synth bass, steady pulse, confident, 100 bpm, A minor, new car day", [
  ("A modern glass car showroom at blue hour with a polished white floor and three new SUVs in silver, pearl white and deep blue" + _PL + _Q, "The camera glides slowly between the cars as their reflections shimmer on the polished floor", "slow glide", True, None, None),
  ("Close view of the slim LED headlight of a new silver SUV in a dark showroom, glossy paint, soft rim light", "The LED headlight glows on and light slides along the glossy paint", "macro push-in", False, None, None),
  ("A bright clean car service workshop with a silver car raised on a lift, tidy tool walls and a grey epoxy floor" + _Q, "The camera dollies slowly along the service bay", "slow dolly", False, None, None),
  ("Aerial view of a car dealership at sunset, a glowing glass showroom and neat rows of new cars on the forecourt" + _PL, "The camera pulls back and rises slowly over the forecourt", "drone pull back", False, None, None),
  ("A new deep blue SUV driving on an open mountain road at golden hour" + _PL, "The camera tracks alongside the SUV as the golden light flickers through the trees", "tracking", False, None, None)],
 "BIG DOGMA · AI STUDIO | MK", "the showroom and one SUV framed tall", "shot 1 (the showroom)", "the headlight")
F["sec_autodealer_b"] = _f(204, None, "First Drive", "night-to-dawn automotive cinematography, wet reflections, open roads", {},
 "dark modern cinematic, deep pulse, analog synths, rising drums, 104 bpm, E minor, night drive into sunrise", [
  ("A new pearl white SUV on a slowly turning platform in a dark studio, soft rim lights tracing its silhouette, glossy black floor" + _PL, "The platform turns slowly and the rim light slides along the bodywork", "locked", True, None, None),
  ("The interior of a modern car at night, cream leather seats, a wide dashboard display glowing with soft abstract blue gradients, city lights outside", "City lights slide slowly across the leather as the camera drifts forward", "slow drift", False, None, None),
  ("A graphite grey electric sedan driving along a wet tree-lined boulevard at night, soft blurred warm city lights in the background, reflections on the asphalt" + _PL + _Q, "The sedan glides past as the reflections ripple on the wet asphalt", "low tracking", False, None, None),
  ("A pearl white SUV driving along an empty coastal road at sunrise, the sea glittering beside it" + _PL, "The camera follows the SUV along the coast as the sun rises", "drone follow", False, None, None),
  ("A pearl white SUV parked at a lake viewpoint at dusk, mountains beyond, warm light on the paint" + _PL, "The sky slowly deepens as the camera pushes in", "slow push-in", False, None, None)],
 "BIG DOGMA · AI STUDIO | MK", "the turning SUV framed tall", "shot 1 (the studio turn)", "the coastal sunrise")
F["sec_hospital_a"] = _f(205, None, "Care", "calm bright healthcare architecture cinematography, daylight", {},
 "hopeful ambient, soft piano, warm strings, gentle and steady, 76 bpm, C major, calm and trust", [
  ("A bright modern hospital atrium with a white curved reception desk, light wood panels, tall green plants and daylight from a glass roof" + _Q, "Daylight shifts softly as the camera glides slowly through the atrium", "slow glide", True, None, None),
  ("A private patient room with a made white bed, soft blue blanket, a reading lamp and a large window with a garden view, morning light" + _Q, "Morning light grows slowly across the room as the camera pushes in", "slow push-in", False, None, None),
  ("A modern operating theatre with large round surgical lights, a padded operating table and clean steel equipment, cool white light" + _Q, "The surgical lights glow softly as the camera arcs slowly around the table", "slow arc", False, None, None),
  ("A modern MRI scanner in a calm room with light wood walls and a soft sky-light ceiling panel" + _Q, "The camera dollies slowly toward the scanner opening", "slow dolly", False, None, None),
  ("Exterior of a modern hospital with glass and white facades at dusk, warm lit windows, trees along the entrance" + _Q, "The windows glow as the camera rises slowly in front of the building", "drone rise", False, None, None)],
 "BIG DOGMA · AI STUDIO | MK", "the atrium framed tall", "shot 1 (the atrium)", "the patient room")
F["sec_hospital_b"] = _f(206, None, "Precision", "cool precise medical technology cinematography", {},
 "minimal modern electronic, clean pulses, airy pads, precise, 92 bpm, D minor, science and care", [
  ("A modern clinical laboratory with white benches, rows of sample tubes in racks and a large window, cool daylight" + _Q, "The camera glides slowly along the bench past the sample racks", "slow lateral dolly", True, None, None),
  ("Close view of a white robotic surgical arm in a bright operating suite, smooth curves, soft blue accent light" + _Q, "The camera arcs slowly around the robotic arm", "slow macro arc", False, None, None),
  ("Close view of a modern laboratory microscope on a white bench, a glass slide on the stage, soft cool light", "Light glints on the lenses as the camera pushes in slowly", "slow push-in", False, None, None),
  ("A calm recovery room with two made beds, pale green curtains and morning sun through tall windows" + _Q, "Sunlight moves slowly across the floor", "locked", False, None, None),
  ("Aerial view of a modern hospital campus with a rooftop helipad at sunrise, trees and gardens around it" + _Q, "The camera glides slowly over the helipad toward the sunrise", "drone glide", False, None, None)],
 "BIG DOGMA · AI STUDIO | MK", "the laboratory framed tall", "shot 1 (the laboratory)", "the robotic arm")
F["sec_university_a"] = _f(207, None, "Campus", "warm campus cinematography, natural light through the day", {},
 "uplifting modern cinematic, piano, light strings, soft drums, 96 bpm, G major, a new academic year", [
  ("Aerial view of a modern university campus at morning, glass and brick buildings around a green lawn, a few students as small distant figures walking on the paths", "The camera glides slowly over the campus lawn toward the main building", "drone glide", True, None, None),
  ("A grand university library with long wooden reading tables, green reading lamps and tall shelves of books, soft daylight" + _Q, "The camera dollies slowly down the central aisle between the tables", "slow dolly", False, None, None),
  ("A modern tiered lecture hall with wooden seats and a large window wall, morning sunlight streaming in" + _Q, "Sunbeams move slowly across the rows as the camera rises", "slow crane up", False, None, None),
  ("A bright campus cafe and study lounge with colourful armchairs, plants and big windows onto a courtyard" + _Q, "The camera slides slowly past the armchairs toward the courtyard", "lateral dolly", False, None, None),
  ("A university building with a glass facade at golden hour, warm lit windows and trees in autumn colours" + _Q, "The camera pushes in slowly as the windows glow", "slow push-in", False, None, None)],
 "BIG DOGMA · AI STUDIO | MK", "the library framed tall", "shot 1 (the campus)", "the library")
F["sec_university_b"] = _f(208, None, "Lab to Life", "cool modern science and engineering cinematography", {},
 "modern electronic, clean arpeggios, soft beat, curious, 108 bpm, A major, discovery", [
  ("A university robotics lab with a white industrial robot arm on a bench, circuit boards and tools neatly arranged, cool blue light" + _Q, "The robot arm turns slowly as the camera arcs around it", "slow arc", True, None, None),
  ("Close view of a 3D printer building an intricate white lattice model layer by layer, soft studio light", "The print head glides smoothly as the model grows layer by layer", "macro locked", False, None, None),
  ("A chemistry teaching lab with clean glassware, flasks of clear blue liquid on white benches and a large window" + _Q, "Light glints on the still glassware as the camera dollies slowly", "slow dolly", False, None, None),
  ("A computer lab at night with rows of monitors glowing with soft abstract colour gradients, city lights outside" + _Q, "The camera glides slowly between the rows", "slow glide", False, None, None),
  ("A white observatory dome on a university roof at dusk with a telescope pointing at the first stars" + _Q, "The stars brighten slowly as the camera rises", "slow crane up", False, None, None)],
 "BIG DOGMA · AI STUDIO | MK", "the robot arm framed tall", "shot 1 (the robotics lab)", "the observatory")
F["sec_pharma_a"] = _f(209, None, "Formula", "clean precise pharmaceutical production cinematography, cool white light", {},
 "minimal modern ambient, soft pulses, glassy pads, precise, 90 bpm, C minor, purity", [
  ("A modern pharmaceutical clean room with polished stainless steel tanks and white walls, bright even light" + _Q, "The camera glides slowly past the gleaming tanks", "slow glide", True, None, None),
  ("Close view of white round tablets moving in neat rows on a stainless steel conveyor, soft cool light", "The tablets move smoothly along the conveyor", "macro tracking", False, None, None),
  ("Macro of glossy two-tone capsules in white and blue resting in a clear glass dish on a white surface, soft light", "The camera arcs slowly around the dish as light glints on the capsules", "slow macro arc", False, None, None),
  ("A quality-control lab with rows of small clear glass vials in white racks beside a modern analyser, cool light" + _Q, "The camera slides slowly along the racks", "lateral dolly", False, None, None),
  ("Aerial view of a modern white pharmaceutical plant among green fields at sunrise" + _Q, "The camera glides slowly toward the plant as the sun rises", "drone glide", False, None, None)],
 "BIG DOGMA · AI STUDIO | MK", "the steel tanks framed tall", "shot 1 (the clean room)", "the capsules")
F["sec_pharma_b"] = _f(210, None, "From Nature", "warm botanical-to-science cinematography, soft natural light", {},
 "warm organic ambient, acoustic guitar, soft piano, airy, 82 bpm, D major, nature and care", [
  ("A field of white chamomile flowers at sunrise, dew on the petals, soft mist over the hills", "The flowers sway gently as the camera drifts low over the field", "low drift", True, None, None),
  ("Bundles of dried sage, lavender and thyme hanging from wooden beams in a sunlit drying barn", "Sunbeams move slowly across the hanging herbs", "slow dolly", False, None, None),
  ("Amber glass bottles and dark glass jars on a white lab bench beside a glass dish of dried herbs, soft daylight" + _Q, "The camera pushes in slowly as light glints on the glass", "slow push-in", False, None, None),
  ("A modern pharmacy with white shelves of neat plain boxes and a light wood counter, warm daylight" + _Q, "The camera glides slowly along the shelves", "lateral dolly", False, None, None),
  ("Close view of fresh green sage leaves with dew drops, soft morning light, shallow depth of field", "The dew drops glisten as the leaves tremble slightly", "macro locked", False, None, None)],
 "BIG DOGMA · AI STUDIO | MK", "the chamomile field framed tall", "shot 1 (the chamomile field)", "the drying barn")
F["sec_food_a"] = _f(211, None, "The Harvest", "epic wide agricultural cinematography, golden light", {},
 "warm cinematic folk, acoustic guitar, strings, steady drums, 94 bpm, G major, harvest season", [
  ("Aerial view of golden wheat fields at sunset with a green combine harvester working in a long straight line" + _PL + ", soft dust in the golden light", "The camera follows the harvester slowly from above as dust glows in the sunlight", "drone follow", True, None, None),
  ("A field of tall sunflowers facing the morning sun, blue sky, wide low angle", "The sunflowers sway gently as the camera drifts slowly through them", "slow drift", False, None, None),
  ("Tall silver grain silos at a farm complex at golden hour, long shadows on the fields", "The camera rises slowly along the silos", "drone rise", False, None, None),
  ("Close view of ripe golden wheat ears in the evening sun, a soft breeze, shallow depth of field", "The wheat ears sway gently in the breeze", "macro locked", False, None, None),
  ("Aerial view of a patchwork of green, yellow and brown fields along a river valley at dawn, soft mist", "The camera glides slowly over the fields as the mist lifts", "drone glide", False, None, None)],
 "BIG DOGMA · AI STUDIO | MK", "the harvester framed tall", "shot 1 (the harvest)", "the sunflowers")
F["sec_food_b"] = _f(212, None, "Fresh", "clean warm food production cinematography", {},
 "bright modern acoustic, light percussion, ukulele and piano, cheerful, 100 bpm, C major, fresh food", [
  ("A modern food production hall with gleaming stainless steel lines and neat rows of sealed packs on a conveyor, bright clean light" + _Q, "The packs move smoothly along the conveyor as the camera glides past", "slow glide", True, None, None),
  ("Fresh loaves of golden crusty bread on wooden racks in a warm bakery, steam rising softly from the loaves", "Soft steam rises from the bread as the camera dollies slowly", "slow dolly", False, None, None),
  ("Cured hams hanging in neat rows in a wooden drying room, warm amber light" + _Q, "The camera slides slowly along the rows", "lateral dolly", False, None, None),
  ("Sliced cured meats, aged cheese, olives and grapes arranged on a dark wooden board, warm side light", "Warm light moves slowly across the board as the camera arcs", "slow macro arc", False, None, None),
  ("A large modern cold storage warehouse with tall shelves of plain boxed goods, cool blue light" + _Q, "The camera glides slowly down the aisle", "slow glide", False, None, None)],
 "BIG DOGMA · AI STUDIO | MK", "the production line framed tall", "shot 1 (the production hall)", "the bakery")
F["sec_industry_a"] = _f(213, None, "Process", "night industrial cinematography, steel, light and scale", {},
 "dark cinematic electronic, deep pulse, metallic textures, building, 100 bpm, D minor, industry at night", [
  ("A large chemical plant at night with illuminated distillation columns, pipe racks and steel walkways, soft white steam rising into a dark blue sky" + _Q, "Soft steam drifts upward as the camera glides slowly past the lit columns", "slow glide", True, None, None),
  ("Close view of polished steel pipes and valves with bright reflections, soft blue night light", "The camera slides slowly along the pipes", "macro lateral dolly", False, None, None),
  ("A modern plant control room with curved desks and large wall displays glowing with soft abstract colour gradients" + _Q, "The camera pushes in slowly toward the glowing displays", "slow push-in", False, None, None),
  ("White fertilizer granules streaming steadily from a chute onto a moving conveyor belt in a large warehouse, soft light beams", "The granules stream steadily onto the moving belt", "locked", False, None, None),
  ("Aerial view of an industrial port terminal at dusk with storage domes, tanks and a bulk cargo ship at the quay" + _Q, "The camera pulls back slowly to reveal the whole terminal", "drone pull back", False, None, None)],
 "BIG DOGMA · AI STUDIO | MK", "the distillation columns framed tall", "shot 1 (the plant at night)", "the control room")
F["sec_industry_b"] = _f(214, None, "Scale", "daylight industrial cinematography, clean modern factories", {},
 "modern cinematic, pulsing strings, steady drums, confident, 104 bpm, E minor, progress", [
  ("A vast clean factory hall with orange robotic arms along a production line, bright daylight from roof windows" + _Q, "The robotic arms move smoothly as the camera glides along the line", "slow glide", True, None, None),
  ("Close view of a precision steel part being milled on a CNC machine, bright cool light, fine metal texture", "The cutting head glides smoothly along the part", "macro locked", False, None, None),
  ("A modern warehouse with tall racks of neatly wrapped pallets and an automated guided vehicle moving along a marked lane" + _Q, "The vehicle glides smoothly along the lane as the camera follows", "tracking", False, None, None),
  ("A row of large white storage tanks at a modern plant under a clear blue sky, morning sun" + _Q, "The camera rises slowly along the tanks", "drone rise", False, None, None),
  ("Aerial view of a modern industrial park with solar panels on the roofs at sunset" + _Q, "The camera glides slowly over the rooftops toward the sunset", "drone glide", False, None, None)],
 "BIG DOGMA · AI STUDIO | MK", "the robotic line framed tall", "shot 1 (the factory hall)", "the CNC detail")
F["sec_construction_a"] = _f(215, None, "The Road", "epic infrastructure cinematography, aerial, golden light", {},
 "epic modern cinematic, deep drums, strings, steady build, 98 bpm, D minor, building the road ahead", [
  ("Aerial view at sunrise of a new highway under construction through green hills, a yellow asphalt paver laying fresh black asphalt" + _PL, "The camera follows the paver slowly from above as the fresh asphalt shines", "drone follow", True, None, None),
  ("A concrete highway bridge under construction across a valley, two tall cranes and steel formwork, golden morning light" + _Q, "The camera glides slowly past the bridge piers", "drone glide", False, None, None),
  ("A new road tunnel portal in a mountainside at dusk, the tunnel lights glowing in two long lines" + _Q, "The camera pushes in slowly toward the glowing tunnel", "slow push-in", False, None, None),
  ("Close view of freshly laid black asphalt with a crisp white road marking, low warm sun, soft steam rising", "Soft steam rises slowly from the fresh asphalt", "macro low glide", False, None, None),
  ("A finished multi-lane highway winding through mountains at night with long red and white light trails" + _Q, "The light trails stream along the highway as the camera rises", "drone rise", False, None, None)],
 "BIG DOGMA · AI STUDIO | MK", "the bridge and cranes framed tall", "shot 1 (the paver at sunrise)", "the tunnel lights")
F["sec_construction_b"] = _f(216, None, "Skyline", "architectural construction cinematography, dawn to night", {},
 "modern cinematic electronic, warm pads, rising pulse, ambitious, 102 bpm, A minor, a city rising", [
  ("Two tall tower cranes over a residential tower under construction at dawn, the city beyond, soft orange sky" + _Q, "The camera rises slowly past the crane tops toward the dawn", "drone rise", True, None, None),
  ("Close view of a steel and concrete building frame with rebar and formwork, warm morning light, strong geometric lines" + _Q, "Warm light slides slowly across the structure as the camera glides", "slow glide", False, None, None),
  ("Aerial view of a new residential complex with modern white buildings, green courtyards and trees at golden hour" + _Q, "The camera glides slowly over the courtyards", "drone glide", False, None, None),
  ("A finished modern apartment building with balconies and warm lit windows at blue hour" + _Q, "The windows glow as the camera pushes in slowly", "slow push-in", False, None, None),
  ("A city skyline at night with new towers lit, one tower crane silhouetted against the deep blue sky" + _Q, "The camera pulls back slowly over the city lights", "drone pull back", False, None, None)],
 "BIG DOGMA · AI STUDIO | MK", "the tower cranes framed tall", "shot 1 (the cranes at dawn)", "the residential complex")
F["sec_realestate_a"] = _f(217, None, "Home", "warm bright real estate interior cinematography", {},
 "warm modern acoustic, soft piano, light guitar, hopeful, 88 bpm, F major, a new home", [
  ("A bright modern apartment living room with a light sofa, oak floor, plants and a large balcony door onto a city view, morning light" + _Q, "Morning light fills the room as the camera glides slowly toward the balcony", "slow dolly-in", True, None, None),
  ("A modern kitchen with a white stone island, oak cabinets, pendant lights and a bowl of lemons, soft daylight" + _Q, "The camera slides slowly along the island", "lateral dolly", False, None, None),
  ("A calm bedroom with a made white bed, linen curtains and a window onto green treetops, soft morning light" + _Q, "The curtains move gently as the camera pushes in", "slow push-in", False, None, None),
  ("A balcony with two wooden chairs and potted plants overlooking city rooftops at sunset" + _Q, "The camera moves slowly out over the balcony toward the sunset", "slow push-out", False, None, None),
  ("Aerial view of a city at golden hour with residential buildings, parks and a river" + _Q, "The camera glides slowly over the rooftops", "drone glide", False, None, None)],
 "BIG DOGMA · AI STUDIO | MK", "the living room framed tall", "shot 1 (the living room)", "the balcony at sunset")
F["sec_realestate_b"] = _f(218, None, "City Living", "modern residential architecture cinematography, day to night", {},
 "modern lounge electronic, soft beat, warm keys, smooth, 96 bpm, D major, city life", [
  ("A new modern residential building with balconies and planted terraces on a tree-lined street, bright afternoon sun" + _Q, "The camera rises slowly up the facade", "drone rise", True, None, None),
  ("A residential rooftop terrace with lounge chairs, planters and a city view at golden hour" + _Q, "The camera glides slowly across the terrace toward the view", "slow glide", False, None, None),
  ("An elegant apartment building lobby with marble walls, brass details and warm lights" + _Q, "The camera dollies slowly into the lobby", "slow dolly", False, None, None),
  ("Aerial view of a green neighbourhood with modern apartment blocks, a park and a playground at morning" + _Q, "The camera glides slowly over the park", "drone glide", False, None, None),
  ("The same modern residential building at night with warm lit windows and a calm street below" + _Q, "The windows glow as the camera pulls back slowly", "slow pull back", False, None, None)],
 "BIG DOGMA · AI STUDIO | MK", "the facade framed tall", "shot 1 (the facade)", "the rooftop terrace")
F["sec_retail_a"] = _f(219, None, "Open Early", "bright modern retail cinematography, fresh colours", {},
 "bright modern pop instrumental, light beat, plucked synths, cheerful, 112 bpm, C major, a fresh morning store", [
  ("A large modern supermarket at opening time with a wide fresh produce section of colourful fruit and vegetables on wooden stands, bright clean light" + _Q, "The camera glides slowly through the produce section", "slow glide", True, None, None),
  ("Close view of red apples, oranges and green pears stacked neatly on a wooden stand, fine water droplets on the fruit", "The camera slides slowly along the stand as light glints on the fruit", "macro lateral dolly", False, None, None),
  ("A store bakery corner with rows of fresh golden bread and pastries on wooden shelves, warm light" + _Q, "The camera pushes in slowly on the bread", "slow push-in", False, None, None),
  ("Long bright supermarket aisles with neat shelves of colourful plain packages, polished floor" + _Q, "The camera dollies slowly down the aisle", "slow dolly", False, None, None),
  ("Exterior of a modern supermarket at dusk with a glowing glass entrance and a tidy car park" + _Q, "The entrance glows as the camera rises slowly", "drone rise", False, None, None)],
 "BIG DOGMA · AI STUDIO | MK", "the produce section framed tall", "shot 1 (the produce section)", "the fruit")
F["sec_retail_b"] = _f(220, None, "Fresh Every Day", "warm market-fresh food cinematography", {},
 "warm acoustic, guitar and light percussion, friendly, 98 bpm, G major, fresh market", [
  ("A modern fresh food market hall with stalls of vegetables, cheese and flowers, high windows and warm morning light" + _Q, "The camera glides slowly between the stalls", "slow glide", True, None, None),
  ("Close view of fresh green vegetables, lettuce, broccoli and herbs on crushed ice, cool light", "The camera arcs slowly around the display", "slow macro arc", False, None, None),
  ("A cheese counter with whole wheels and wedges of aged cheese on wooden boards, warm light" + _Q, "Warm light moves slowly as the camera slides past", "lateral dolly", False, None, None),
  ("Bunches of colourful tulips and sunflowers in buckets at a flower stand, soft daylight", "The flowers sway slightly as the camera pushes in", "slow push-in", False, None, None),
  ("Aerial view of a large modern logistics centre with rows of white delivery trucks at sunrise" + _PL, "The camera glides slowly over the depot as the sun rises", "drone glide", False, None, None)],
 "BIG DOGMA · AI STUDIO | MK", "the market hall framed tall", "shot 1 (the market hall)", "the vegetables")
F["sec_alpine_a"] = _f(221, None, "Altitude", "crisp alpine winter cinematography, snow light, warm interiors", {},
 "airy modern cinematic, soft piano, chimes, warm strings, 84 bpm, D major, mountain winter", [
  ("Aerial view of a snowy alpine village at sunrise with chalets, a church tower and smoke rising from chimneys, high peaks glowing pink" + _Q, "The camera glides slowly over the village toward the glowing peaks", "drone glide", True, None, None),
  ("A red cable car gondola gliding over snowy pine forest with high peaks behind, clear blue sky", "The gondola glides smoothly along the cable as the camera follows", "tracking", False, None, None),
  ("A luxury chalet living room with a stone fireplace, a crackling fire, wool throws and a large window onto snowy peaks" + _Q, "The fire flickers as the camera pushes in slowly toward the window", "slow push-in", False, None, None),
  ("A heated outdoor spa pool with soft steam rising, snowy mountains around it at dusk, warm lights" + _Q, "Soft steam drifts over the warm water as the camera glides slowly", "slow glide", False, None, None),
  ("Freshly groomed ski slopes at golden hour, long blue shadows across the corduroy snow, a chairlift beyond" + _Q, "The camera glides low over the snow toward the light", "low drone glide", False, None, None)],
 "BIG DOGMA · AI STUDIO | MK", "the village and peaks framed tall", "shot 1 (the village at sunrise)", "the spa pool")
F["sec_alpine_b"] = _f(222, None, "Summer Peaks", "bright alpine summer cinematography, lakes, meadows and passes", {},
 "uplifting cinematic folk, acoustic guitar, strings, light drums, 96 bpm, A major, alpine summer", [
  ("A turquoise alpine lake surrounded by green meadows and high rocky peaks on a clear summer morning" + _Q, "The camera glides slowly over the still lake toward the peaks", "drone glide", True, None, None),
  ("A red mountain train crossing a stone viaduct on a high alpine pass, green slopes and peaks behind" + _PL, "The train glides smoothly across the viaduct as the camera follows", "drone follow", False, None, None),
  ("A golf course in a wide green mountain valley with a winding river, peaks beyond, morning light" + _Q, "The camera glides slowly over the fairways", "drone glide", False, None, None),
  ("Wildflowers in an alpine meadow with a wooden hut and peaks behind, soft afternoon light", "The flowers sway gently in the breeze as the camera drifts low", "low drift", False, None, None),
  ("An alpine village with chalets and warm lit windows at blue hour in summer, peaks fading into the night sky" + _Q, "The windows glow as the camera pulls back slowly", "slow pull back", False, None, None)],
 "BIG DOGMA · AI STUDIO | MK", "the lake and peaks framed tall", "shot 1 (the alpine lake)", "the mountain train")
for _k in ("furniture", "autodealer", "hospital", "university", "pharma", "food", "industry", "construction", "realestate", "retail", "alpine"):
    F[f"sec_{_k}_b"]["asps"] = ("h",)   # owner 6 Dec, lean plan: 9:16 only for the first film of each sector
ORDER11 = ["sec_furniture_a", "sec_furniture_b", "sec_autodealer_a", "sec_autodealer_b", "sec_hospital_a", "sec_hospital_b", "sec_university_a",
           "sec_university_b", "sec_pharma_a", "sec_pharma_b", "sec_food_a", "sec_food_b", "sec_industry_a", "sec_industry_b", "sec_construction_a",
           "sec_construction_b", "sec_realestate_a", "sec_realestate_b", "sec_retail_a", "sec_retail_b", "sec_alpine_a", "sec_alpine_b"]
ORDER = ["riviera", "smokva", "dyness", "clonakilty", "eldrive", "swissarabian", "shipbottle", "quick"]
def build(fid):
    f = F[fid]; D = os.path.join(HERE, "films", fid); os.makedirs(os.path.join(D, "keyframes"), exist_ok=True)
    jobs, kfs = [], []
    for i, (kf, mo, cam, dev, endkf, ref) in enumerate(f["shots"], 1):
        rs, re_ = (None, ref[4:]) if ref and ref.startswith("end:") else (ref, None)
        for asp in f.get("asps", ("h", "v")):
            w, h = SIZE[asp]; sid = f"{fid}_s{i}_{asp}"
            vert = (" Tall portrait framing, subject centred." if asp == "v" else " Wide landscape framing.") if fid in ORDER11 else (" Vertical 9:16 composition, subject centred." if asp == "v" else " Wide 16:9 composition.")   # v11: O1 drew the "16:9" words as signs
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
         f"Clips: {len(jobs)} ({nd} dev, {ns} distilled) = 5 shots × " + (" + ".join({"h": "16:9", "v": "9:16"}[x] for x in f.get("asps", ("h", "v")))) + "; dev hero shots have 2 candidates in 16:9, every 9:16 clip is distilled.",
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
