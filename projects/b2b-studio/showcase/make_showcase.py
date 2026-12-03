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
