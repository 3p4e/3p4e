# Showcase concept book: 31 lead films + 5 non-branded showcases (owner 1 Dec 2026)

Owner direction: the films for the new leads must show off what our AI can do. They are striking animations that make the product the star, not ordinary "AI-era commercials" of people in front of buildings. Each film is built on LTX-2.5, using dev or distilled per shot. Leads come from `LEADS_2026-12-01_europe.md` and `LEADS_2026-12-01_world.md`; the brand facts used below are only those in the lead lists.

## Showcase creative rules (binding for every film in this book)
1. **Hook in second one:** open on an impossible camera move, a jump in scale, or a material changing into another. Never open on a logo, an establishing shot of a building, or a person looking at the camera.
2. **The product or the core idea is the hero.** The battery is a city, the policy is a shield, the yacht is drawn out of water. People appear only small, stylised or seen from behind, never as the subject. No crowds.
3. **One continuous journey.** Each film is one transformation or one unbroken camera path, made of 5 s clips that hand over on matched frames. The last frame of clip n is the keyframe of clip n+1, using the same composition, light and colour. Never a montage of unrelated stock-looking shots.
4. **One visual language per brand, never reused.** Every film in this book has its own look: felt, origami, gouache poster, blueprint, liquid glass and so on. The film's palette comes from the brand's colours.
5. **Play to LTX's strengths:** orbits, FPV dives, dolly zooms, push-ins; fluids, particles, smoke, light; morphs between materials; macro; stylised animation; generated ambient sound.
   - **Stay away from the weak spots found in the slop audit:** close-up hands, generated readable text or numbers, faces appearing in objects, crowds, fast violent physics. Keep the motion moderate and get the energy from the camera and the edit.
6. **Real products are never invented.**
   - Every product shot starts from a keyframe built from the official product photo with Qwen-Image-Edit 2509. Check the keyframe before animating it.
   - Logos, claims, names and numbers are added in post from official files.
   - No product features or claims beyond the brand's own public facts. Pharma and clinic films make no medical or efficacy claims.
7. **Pick the model per shot:**
   - LTX-2.5 **dev** for hero transformation shots, the 1–2 shots per film that carry the wow.
   - **Distilled** for the other clips, spin-offs, bumpers and native 9:16 versions.
   - Compose every keyframe for both crops: subject in the central third, with headroom.
8. **Format:**
   - The film is 20–30 s, built from 4–6 clips of 5 s.
   - Add a 6–10 s spin-off and a 6 s bumper.
   - Sound is generated ambient and foley plus our own ACE-Step (MIT) music bed.
   - Voice-over is optional, one line at most, and the client supplies or approves the claim.
9. **Brand rules:**
   - A small AI-made note in a corner from frame 1.
   - Our studio line "BIG DOGMA · AI STUDIO | MK" (no city) appears only on our end card.
   - Uncommissioned films end with "Concept film · not commissioned by <brand>" and live only on that brand's private page.
10. **Review before anything ships:** keyframe sheet, then a 5-frame strip per clip, then the full film. Reject any shot with a morph, ghost or extra limb, a vanishing object, or text-like scribbles. Keep a shot only when it is clearly good.

## Which model when (LTX-2.5 on one 96 GB card)
| | Distilled | Dev (non-distilled) |
|---|---|---|
| Speed per 5 s clip, two-stage at 1280×704 | ~40–45 s (measured 1 Dec on an RTX PRO 6000) | ~2–3× longer, ~1.5–2.5 min (more steps, CFG) |
| Quality | Good. Fine detail can be softer, and complex morphs drift sooner. | Best detail and prompt adherence, steadier material morphs and fluids |
| Use for | Most clips, all spin-offs and bumpers, native 9:16, rerun candidates, IC-LoRA motion transfer (distilled-only pipeline) | The 1–2 hero transformation shots per film, macro fluids and particles, the first and last frames that sell the idea |
| Budget rule | Default | ≤ 1/3 of the clips per film; 2 candidates per hero shot, keep the best |

---

## A. Europe, Türkiye, Caucasus (14)

### E1 · ASA Central Osiguranje (BiH, insurance; renewed national-team sponsorship)
**"The Stitched Shield"** · stop-motion felt · dev 1 / distilled 4
- **Hook:** a felt football spins in macro, and its stitched panels peel open like petals.
- **Concept:** the panels of a football become a felt shield that wraps around a little felt country of homes, cars and roads. Protection is shown as a craft made with care, stitch by stitch, and the football links it to the sponsorship without needing players or crowds.
- **Shots:**
  1. Macro felt football on green felt grass, warm light → the ball turns slowly and its panels lift open like petals · slow push-in · dev
  2. The panels float upward over a felt village (houses, a small red car, a river of blue yarn) → the panels drift into a dome above the village · rising crane · distilled
  3. Felt rain clouds roll in, grey wool → yarn rain falls onto the dome and runs off the sides while the village stays dry and warm · slow orbit · distilled
  4. Sun comes out and the felt clouds part → the dome glows softly and the panels settle into a shield shape · pull-back · distilled
  5. The shield shrinks into the centre of a felt football resting on the grass · locked frame for logo · distilled
- **End:** the ASA logo (official file) is placed on the grass beside the ball.
- **9:16:** the village is built tall, with the dome above it.
- **Spin-off:** 8 s of yarn rain sliding off the dome.
- **Bumper:** the ball's panels open, then close.
- **Risks:** felt textures can smear in fast moves, so keep the camera slow. Text on the ball stays plain; the logo is added in post.

### E2 · LIGA Insurance (Armenia; brand refresh May 2026, member of GRAWE Group)
**"Unfold"** · origami / paper craft · dev 2 / distilled 3
- **Hook:** a single white sheet of paper folds by itself into a house in one second.
- **Concept:** one sheet of paper refolds into every part of life a policy covers: a house, a car, a mountain road, a family silhouette from behind, and finally a shield. It shows LIGA's new identity as one company that protects many forms of life, made from a single clean sheet. The refresh gets a clean, modern look.
- **Shots:**
  1. A white paper sheet on a pale stone table, soft daylight → the paper folds itself into a small house · top-down to 3/4 · dev
  2. The house unfolds and refolds into a small car on a paper road → the car rolls along the folded road · tracking · distilled
  3. The road rises into folded paper mountains with a winding road (Armenian-highland feel) → camera glides over the paper peaks · FPV glide · dev
  4. A pair of paper figures seen from behind walks along a ridge → their paper shadows lengthen in the evening light · slow orbit · distilled
  5. Everything folds back into one sheet, which creases into a shield shape in LIGA's brand colours (paper tinted) → it holds still · locked · distilled
- **End:** the LIGA logo and "Member of GRAWE Group" (official artwork) in post.
- **9:16:** the mountains are composed tall.
- **Spin-off:** the house folding into the car (8 s).
- **Bumper:** sheet to shield.
- **Risks:** folds may tear or jump. Keep each clip to one fold; use dev for the two refold shots and generate 2 candidates of each.

### E3 · ARDI Insurance (Georgia; compulsory visitor insurance from 1 Jan 2026, "Welcomer")
**"Stamp of Welcome"** · vintage travel-poster gouache (2D) · dev 1 / distilled 4
- **Hook:** a passport stamp hits the page and the ink spreads into a full mountain landscape.
- **Concept:** a visitor's entry stamp blooms into Georgia's landscapes in mid-century poster style, with a small umbrella-wing escort following a back-view traveller through each scene. The point is that a welcome comes with cover. It turns a compulsory product into a warm greeting that the many languages of tourists can read without text.
- **Shots:**
  1. A cream page with a round stamp landing in red ink → the ink spreads outward and blooms into gouache mountains and a sunrise · push-in · dev
  2. Poster-style Caucasus peaks with a tiny traveller and a rolling suitcase seen from behind → a small red umbrella floats above the traveller · side-scroll parallax · distilled
  3. An old town in a river gorge (painted, flat colours) → the traveller crosses a bridge and the umbrella opens a little wider as clouds pass · parallax · distilled
  4. A vineyard valley at golden hour → the umbrella glides like a kite above the traveller · slow pan · distilled
  5. The scene folds back into the stamp on the page, now holding the whole landscape · locked · distilled
- **End:** the ARDI logo and "Welcomer" name (official) in post.
- **9:16:** the peaks are vertical poster panels.
- **Spin-off:** the stamp-to-landscape bloom.
- **Bumper:** a stamp that opens into an umbrella.
- **Risks:** 2D styles flicker. Use the same style reference keyframe for every clip and keep the camera moves to parallax.

### E4 · Genius Automotive Europe (Omoda & Jaecoo importer HU/RO/BG; new models 2026)
**"Lines to Light"** · blueprint to photoreal chrome · dev 2 / distilled 3
- **Hook:** white blueprint lines draw the outline of a car on navy paper, then light floods into the lines.
- **Concept:** the car is born from its own drawing: blueprint lines fill with material, glass and light, and the finished SUV drives off the paper onto a road that runs through three country maps drawn in the same line style (HU/RO/BG, outlines only, no lettering). It sells newness and the three-market launch in one move.
- **Shots:**
  1. A navy blueprint sheet with clean white line drawings of the car (traced from the official side view) → the lines glow and the body fills with paint and glass, left to right · slow dolly · dev
  2. The finished car (official photo keyframe) on the blueprint, which is now a glossy floor → camera orbits the car as the reflections settle · orbit · dev
  3. The car rolls forward off the sheet onto a road drawn in white lines → the road becomes real asphalt under the wheels · tracking · distilled
  4. A high view of the road tracing three country outlines as glowing lines → the car's lights travel along it · drone rise · distilled
  5. The car parks on a blueprint floor at dusk and its headlights glow · locked hero · distilled
- **End:** the brand logos (official) and the dealer line in post.
- **9:16:** the orbit is framed tall at a 3/4 front view.
- **Spin-off:** blueprint to car (8 s, per model).
- **Bumper:** the headlights light up the lines.
- **Risks:**
  - The car's design must match the official photo. The keyframe comes from the photo, so check the grille and lights frame by frame and reject any shot where they drift.
  - Generated badges never appear; plates and badges stay blank and are replaced in post.

### E5 · Terme Olimia (Slovenia; new Family Hotel Vilinia, 60th anniversary)
**"Inside a Drop"** · liquid-glass macro · dev 2 / distilled 3
- **Hook:** macro of a single warm water droplet; the camera flies straight into it.
- **Concept:** inside a thermal water droplet sits the whole resort in miniature (pools, green hills, the new family hotel), refracted and glowing. The film moves from droplet to droplet like a string of pearls, each one a different experience. It's a memorable image for a water-based brand.
- **Shots:**
  1. Macro of a steaming water droplet on a smooth stone, green hills reflected in it → camera pushes into the droplet · push-in · dev
  2. Inside: a miniature thermal pool landscape refracted through curved water, soft steam → camera glides over the pools · glide · distilled
  3. A second droplet in view holds the new family hotel among forest (built from official photos) → camera passes through its surface · fly-through · dev
  4. Evening: the droplets hang like lanterns over the valley, glowing warm → slow orbit · distilled
  5. All droplets merge into one calm pool surface that ripples once · locked · distilled
- **End:** the Terme Olimia logo and the 60th anniversary artwork (official) in post.
- **9:16:** droplets stacked vertically.
- **Spin-off:** the push into the drop.
- **Bumper:** a ripple that reveals the logo.
- **Risks:** refraction can turn the buildings to mush, so keep the in-drop scenes simple and rely on the official photo keyframe for the hotel.

### E6 · Smokva Bay (Montenegro; Nammos partnership, branded residences, opening 2029)
**"The Fig Opens"** · macro nature · dev 2 / distilled 3
- **Hook:** a ripe fig ("smokva") splits open in macro, and its seeds glitter like a coastline at night.
- **Concept:** the name becomes the film: the inside of a fig opens into the bay, its seeds turn into the lights of villas along the shore, and the purple skin becomes the sunset sky. It's an off-plan project with nothing built yet, so a metaphor sells the place better than a fake render of buildings.
- **Shots:**
  1. Macro of a dark purple fig on a sun-warmed stone wall → the fig slowly splits open, revealing glowing pink flesh and seeds · push-in · dev
  2. The fig's interior morphs into a small bay with pink water and green hills, the seeds becoming warm lights along the shore · morph and crane · dev
  3. Golden-hour Adriatic bay, a hillside of olive and fig trees, calm sea → drone glide along the shore · glide · distilled
  4. A beach-club deck with white parasols at sunset, empty and calm → slow dolly · distilled
  5. Night: the shore lights twinkle like fig seeds, a purple sky · locked · distilled
- **End:** the Smokva Bay and Nammos logos (official) and a line naming the opening (client-approved) in post.
- **9:16:** a tall fig, then a tall bay.
- **Spin-off:** fig to bay (8 s).
- **Bumper:** the fig opens and the logo appears.
- **Risks:**
  - The fig-to-bay morph is the riskiest shot. Use dev, 2 candidates, and a strong last-frame keyframe.
  - Show no buildings that pose as the project; only landscape and a generic deck.

### E7 · Quick Sigorta (Türkiye; car insurance for older cars, listed Aug 2026)
**"Old Toy, New Shine"** · vintage tin-toy cars · dev 1 / distilled 4
- **Hook:** a wind-up key turns on a tin toy car, and the car rolls into frame trailing sparkles.
- **Concept:** a much-loved old tin toy car drives through a tin-toy city, gets bumped by a toy truck, and is instantly made shiny again by a ring of light. Older cars are worth protecting. Tin toys are charming, unmistakable and easy for the model to keep consistent.
- **Shots:**
  1. Macro of a wind-up key on a red tin toy car with slightly worn paint, on a wooden floor → the key turns and the car rolls forward · low tracking · dev
  2. A tin-toy street with tin buildings and tin trees, warm lamp light → the car drives past at a toy-scale camera height · tracking · distilled
  3. A toy truck taps the car's fender at a crossing, a small dent → gentle bounce and a soft ring of light circling the car · slow orbit · distilled
  4. The ring passes over the car and the dent smooths out, the paint shining → the car rolls on · tracking · distilled
  5. The car parks under a tin streetlamp, polished, and the key stops turning · locked · distilled
- **End:** the Quick Sigorta and KASKONOMİQ logos (official) in post.
- **9:16:** a toy street with tall buildings.
- **Spin-off:** the dent that heals.
- **Bumper:** the wind-up key.
- **Risks:** the collision must stay gentle, which also avoids messy physics. Keep wheels and the key big in frame.

### E8 · Eldrive (Bulgaria/Romania; largest public network, expansion to 2028)
**"Rivers of Light"** · long-exposure light painting · dev 1 / distilled 4
- **Hook:** at night a single spark leaves a charger and draws a river of light across the landscape.
- **Concept:** charging is shown as light that flows. Each charging point sends out a luminous stream that joins the others into a glowing network across mountains, coast and cities: the network as a living thing. Long-exposure light painting is spectacular and very achievable with particles and light.
- **Shots:**
  1. Night car park, a charger with its status light (official product photo keyframe) → a bright spark rises from it and draws a curving line of light · rising · dev
  2. Mountain road at night → the light ribbon follows the road around the curves, painting long trails · FPV · distilled
  3. Black Sea coast at blue hour → several light streams from different directions meet along the shore · drone pull-back · distilled
  4. High above the region (outline of terrain, no lettering) → glowing streams link dots of light into a network · slow rise · distilled
  5. Back at the charger, an electric car connected, the light calming into a steady glow · locked · distilled
- **End:** the Eldrive logo (official) in post.
- **9:16:** the mountain road framed vertically.
- **Spin-off:** the spark that draws the road.
- **Bumper:** a network of dots lighting up.
- **Risks:** the charger design comes from the official photo. Light trails are reliable; show no readable screens.

### E9 · JGL (Croatia; pharma/OTC, 27 new products in H1 2026)
**"The Glass Orchestra"** · scientific glass and molecule macro · dev 2 / distilled 3
- **Hook:** a single drop falls into a glass flask and a crown of droplets freezes into crystal.
- **Concept:** a lab drawn as an orchestra of light: glassware glows in turn as a drop of liquid travels through it, its path turning into slow molecular shapes and then into small coloured boxes lining up on a shelf. It shows care and volume without health claims, people or packaging text.
- **Shots:**
  1. Macro: a single clear drop falls into a glass flask, a crown splash slowing into a crystal shape · locked macro · dev
  2. A row of glass vessels on a white bench, each one lighting up softly as the liquid passes through a glass coil · slow dolly · distilled
  3. The light inside the coil becomes floating molecular spheres and links in soft blue and white → camera drifts through them · drift · dev
  4. The spheres settle into rows that turn into simple coloured blank boxes on a white shelf (brand colours) → slow lateral dolly · distilled
  5. A clean white lab at dawn, the glassware glowing · locked · distilled
- **End:** the JGL logo (official) in post. No product names or claims; any claim line only from client-approved copy.
- **9:16:** the coil and boxes stacked.
- **Spin-off:** the drop crown.
- **Bumper:** a flask glowing in brand colour.
- **Risks:** pharma rules: make no health or efficacy claims and show no generated packaging text. Glass refraction is reliable at a slow pace.

### E10 · Impact Developer & Contractor (Romania; Aria Verdi, 865 apartments)
**"The Model Wakes Up"** · tilt-shift miniature · dev 1 / distilled 4
- **Hook:** a hand-built architectural model sits in a dark room; one tiny window lights up, then the whole model wakes.
- **Concept:** the architect's model comes alive in tilt-shift: tiny trees sway, small trams pass, lights come on floor by floor, and the camera dives from the model into the real-scale street. It makes an off-plan project feel alive without pretending the building is finished.
- **Shots:**
  1. A white architectural model of an apartment district on a dark table, one warm window lit → the windows light up floor by floor · slow push · dev
  2. Tilt-shift top view of the model: tiny trees sway, a small tram glides past, soft daylight comes up · slow pan · distilled
  3. Camera descends into the model's central green courtyard → the scale becomes life-size, with trees and benches in morning light · descend · distilled
  4. Real-scale courtyard with plants and a play area, empty and calm, birds crossing · glide · distilled
  5. Pull back up and out until it is a model again, all windows lit at dusk · pull-out · distilled
- **End:** the Impact and Aria Verdi logos (official) in post.
- **9:16:** a tower slice of the model.
- **Spin-off:** windows lighting floor by floor.
- **Bumper:** the model wakes.
- **Risks:** the descent from model to life size needs matching keyframes. The model is built from the official masterplan render; no invented façades.

### E11 · Zan Mitrev Clinic (North Macedonia; private hospital group, accredited obesity centre)
**"One Line"** · single continuous ink line · dev 1 / distilled 4
- **Hook:** one unbroken ink line draws a heartbeat, which turns into a hill path.
- **Concept:** a single living line of ink draws a care journey: a heartbeat becomes a walking path, a mother and baby silhouette, a sunrise, and the clinic's own building outline. It's gentle, human and abstract, which suits healthcare, where real people and claims are risky.
- **Shots:**
  1. White paper, one black ink line drawing a heartbeat from left to right → the peak continues into a gentle hill · tracking with the line · dev
  2. The line draws a path climbing the hill with a small walking figure from behind → the figure walks · pan · distilled
  3. The line curls into a mother holding a baby (simple contour, faces as plain curves) → soft watercolour wash fills the shape · locked · distilled
  4. The line draws a sunrise over the hill, a wash of warm yellow → slow push · distilled
  5. The line draws the clinic building's outline (traced from an official photo) and ends · locked · distilled
- **End:** the ZMC logo (official) in post. No medical claims.
- **9:16:** the line runs top to bottom.
- **Spin-off:** heartbeat to hill.
- **Bumper:** the line ends in the logo position.
- **Risks:** faces must stay contour-only to avoid uncanny details. One-line style can wobble, so use a style reference keyframe each clip.

### E12 · Big Bang–Gigatron (Serbia/Slovenia; merger Nov 2026, 90+ stores)
**"Two Galaxies"** · cosmic particles · dev 2 / distilled 3
- **Hook:** a literal big bang: a point of light bursts into a galaxy made of tiny gadgets.
- **Concept:** two galaxies made of headphones, phones, consoles, kettles and TVs orbit each other and merge into one bigger, brighter galaxy, then the camera flies down into a store-shaped constellation. The merger told as cosmic spectacle, and very visual for electronics retail.
- **Shots:**
  1. Black space, a single point of white light → it bursts into a spiral of glittering particles that resolve into small gadgets · pull-back · dev
  2. Two spiral galaxies of gadgets in different brand colours approaching each other → slow orbit · distilled
  3. The galaxies merge into one brighter spiral, gadgets swirling in · slow orbit · dev
  4. Camera dives into the merged galaxy along a stream of products, each one catching light · FPV · distilled
  5. The stream settles into the silhouette of a shop front made of stars · locked · distilled
- **End:** both logos, then the combined brand line (official, client-approved) in post.
- **9:16:** a vertical spiral.
- **Spin-off:** the gadget big bang.
- **Bumper:** two galaxies meeting.
- **Risks:** small gadgets can morph. Keep them tiny and sparkly in galaxy shots; bigger products only in clip 4, from official product photos.

### E13 · Domes Resorts (Greece; Casa Collective, three Greek openings for 2027)
**"Shaped by Hand"** · white clay sculpture (claymation) · dev 1 / distilled 4
- **Hook:** a lump of white clay on a potter's wheel rises into a domed Cycladic building.
- **Concept:** the island is sculpted from white clay on a turning wheel: domes, terraces, pools pressed in with blue glaze, the sea poured in at the end. It speaks to crafted luxury and new openings, and stands apart from drone footage of the Aegean.
- **Shots:**
  1. White clay on a turning potter's wheel, soft daylight → the clay rises into a rounded white dome · locked macro · dev
  2. More shapes rise around it: terraces, arches, little stairs, all white clay · slow orbit · distilled
  3. Blue glaze flows into carved pools and the sea around the clay island · top-down · distilled
  4. A small clay boat floats past the clay coast, warm sunset light on white surfaces · slow pan · distilled
  5. The whole island on the turning wheel at golden hour · locked · distilled
- **End:** the Domes logo (official) in post.
- **9:16:** the dome rising tall.
- **Spin-off:** the clay dome rising.
- **Bumper:** the glaze filling a pool.
- **Risks:** show no hands shaping the clay; the clay moves on its own. Use a single matte clay material reference.

### E14 · University of Donja Gorica (Montenegro; enrolment twice a year)
**"The Book That Builds a Campus"** · pop-up book · dev 1 / distilled 4
- **Hook:** a closed book on a desk springs open and a whole campus pops up in paper layers.
- **Concept:** each page turn pops up a different field: a film camera, a design studio, a hotel kitchen (Vatel), a mountain-and-sea backdrop of Montenegro. Studying is shown as a book that builds your future. Its playful paper engineering is unlike typical university ads.
- **Shots:**
  1. A closed hardback book on a wooden desk, warm light → the book opens and a paper campus pops up · locked · dev
  2. A page turns: a paper film camera and a small paper film set unfold · push · distilled
  3. A page turns: a paper design studio with drawing boards and lamps · push · distilled
  4. A page turns: a paper hotel terrace with mountains and sea behind in layered paper · push · distilled
  5. The book closes gently and the spine glows · locked · distilled
- **End:** the UDG logo and enrolment dates (client-approved) in post.
- **9:16:** the book seen from above.
- **Spin-off:** pop-up campus.
- **Bumper:** the book opens.
- **Risks:** page turns can glitch, so keep the turn off-screen between clips and cut on the open spread. Students appear only as tiny paper figures.

---

## B. Gulf / Middle East, Western Europe, Asia-Pacific (17)

### W1 · Dyness (China; home and C&I battery storage; launches across Europe, Africa, LatAm)
**"The City Inside the Battery"** · glowing circuit-city at night · dev 2 / distilled 3
- **Hook:** a macro dive into the vents of a home battery opens onto a whole glowing city.
- **Concept:** the battery is a living city: streets of light are energy flowing, buildings fill and glow as they store sunlight, and at night the city releases its light to the homes outside. It explains storage with no jargon and makes the product the star of every market version.
- **Shots:**
  1. A sleek battery unit on a sunny garage wall (official product photo keyframe) → camera pushes into a seam or vent · push-in · dev
  2. Inside: a miniature night city of glowing blocks and light-streets → camera glides along a main avenue · FPV · distilled
  3. Sunlight pours in from above like golden rain and the buildings fill with light, floor by floor · rise · dev
  4. Night falls outside, and streams of light flow out of the city toward a row of houses · pull-back · distilled
  5. The battery on the wall at night with a warm house behind it · locked · distilled
- **End:** the Dyness logo (official) in post, plus multi-language market lines.
- **9:16:** a vertical tower stack inside.
- **Spin-off:** the sunlight pouring in.
- **Bumper:** the push into the vent.
- **Risks:** the product exterior must match the photo. The inner city is stylised, so it's safe.

### W2 · Samana Developers (UAE; COLLECTA premium brand, World Islands floating villas)
**"Islands of Sand"** · sand art · dev 2 / distilled 3
- **Hook:** sand pours from above and draws a perfect island outline on a light table.
- **Concept:** in the style of sand-art animation, golden sand sculpts islands, then villas that float on water. The sand turns into sea and the camera lifts to reveal the real island shape. Dubai sand turns into luxury, a strong fit for a new premium brand.
- **Shots:**
  1. A backlit sand-art table, golden grains pouring and drawing an island coastline · top-down · dev
  2. Sand ripples into small villa silhouettes and palm shapes, lit warm · top-down drift · distilled
  3. Water flows in around the sand shapes, turning them into turquoise sea and real islands · morph and rise · dev
  4. Aerial over calm turquoise water with an island and floating villa platforms at sunset · drone glide · distilled
  5. Sunset glow on the water, a smooth surface · locked · distilled
- **End:** the SAMANA COLLECTA logo (official) in post.
- **9:16:** a tall coastline.
- **Spin-off:** sand into sea.
- **Bumper:** sand drawing the island.
- **Risks:** real villa architecture only from official renders. The sand-to-sea morph needs dev and 2 candidates.

### W3 · Riviera (Australia; luxury motor yachts; premieres through 2026)
**"Drawn by Water"** · water sculpture (fluid) · dev 2 / distilled 3
- **Hook:** the ocean surface rises into a perfect hull made of clear water.
- **Concept:** a wave sculpts the yacht out of water. The liquid hull turns into white gelcoat, glass and teak, and the finished yacht slides off across a calm bay. It shows craftsmanship and the sea as the brand's material, which suits boat-show screens.
- **Shots:**
  1. A calm turquoise sea at dawn → the water surface rises and shapes the hull of a yacht made of clear water · slow orbit · dev
  2. The water hull turns into a white hull and dark glass, bottom to top (official model photo keyframe) · locked orbit · dev
  3. The finished yacht glides forward, its wake curling silver · tracking alongside · distilled
  4. Drone pull-up over a quiet bay, the yacht small on deep blue · rise · distilled
  5. Dusk, the yacht at anchor with its deck lights on · locked · distilled
- **End:** the Riviera logo and the model name (official) in post.
- **9:16:** bow-on, vertical.
- **Spin-off:** the water hull rising.
- **Bumper:** the wake curling into the logo position.
- **Risks:** the hull shape must match the model, so build the keyframe from the official photo and reject drift. Water simulation is an LTX strength.

### W4 · NIU Technologies (China; e-scooters; FQiX 500 flagship, EU launch Q1 2027)
**"Voxel Commute"** · voxel city with a photoreal hero · dev 1 / distilled 4
- **Hook:** a city made of cubes assembles itself around a real, photoreal scooter.
- **Concept:** a toy-like voxel city builds itself block by block as the scooter rides through it. The real product is the only realistic element, so it pops. It shows urban freedom without people's faces, playful and modern.
- **Shots:**
  1. The scooter (official photo keyframe) on an empty white floor → coloured cubes rain down and stack into streets around it · slow orbit · dev
  2. The scooter glides along a voxel boulevard, with cube trees and cube buildings rising as it passes · tracking · distilled
  3. A voxel bridge forms just ahead of the front wheel as it crosses · tracking low · distilled
  4. Sunset: the voxel city glows orange, and the scooter lights trace through it · drone · distilled
  5. The scooter parks and the cubes settle · locked · distilled
- **End:** the NIU logo and the model name (official) in post.
- **9:16:** low front view, buildings rising tall.
- **Spin-off:** the bridge assembling.
- **Bumper:** cubes raining.
- **Risks:** any rider is shown only as a back-view stylised figure. Keep the scooter design locked to the photo.

### W5 · UWANT (China; smart cleaning appliances; European launch at IFA)
**"Weather in the Carpet"** · macro micro-world · dev 2 / distilled 3
- **Hook:** at carpet level, dust motes swirl like a snowstorm across a forest of fibres.
- **Concept:** the camera shrinks into a tiny world inside the carpet, where dust storms and spill floods are the weather. The cleaner arrives like the sun breaking through, clearing the sky and leaving the fibre forest bright. A fun, memorable way to show a cleaning product without any person.
- **Shots:**
  1. Macro inside carpet fibres like tall grass, dust motes swirling in dim light → slow drift · dev
  2. A small spill flows between the fibres like a river · low tracking · distilled
  3. The cleaner's edge glides in from the horizon like a sunrise (official photo keyframe) → light washes over · rise · dev
  4. The fibres stand up clean and bright, a gentle breeze · slow pan · distilled
  5. Pull out to a real living room floor, the cleaner parked in its dock · pull-back · distilled
- **End:** the UWANT logo and the product name (official) in post.
- **9:16:** tall fibres.
- **Spin-off:** the dust storm.
- **Bumper:** sunrise over the carpet.
- **Risks:** make no performance claims. Show no small text on the product beyond the official keyframe.

### W6 · Al Mouj Muscat (Oman; Azura Beach Residences III & IV, final phases)
**"The Pattern Opens"** · geometric kaleidoscope (Omani lattice) · dev 1 / distilled 4
- **Hook:** a carved lattice window rotates and its geometric pattern blooms into a kaleidoscope of sea and sky.
- **Concept:** traditional geometric lattice patterns unfold like a kaleidoscope, each fold revealing part of the waterfront life (marina, beach, pools, sunset). It's a cultural visual language that feels premium and local, and suits international buyers.
- **Shots:**
  1. A carved white lattice screen in warm light → the pattern rotates and opens like a kaleidoscope, showing blue sea in the gaps · locked · dev
  2. Kaleidoscope segments of the marina with white yachts mirrored in geometry → slow rotation · distilled
  3. The pattern dissolves into a calm beach with turquoise water at golden hour · push · distilled
  4. A pool terrace by the sea at sunset, the lattice shadows falling across it · dolly · distilled
  5. The lattice closes again, now glowing with sunset colours · locked · distilled
- **End:** the Al Mouj and Azura logos (official) in post.
- **9:16:** a tall lattice.
- **Spin-off:** the lattice blooming.
- **Bumper:** a rotating pattern.
- **Risks:** generated patterns must not suggest letters. Use pure geometry and real architecture only from official images.

### W7 · Tatweer Misr (Egypt; Il Monte Galala towers and marina; regional expansion)
**"Carved in Stone"** · stone relief carving comes alive · dev 2 / distilled 3
- **Hook:** a sandstone wall; a carved relief of waves begins to move.
- **Concept:** an ancient-feeling stone relief shows mountains, sea and boats. The carved waves start moving, the stone turns to water, and the relief becomes the real mountain-meets-sea resort. It draws on Egypt's heritage without clichés, and fits a project where mountain meets sea.
- **Shots:**
  1. Macro of a sandstone relief carving of waves, mountains and a boat, warm side light → the carved waves begin to ripple · slow push · dev
  2. The stone waves turn into real water flowing out of the wall · morph · dev
  3. The water becomes the Red Sea coast with a mountain range behind (official project location look) · drone rise · distilled
  4. A marina at sunset with calm water and white boats · glide · distilled
  5. Back to stone at night, the relief lit by lanterns · locked · distilled
- **End:** the Tatweer Misr and Il Monte Galala logos (official) in post.
- **9:16:** a tall mountain relief.
- **Spin-off:** stone waves moving.
- **Bumper:** the carving lighting up.
- **Risks:** the relief must hold no glyphs or writing, only shapes. The project's towers come only from official renders.

### W8 · Fairline (UK; Targa 47 GT, Targa 58 GTO; new ownership)
**"Mercury"** · liquid chrome · dev 2 / distilled 3
- **Hook:** a sphere of liquid chrome splashes on black glass and stretches into a yacht's profile.
- **Concept:** molten mirror metal flows and shapes the yacht's lines, reflecting a moody British coast. The chrome cools into the real yacht cutting through dark water at night. It's a premium, fashion-film language for a brand being reborn.
- **Shots:**
  1. A liquid chrome sphere on a black mirror floor → it splashes and stretches into a long, sleek hull outline · slow orbit · dev
  2. The chrome hull shows cliffs and a stormy sky in its reflection → slow dolly · distilled
  3. The chrome cools into the real yacht (official model photo) on dark water at dusk · morph · dev
  4. The yacht moving at an even pace, silver spray, dark sea · tracking · distilled
  5. Harbour at night, the yacht with its lights reflected in black water · locked · distilled
- **End:** the Fairline and Targa logos (official) in post.
- **9:16:** a tall chrome splash.
- **Spin-off:** chrome to hull.
- **Bumper:** the chrome sphere.
- **Risks:** keep the speed moderate. The yacht shape is locked to the official keyframe.

### W9 · Koala (Australia; direct-to-consumer furniture; UK entry, Tamarama modular sofa)
**"Out of the Box"** · cardboard craft · dev 1 / distilled 4
- **Hook:** a flat cardboard box unfolds itself and a whole cardboard living room springs out.
- **Concept:** everything starts as a cardboard world (walls, windows, plants, even the sun) except the sofa, which arrives real and soft. Modules slide together like a puzzle. It shows delivery and modularity with charm, and works in both AU and UK versions.
- **Shots:**
  1. A sealed cardboard box on a wooden floor → the flaps open and a cardboard room unfolds outward · locked · dev
  2. Cardboard walls with window cut-outs and cardboard plants; sunlight through the cut-outs · slow dolly · distilled
  3. Sofa modules (official photo keyframe) slide into place one after another in the cardboard room · locked · distilled
  4. The cardboard window opens onto a real garden view (gum trees for AU; a version with a UK street) · push · distilled
  5. A warm evening room, the sofa lit by a cardboard lamp · locked · distilled
- **End:** the Koala logo (official) in post.
- **9:16:** a tall box.
- **Spin-off:** modules sliding.
- **Bumper:** the box opens.
- **Risks:** fabric textures must match the official photos. Use no koala animal, which avoids a cliché and a possible trademark misread.

### W10 · Retal Urban Development (Saudi Arabia; first project abroad in Oman)
**"Hologram Table"** · holographic sand table · dev 1 / distilled 4
- **Hook:** a glowing blue hologram rises from a desert sand table, building a whole community.
- **Concept:** a futuristic planning table where a hologram builds the new community: roads, homes, parks. The camera dives through the hologram into a real dusk scene. It sells vision and new-market expansion, without fake "finished building" photography.
- **Shots:**
  1. A dark room, a table of fine sand → thin blue light lines rise and draw streets · rise · dev
  2. Hologram homes and green parks assemble in light layers · slow orbit · distilled
  3. Camera flies into the hologram, and the lines become real dusk light over a new community road · fly-through · distilled
  4. A palm-lined street at dusk with warm windows (from official renders) · glide · distilled
  5. Back to the table, the hologram complete and glowing · locked · distilled
- **End:** the Retal logo (official) and the project name (client) in post.
- **9:16:** a tall hologram tower.
- **Spin-off:** the lines drawing the streets.
- **Bumper:** the hologram rising.
- **Risks:** the hologram must not contain floating text. Real architecture only from official renders.

### W11 · Clonakilty Distillery (Ireland; family distillery, West Cork; Galley Head)
**"A Storm in a Glass"** · seascape inside a glass · dev 2 / distilled 3
- **Hook:** whiskey poured into a tumbler becomes a stormy Atlantic sea with a lighthouse beam sweeping across.
- **Concept:** inside the glass lives the coast where it's made: Atlantic waves, cliffs, and a lighthouse beam (the Galley Head range shares the name). The storm settles into a calm amber glow. The place and the product in one image.
- **Shots:**
  1. Macro of amber whiskey pouring into a crystal tumbler on dark wood → the swirl turns into waves · locked macro · dev
  2. Inside the glass: an amber Atlantic sea with rolling waves, a cliff edge and a lighthouse beam sweeping · slow orbit · dev
  3. The waves slow and the sky clears into an amber sunset · slow push · distilled
  4. The real West Cork coast at golden hour, a lighthouse on a headland, calm sea · drone · distilled
  5. The tumbler on the bar with the bottle (official photo) beside it, the liquid still · locked · distilled
- **End:** the Clonakilty logo and the Galley Head bottle (official) in post. Add an alcohol responsibility line as each market requires.
- **9:16:** a tall glass.
- **Spin-off:** pour into storm.
- **Bumper:** the lighthouse beam.
- **Risks:** generated labels never appear; the bottle comes from the official keyframe and its label is replaced in post. No drinking people.

### W12 · Esporão (Portugal; wine and olive oil; 'Nós Somos' range, Bico Amarelo)
**"Painted by the Wine"** · watercolour wash · dev 1 / distilled 4
- **Hook:** a drop of red wine falls on wet watercolour paper and blooms into a vineyard.
- **Concept:** wine and olive oil paint the landscape: red wine washes become vineyard rows, golden oil becomes the Alentejo sun, and the painting turns into the real estate at dusk. It's artisanal, calm and unlike bottle-on-table ads.
- **Shots:**
  1. White wet watercolour paper → a drop of red wine falls and blooms into rows of vines · top-down · dev
  2. A drop of golden olive oil spreads into a sun and a warm sky wash · top-down · distilled
  3. The painted landscape gains depth: cork oaks, rolling hills, a white farmhouse outline · slow push · distilled
  4. The painting transforms into the real Alentejo vineyard at golden hour · morph and glide · distilled
  5. The bottles (official photos) on a table in the vineyard at dusk · locked · distilled
- **End:** the Esporão logo and the range names (official) in post. Add a responsibility line.
- **9:16:** a vertical row of vines.
- **Spin-off:** the wine drop blooming.
- **Bumper:** the oil sun.
- **Risks:** watercolour flicker, so use the same paper texture keyframe each time. Labels only from the official photos.

### W13 · SKIN1004 (South Korea; centella skincare; JP/UK/AU/Gulf expansion)
**"Leaf to Light"** · botanical macro with dew · dev 2 / distilled 3
- **Hook:** a dew drop on a centella leaf catches the sunrise, and the camera dives into it.
- **Concept:** inside the drop is a calm green world of centella leaves breathing in soft light. The drop travels down a leaf vein and lands in a clear bottle (official product). It's pure, calm and sensory: K-beauty told through nature macro, with no faces or skin close-ups.
- **Shots:**
  1. Macro of round centella leaves at dawn with dew drops → camera dives into one drop · push · dev
  2. Inside the drop: a soft green world of leaves refracted, light rays · glide · dev
  3. The drop slides down a leaf vein, catching light · tracking macro · distilled
  4. It falls into a clear bottle (official photo keyframe) on wet stone with leaves around · locked · distilled
  5. The bottle among leaves in soft morning light · slow orbit · distilled
- **End:** the SKIN1004 logo and product (official) in post. No skin-effect claims.
- **9:16:** a vertical leaf.
- **Spin-off:** the dew dive.
- **Bumper:** a drop landing in the bottle.
- **Risks:** leaf shapes must stay consistent. Use a botanical reference keyframe.

### W14 · Easee (Norway; smart EV chargers; ES/PT/IT expansion, new EU line-up from 1 Jan 2027)
**"The Little Lighthouse"** · soft pastel isometric 3D · dev 1 / distilled 4
- **Hook:** an isometric pastel world turns like a diorama, and a small charger glows like a lighthouse.
- **Concept:** the charger is a tiny lighthouse in a soft pastel world (a Nordic house, a Spanish courtyard, an Italian street), guiding cars home to charge. Calm, friendly, and easy to localise for each new country.
- **Shots:**
  1. A pastel isometric island with a Nordic house and the charger on the wall (official photo keyframe) → the diorama rotates slowly · orbit · dev
  2. Dusk, the charger light glows and a small car drives up and connects · locked iso · distilled
  3. The diorama turns to a Spanish courtyard version with a charger glowing · orbit · distilled
  4. It turns again to an Italian street version · orbit · distilled
  5. Night: three little worlds glowing side by side · locked · distilled
- **End:** the Easee logo and the product names (official) in post.
- **9:16:** stacked dioramas.
- **Spin-off:** one rotation per country.
- **Bumper:** the lighthouse glow.
- **Risks:** the charger design must match the photo. Car models stay generic and badge-free.

### W15 · Stromer (Switzerland; premium speed pedelecs; new branding, ST7 Bike of the Year 2026)
**"Commute in Anime"** · cel-shaded anime · dev 1 / distilled 4
- **Hook:** an anime sky with big summer clouds, and the camera drops down to a road where an e-bike streaks past.
- **Concept:** an anime-style morning commute through Swiss lakes and cities, with the bike as the only richly rendered object. Speed is shown through animated wind lines and light, never crashes. It's a striking style for a brand with new branding, and it pops on social.
- **Shots:**
  1. An anime sky with huge white clouds → camera drops toward a lakeside road · drop · dev
  2. The bike (official photo keyframe, cel-shaded) glides along the lake with a back-view rider and wind lines · tracking · distilled
  3. Through a small Swiss town street, flowers on balconies · tracking · distilled
  4. Over a bridge with a train passing in the distance · drone · distilled
  5. The bike parked by the office at sunrise · locked · distilled
- **End:** the Stromer logo (official) in post.
- **9:16:** a tall sky.
- **Spin-off:** the camera drop.
- **Bumper:** wind lines.
- **Risks:** anime faces, so keep the rider seen from behind with a helmet on. The bike's geometry stays locked to the photo.

### W16 · Bacha Coffee (Singapore; luxury coffee; Beijing and Riyadh flagships)
**"The Golden Pour"** · gold leaf and zellige mosaic · dev 2 / distilled 3
- **Hook:** coffee poured in slow motion turns into molten gold that builds an arch.
- **Concept:** the pour becomes gold leaf and mosaic tiles that build the brand's signature ornate space: arches, lanterns, a grand counter. The camera flies through it like a jewel box. Pure luxury and sensory pleasure, and it works for every flagship city.
- **Shots:**
  1. Macro of a coffee pour into a cup, the stream turning gold · locked macro · dev
  2. The gold rises and shapes ornate arches and mosaic tiles · rise · dev
  3. Camera flies through golden arches and hanging lanterns · fly-through · distilled
  4. A coffee bean shower in warm light falling on a gold surface · slow motion · distilled
  5. A cup on a mosaic table in a jewel-box room · locked · distilled
- **End:** the Bacha logo (official) in post.
- **9:16:** a tall arch.
- **Spin-off:** pour to gold.
- **Bumper:** a bean shower.
- **Risks:** the mosaic must stay geometric, with no letter-like shapes. Use only official brand imagery for the interior style.

### W17 · Swiss Arabian Perfumes (UAE; fragrance maker; export, ~6 launches a year)
**"Scent You Can See"** · silk smoke · dev 2 / distilled 3
- **Hook:** a single wisp of smoke rises from the bottle and becomes a silk ribbon.
- **Concept:** fragrance made visible: silk-smoke ribbons shape dunes, desert flowers and a moonlit oasis, then return into the bottle. Each launch can use the same method with a different smoke colour, so it scales to their launch rhythm.
- **Shots:**
  1. The perfume bottle (official photo keyframe) on black, a thin wisp of smoke rising · locked macro · dev
  2. The smoke turns into silk ribbons that sweep into golden dune shapes · slow orbit · dev
  3. The ribbons bloom into desert flowers made of smoke · push · distilled
  4. A moonlit oasis with smoke mist on the water · glide · distilled
  5. The smoke pours back into the bottle · locked · distilled
- **End:** the Swiss Arabian logo and the fragrance name (official) in post.
- **9:16:** a tall smoke column.
- **Spin-off:** smoke into silk.
- **Bumper:** a wisp of smoke.
- **Risks:** the bottle and cap must match exactly. Smoke is reliable; no faces in the smoke (review every frame for pareidolia).

---

## C. Non-branded showcase films (our site and reel)

### N1 · Energy / EV: **"Grid Bloom"** · bioluminescent nature · dev 3 / distilled 2
- **Hook:** a seed of light falls into a dark forest, and roots of blue light race through the ground.
- **Concept:** the energy grid grown as a living organism. Glowing roots spread under a night landscape, flowers of light open at each charging point, and a car's headlights become fireflies.
- **Shots:**
  1. A glowing seed falls into dark soil, blue roots spreading · top-down · dev
  2. Roots race under a forest floor and light up mushrooms · low tracking · dev
  3. The roots surface into a road edge, light flowers opening at charging posts · push · distilled
  4. A car's lights dissolve into fireflies circling the flowers · orbit · dev
  5. A wide night valley veined with light · drone · distilled
- **End:** our end card.
- **9:16:** tall roots.
- **Risks:** keep the car generic.

### N2 · Real estate: **"Shadow Street"** · paper-cut shadow theatre · dev 2 / distilled 3
- **Hook:** a lamp switches on behind layered paper cut-outs, and a whole street appears as a silhouette.
- **Concept:** a city built in layered shadow puppetry. Each layer slides to reveal a new home, park or skyline. Light passing through the paper turns from dawn to night.
- **Shots:**
  1. A dark stage, the lamp lighting layered paper cut-outs of a street · locked · dev
  2. The layers slide and a park with paper trees swaying appears · pan · distilled
  3. A tower rises in shadow layers, its windows glowing · tilt · dev
  4. Paper birds fly across the light · locked · distilled
  5. Night skyline glow · locked · distilled
- **End:** our end card.
- **Risks:** keep the layers flat and well separated.

### N3 · Insurance / finance: **"The Catch"** · wooden marble run · dev 2 / distilled 3
- **Hook:** a glass marble is released at the top of a beautiful wooden marble run.
- **Concept:** life's ups and downs as a marble's journey: drops, loops and a near fall. Each risky turn is met by a gentle wooden hand-carved catcher. It's playful and tactile, and its motion stays physically calm.
- **Shots:**
  1. A marble rolling down a wooden track, warm light · tracking · dev
  2. A loop and a jump, the marble landing softly in a carved cup · slow motion · dev
  3. The marble approaching an edge, a wooden flap rising to guide it · push · distilled
  4. A long spiral down, a camera orbit · orbit · distilled
  5. The marble resting in a carved bowl shaped like a shield · locked · distilled
- **End:** our end card.
- **Risks:** marble physics drift, so use slow motion and short moves.

### N4 · Food & drink: **"Molten to Morning"** · molten glass-blowing · dev 3 / distilled 2
- **Hook:** a glowing gob of molten glass turns and stretches into a bottle shape.
- **Concept:** the vessel is born in fire, cools to crystal, and fills with juice, wine or coffee as the light changes from forge orange to morning blue. Craft, heat and taste in one take.
- **Shots:**
  1. Molten glass glowing orange in darkness, turning · locked macro · dev
  2. It stretches into a bottle form, sparks drifting · orbit · dev
  3. It cools to clear crystal, the light turning blue · push · distilled
  4. Liquid pours in, catching sunrise · macro · dev
  5. The bottle on a breakfast table in morning light · locked · distilled
- **End:** our end card.
- **Risks:** no tools or hands; the glass moves by itself.

### N5 · Yachts / travel: **"Ship in a Bottle"** · diorama to full-scale break · dev 3 / distilled 2
- **Hook:** a tiny ship in a bottle; the glass shatters into sea spray and the ship sails out full size.
- **Concept:** a miniature diorama becomes real scale. The bottle's sea spills out into the ocean, the ship grows to full size, and the camera rides its wake into a sunset archipelago. It's the ultimate scale jump for a travel or yacht reel.
- **Shots:**
  1. Macro of a ship in a bottle on a desk, tiny waves moving inside · push · dev
  2. The glass dissolves into spray and the sea spills out onto the desk and beyond · pull-back · dev
  3. The ship grows to full scale on open water · drone · dev
  4. Riding the wake toward islands at sunset · tracking · distilled
  5. Anchored in a calm cove at dusk · locked · distilled
- **End:** our end card.
- **Risks:** the scale transition needs strong keyframes at each end. Keep the glass "dissolving", not shattering violently.

---

## D. Produce first: shortlist of 8 (best wow-to-risk)
1. **W3 Riviera "Drawn by Water":** fluids are LTX's strongest suit, the product shape is locked by the official keyframe, and the boat-show deadline creates urgency.
2. **E6 Smokva Bay "The Fig Opens":** the name becomes the visual, there's no fake architecture, and macro nature is reliable.
3. **W1 Dyness "The City Inside the Battery":** the stylised interior is low-risk, it explains the product instantly, and the client launches in many markets.
4. **W11 Clonakilty "A Storm in a Glass":** macro liquid plus a lighthouse is very achievable; the label is handled in post.
5. **E8 Eldrive "Rivers of Light":** light trails and particles are LTX-safe and the visual language is unique.
6. **W17 Swiss Arabian "Scent You Can See":** smoke is reliable, the method repeats for every launch, and it's cheap to scale.
7. **N5 "Ship in a Bottle" (non-branded):** our best reel opener, a pure show of scale jumps.
8. **E7 Quick Sigorta "Old Toy, New Shine":** tin toys hold their shape and the message is clear; the collision is minor.

Production note: build keyframes from official product photos first (Qwen-Image-Edit), review the keyframe sheet, then animate. Use dev only for the shots marked dev, with 2 candidates each, and distilled for the rest and all 9:16 versions. Every clip passes the 5-frame review in section 4 of VIDEO_STANDARD_PRACTICE.md before editing.
