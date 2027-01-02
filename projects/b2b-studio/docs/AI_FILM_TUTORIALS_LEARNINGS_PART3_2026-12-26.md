# Six more tutorials against our standard practice (26 Dec 2026)

Part 3, after `LTX25_VFX_TUTORIALS_LEARNINGS_2026-12-25.md` (S1-S3) and `AI_FILM_TUTORIALS_LEARNINGS_PART2_2026-12-25.md` (S4-S10). With these, all 18 documents in the owner's folder are read (state 26 Dec, 16:45 UTC).
Read in full as transcripts; S11 and S12 in the original Korean, S16 in Spanish. **The videos were not watched**, so results are "said", not "seen". Tags are `[source minute:second]`. Method in our own words.

## 1. Sources and how far to trust them
| Key | Video | Interest of the speaker | Weight |
|---|---|---|---|
| S11 | "Realistic AI Video Tutorial (Muse Video 2 + Opus 5.6)", channel Deno, 16 min | **sponsored by Higgsfield** [S11 3:35] | **high for method**: repeats failures on purpose and counts them |
| S12 | "Video from a GPT6.3 Astra C++ previz, Seedance 2.6", same channel, 11 min | promotes a Higgsfield offer and discount code [S12 1:09-1:24, 11:21] | good for the timing test: same shot table, same computer, same requests; two scenes, one run each |
| S13 | "VoxCPM 2 Review + Tutorial", Dan - Smart Tutorials, 8 min | **sponsored by VoxCPM** (video description) | low: praise, no counts, no failures. Our own test is stronger |

S11 and S12 come from one person, so their agreement is not two independent votes. Both use closed hosted models; we run LTX-2.5.

## 2. The three lessons worth most
1. **When a person or car is in the wrong place, change the picture, not the words** (S11). The car crossed the stop line or stood crooked in 10 of 13 clips while only the prompt was changed. With a background taken from behind the line, 8 of 8 stopped correctly [S11 7:08-7:44].
   This agrees with our portal film: a faulty first picture gave a faulty clip.
2. **Edit time in the preview, not in the AI clip** (S12). Asking the video model to hold one turn longer also changes everything that was good; in the preview it is one small edit [S12 2:03-2:35].
3. **Ask only for what the camera can see** (S11). A chest-up frame with "puts the phone in the pocket" confused the model [S11 8:49-8:57]. The words "traffic light glow" put a traffic light into the window [S11 12:23-12:41].

## 3. Adopt, try, reject
| Decision | Practice | Source | Fit with our rules |
|---|---|---|---|
| **Adopt** | Wrong position: check first whether the place is clearly visible in the picture. A dark pavement was ignored and the actor walked on the road; a picture with a clear pavement fixed it | [S11 6:40-7:08] | new repair order: picture first, then text |
| **Adopt** | Take the background from the viewpoint that makes the right position obvious (behind the stop line, not diagonal) | [S11 7:08-7:44] | adds to "locations first" |
| **Adopt** | Before a job runs, cross out every word that is outside the frame | [S11 8:43-9:20] | our prompts are short already, see section 4 |
| **Adopt** | Name the light by colour and direction when its source must stay out of sight: "soft red light from the left", not "traffic light" | our reading of [S11 12:23-13:04] | **corrects our look block**, which said "named sources" |
| **Adopt** | Shot table first (each shot, camera move, length), corrected in text, then the preview is built from it | [S12 5:21-5:47] | our shot table; now also the input for the preview |
| **Adopt** | Preview of the **whole film with its cuts**, not only single shots; change rhythm there | [S12 8:45-9:07] | makes gate 2 stricter |
| **Adopt** | Guide shows place and movement; words must say what two bodies do together ("both hold the bag and pull in opposite directions") | [S12 9:48-10:07] | adds to "prompt the look": name contact actions too |
| **Adopt** | Say in the prompt what each reference is for | [S12 9:41-9:48] | confirms "one picture, one job" |
| **Try** | Reference sheet of a person: front face and side face **equally large**, body small | [S11 4:43-5:55] | only for films with a recurring person. A person's real photos need consent |
| **Try** | A changing expression: write the thoughts in order and give the shot more time (8 s became 15 s). A constant expression stays short | [S11 10:29-11:55] | our clips are 5 s; test on LTX first. Fits "acting block" from S9 |
| **Try** | Put the film look into the reference pictures, not only into the prompt | [S11 6:04-6:32] | **colour yes, grain no**: we add grain once at the end, over everything |
| **Try** | High diagonal angle for tension; straight-on felt flat | [S11 12:00-12:52] | taste of one film-maker |
| **Try** | Plain boxes in the guide where shape is not needed | [S12 3:14-4:21] | conflict with LTX, section 5 |
| **Not needed** | Room tone under all shots so that cuts are not heard | [S11 13:09-14:05] | one steady music bed already covers this. Useful only for a customer version with speech or natural sound |
| **Reject** | Building previews in C++ | [S12 7:14-8:36] | section 6 |
| **Not now** | Muse Video 2, Seedance 2.6, Higgsfield generation | S11, S12 | hosted and paid; the owner has excluded Seedance and Higgsfield generation |

## 4. "Short prompts are better": true there, not a rule for us
S11 cut a prompt from about 2,000 to 500 characters and got a better take [S11 8:02-9:29]. Three reasons not to copy the number:
- These are **Korean** characters. One Korean character is a whole syllable, so 500 of them hold far more than 500 English letters.
- Official LTX guidance asks for the opposite style: literal, detailed, in time order, up to **200 words** [4].
- Our prompts are short already. Across all 148 job files in this folder the average per file is 134 to 647 characters; the longest single prompt has 706, clearly under 200 words.

What does carry over: remove what cannot be seen and what contradicts the framing. **The full brief (size, weight, cause, mood) is for planning. Only its visible part goes into the prompt.**

## 5. The conflict: boxes or detailed shapes?
S12: a plain pink box became a scorpion with legs and tail; too much detail is copied when it should not be [S12 3:14-4:13]. S1 and our own runs: LTX Layout-To-Render keeps the shapes it is given.
Both can be true, because the models differ: Seedance read the box as a placeholder, LTX is trained to follow the layout. So for LTX:
- **Exact object or client product:** true shape. No change.
- **Generic object, look comes from the first picture:** not known. Our portal film used a very detailed set, and we never tested whether that detail was worth the work.
- **Cheap test (test A, section 12):** same first picture, same three seeds, detailed clay against plain boxes. If boxes hold, building a scene takes much less time. If the car turns boxy, the question is closed.

## 6. C++ or Blender: the numbers, and why we need neither change
| S12, two scenes together | Blender | C++ | C++ saves |
|---|---|---|---|
| First version | 29:31 | 24:41 | 16 % |
| One round of changes | 12:46 | 3:43 | 71 % |
| Total | 42:17 | 28:24 | **33 %** |
| Render only, skydive scene | 2:00 | 0:31 | 74 % |
| AI cost at list price | about $10 | about $5.60 | 44 % |

Totals and percentages are our calculation from [S12 6:18-6:58, 7:31-8:20]. Two scenes, one run each: a hint, not a law. In one of the two scenes Blender was faster at first.
The real finding is that **changes** cost the time, not the first version. We already have a light tool: `render/previz` (three.js) makes 121 frames in about 20 s on a normal processor. A second light tool would only add upkeep.
Split stays: three.js for camera, place and rhythm; Blender for exact parts. S12 also uses Blender for fine face movement [S12 11:05]; we rarely need that, because our product films avoid close faces.

## 7. How many takes: now two figures
| Source | Clips made | Used | Rate |
|---|---|---|---|
| S9 | 355 | 46 | 1 in 8 |
| S11 | a little over 100, **test clips not counted** | 32 | about 1 in 3 |

S11 took three or four takes per shot [S11 15:06-15:27]. The rate looks better partly because the experiments are left out. Our plan stays: one or two takes for a normal shot, up to eight for a hero shot; three to four is a fair middle for shots with people.
S11 also says that the AI writes plan and prompts well, but a person must still find what looks wrong [S11 15:45-16:07]. This supports our gate.

## 8. S13 against our own voice test
| Claim in S13 | What we know | Result |
|---|---|---|
| Describe a voice and get it; three takes differ slightly [S13 2:19-2:40] | from a description only, our takes matched each other at 0.26 to 0.35; with a fixed sample and its exact words 0.78 to 0.84 | fine for choosing a voice, **not for a whole film** |
| Voice stays stable over long sentences [S13 4:24-4:44] | the makers warn that long text gets unstable; we use one or two sentences at a time | not accepted |
| 30+ languages with the same voice [S13 4:57-5:20] | English: 140 lines without a wrong word. **Macedonian: about a third of the words wrong** | "30+" does not include our market |
| Lower guidance varies more, higher follows closer [S13 1:38-1:48] | same as the official guide: start at 2.0 | confirmed |
| Clone any voice from a short sample [S13 3:29-4:16] | technically yes; a real voice needs that person's written consent | our rule stands |

Nothing changes: films go out with music only. Speech is made only when a customer asks, with a voice chosen for that film. Voices A to F are samples, not studio voices.

## 9. S14: effects on real footage (added later on 26 Dec)
"AI VFX: Add Stunning Effects to Real Footage (Muse Video 2)", 23 min. **Sponsored by Higgsfield** [S14 1:12-1:31]. It compares three hosted models on the same footage and names failures of all three, usually from one or two takes. Medium weight for method, low for the ranking.

| Decision | Practice | Source | For us |
|---|---|---|---|
| **Adopt** | Write an effect as a chain of causes: windows burst, fireball pushes out, car bounces on its springs. "It explodes" gave a glow before the blast and a burnt car at once | [S14 14:31-15:10] | sharpens "motion must have a visible cause" |
| **Adopt** | One clear action per clip | [S14 2:04-2:19] | confirms our rule |
| **Adopt** | Relight by saying where the light comes from and **what it falls on**; "make it night" is not enough | [S14 6:23-6:55] | completes the light rule: name the source when it is in the picture, colour and direction when it is not |
| **Try** (test C) | Repaint the first picture for another time of day and keep the movement | [S14 6:23-7:15] | with our own 3D guide, one preview could give a day, night or winter version of a film: a real offer to a client |
| **Try** (test D) | Say how it was filmed (where the camera is, how the focus behaves); leave out "cinematic", "blockbuster", "8K". Glossy reference pictures give a game look | [S14 18:04-19:06] | our style tail in the standard, section 2, still says "commercial cinematography, crisp detail" |
| **Try later** | Clean picture without people as the target for removing them | [S14 13:02-13:43] | useful on client footage; needs such footage and an open tool |
| **Not needed** | Frozen first second against "the clip continues instead of changing" | [S14 5:39-6:23] | a fault of Muse |
| **Not needed** | Enlarging to 4K | [S14 7:50-8:31] | we deliver one 720p file |
| **Reject without written consent** | New clothes, face or body for a real person | [S14 8:31-9:52] | likeness rule |
| **Not now** | Muse, HappyWan, Seedance | | hosted; Muse costs a little over $1 per 10 s there [S14 7:04-7:15]. Our rented box makes a 5 s clip for a few cents |

**New points for the defect list:** effect before its cause (trees burn before the fire comes) [S14 2:58]; shadow stays behind when the object moves [S14 3:04]; wet ground without a splash [S14 4:30]; cars that were never asked for [S14 7:15]; a head turn before the event [S14 17:20]; a camera move that was not asked for [S14 17:34].

## 10. S15: cutting a subject out with LTX Alpha Gen
"LTX Alpha Gen Changed My Entire VFX Pipeline", Jonathan Wimbush, 15 min. No sponsor named; the speaker says they are not "shilling" [S15 8:48-8:56]. Runs on **our own model, LTX-2.5**, on a laptop. Weight: medium. It is all praise and almost no faults, while S2 (paid by the maker) listed many. **Where the two differ, we believe the faults.**

| Decision | Practice | Source | For us |
|---|---|---|---|
| **Try** (test E) | One finished clip in, a black and white cut-out clip out; loose hair, a glass, smoke and curtains were shown | [S15 3:28-3:49, 5:32-6:20, 7:25-8:48] | our logo, a real label or end-card text can stand **behind** a moving person: the name stays real instead of drawn by the model |
| **Adopt when used** | Feed it clips of 8n+1 frames. A clip of 2 s 16 f came back as 2 s 9 f | [S15 5:04-5:23] | our clips already have 73 or 121 frames |
| **Adopt when used** | Work at the size of the film. The default 960x544 is enlarged afterwards; 1080 took 11 min for about 6 s | [S15 2:43-2:57, 12:21-12:45] | we run it at 1280x704, our delivery size |
| **Known limit** | It chooses the subject by itself | [S2 20:11] | a shot needs one clear subject |
| **Not needed** | Cutting out our own 3D objects | | Blender gives an exact cut-out already |

**Found while checking (26 Dec):** Lightricks also offers **Day-To-Night** for LTX-2.5, a direct rival to our test C, so it became test F. Both add-ons are behind the maker's licence page; the owner accepted it on 26 Dec and both cards were read [10]. Alpha Gen: empty prompt, up to 145 frames, 8n+1. Day-To-Night: 30 steps with guidance 3 to 4 on the full model; we ran our fast distilled one. These two are loaded from the maker, not from open copies.

## 11. S16: free sites and Muse in a chat
"Long videos with AI-generated audio, FREE and UNLIMITED" (Spanish), 25 min. **Sponsored by OpenArt** [S16 9:12-10:45]. Single lucky takes, no failures counted. Weight: low.

| Decision | Practice | Source | For us |
|---|---|---|---|
| **Confirmed** | Ask for a six-picture storyboard and approve it before the long render | [S16 8:15-9:04] | our picture strip, gate 1 |
| **Not for LTX now** | A 30 s prompt that says what happens in every 3 s | [S16 6:38-8:15] | made for a 30 s model; ours makes 3 to 5 s clips with one action. Our shot table does this job |
| **Warning** | A chat assistant mixed **earlier private conversations** into a new film (a trip, a whale picture) | [S16 5:53-6:22] | never plan two clients in one chat with memory |
| **Reject** | Free sites without registration, "watermark off with one click", 100 videos a day | [S16 16:51-17:24, 20:17-20:48, 22:49-23:07] | nobody named who holds the uploaded picture or what rights the result has. Two of the free offers are LTX-2.5 and MiniMax H3: the first we run ourselves for a few cents, the second we parked for its licence |

## 12. The tests: plan and price (rented and finished on 26 Dec; results in section 13)
Kit: `render/studio_box/guide_test/` (`run.py plan` lists every clip). LTX-2.5, up to 63 clips, 9 start pictures. Links between all steps are checked here; the check against the real ComfyUI is the first step on the box.

| Test | Question | Clips | Passes when |
|---|---|---|---|
| **A** | How much detail does the 3D guide need? Detailed set, blocky car, one box per thing, no guide | 2 shots x 4 x 3 seeds = 24 | the simpler guide keeps the car, the ring and the place as well as the detailed one, in all three seeds |
| **B** | Wrong position: repair the picture or the text? Two viewpoints x two texts | 2 x 2 x 4 seeds = 16 | the whole car stands before the line at the end and the line is still there |
| **C** | Night version from one repainted picture: "it is night" against named lights | 2 x 3 seeds = 6 | same drive and camera; night holds; the headlight beam moves with the car |
| **D** | Style words: our advertising sentence against how it was filmed | 2 x 3 seeds = 6 | the owner chooses blind which looks filmed |
| **E** (needs the licence) | Can LTX cut out hair, a wine glass and a car in dust well enough to put our logo behind? | 2 sources + 3 x 2 seeds = 8 | clean edges on a checkerboard and over the logo, no holes, no flicker, right subject |
| **F** (needs the licence) | Does the maker's night add-on beat test C? | 3 seeds | same rule as C |

- "No guide" in test A is also the control that was missing on 25 Dec.
- `run.py sheets` hides the names behind random codes; the key is opened after judging. C to F are too small for proof: they show a direction. B went from 6 to 4 seeds to pay for E and F.
- What the test cannot say: nothing about real client products, faces, or other models.
- **Price:** about 2 to 3.6 hours (our estimate; the length depends on how fast the shared card renders). Prices of 26 Dec, 16:45 UTC, downloads included: Taiwan RTX 6000 Ada at $0.83 per hour, or Quebec L40S at $0.76 plus about $0.30 for downloads.
  **Expected $1.70 to $3.00.** The box destroys itself after 4 hours, so at most about **$3.40**. The cheaper boxes seen earlier that day ($0.60 to $0.63) were taken; scan again before renting.

## 13. Results (63 clips, 26 Dec 2026)
Judged by the agent from still frames (four per clip; the last frame at full size for B), codes opened after the verdicts were written. **Motion was not watched by a person yet, and the owner's blind choice for A and D is open.** One scene per test: a direction, not proof.

| Test | Result | What we do now |
|---|---|---|
| **A** guide detail | **Without a guide the camera or car path was wrong in 6 of 6 clips.** With any guide, boxes included, path and camera were right in 18 of 18. But both simplified guides left small grey blocks in the background of the car shot in 3 of 3 seeds; the detailed guide left none | boxes are enough to try out movement; for the final render the visible things keep their real outline |
| **B** stop line | Car stops before the line: **precise text + view from behind 4 of 4**; simple text + same view 1 of 4; precise text + diagonal view 1 of 4; simple text + diagonal view 0 of 4 | change **both**: a view that shows the gap between car and target, and a text that gives the distance, the early braking and the final state |
| **C** night by repainted picture | night, camera and drive held in 6 of 6, strong headlight beam. Simple text did as well as the described light. Car nearly black, a large moon nobody asked for, the air intake changed shape in some clips | for mood shots; the repainted picture decides, not the text |
| **D** style words | no difference visible in the stills of 3 of 3 pairs | our style tail stays; it is not worth more tests when guide and picture are given |
| **E** cut-out | right subject in 6 of 6; curls, clear glass and dust kept; two attempts differ by 0.3 to 1.3 % of the frame. No flicker found by measurement: the outline changes smoothly with the movement. Faults: thin light rim, small grey holes in the hair, hard lower edge where the ground is cut | **usable** for real logos behind a subject; dark background needs edge clean-up, a car needs a new ground shadow |
| **F** night add-on | camera, car, colour and nearly all stones held in 3 of 3; adds small lamps on roof and antenna; weaker beam than C | **first choice for a night version of a finished film**; check the product for added lamps |

- **Test B, strength:** four of four against two of twelve for the other three groups together (Fisher's exact test, two-sided, p = 0.008; grouped after seeing the result, so treat it as a hint). Text alone and view alone each give 5 of 8 against 1 of 8 (p = 0.12): not shown separately.
- **Weak point of test B:** the image model painted two thick white lines into the diagonal start picture that the 3D layout does not have. The car may have aimed at those. The view and the wrong lines cannot be told apart.
- **New rule from it:** lay every repaired start picture beside its 3D layout and count lines, signs and objects before rendering. All three seeds of the diagonal view had invented road markings.
- **New fault for the review list:** a camera tripod appeared in 3 clips (hair source, two stop-line clips). Every one of them had "locked off on a tripod" in its text. Write **"the camera stands still"** instead (untested).
- The camera drifted in the stop-line clips although the text said it was fixed: text alone does not hold a camera, a guide does (test A).
- **Cost:** L40S in Turkey, $0.644 per hour, 2 h 53 min = about **$1.90** plus a little traffic (limit was $3.40). The account cannot show the exact figure per box here, and another session's box was running at the same time. Box deleted 19:44 UTC after all 63 files passed their checksums.

## 14. Dragon on Skopje's Kale: free 3D preview (26 Dec 2026, asked for by the owner)
After the dragon example in S14 [S14 1:05-4:15]: real drone shot, one picture of the dragon on the castle, one short instruction to Muse Video 2, 10 seconds, one action.

**Our route, not yet proven for a creature:** real footage of the Kale stays real -> dragon animated in 3D -> LTX with clay guide makes it look real -> Alpha Gen cuts it out -> placed on the footage with shadow, dust and shake. Steps 3 and 4 were tested on cars, hair and glass only.

- Files: `render/previz/dragon.js` (own model, no third-party parts; about 24 m long), `kale.html`, `shots/kale.json` (phone on a tripod, eye height), `shots/kale_drone.json` (slow circle in the air). `node render.mjs kale` or `kale_drone`; add `clay` for the guide.
- The CC0 dragon on OpenGameArt was opened and rejected: its wings are ornaments, too small for flight.
- *(Replaced on 27 Dec by the real ground plan, see 14.1.)* **The fortress was a stand-in.** Wall about 10 to 11 m high, up to 2.85 m thick, round tower about 11.5 m are published figures (ancient-history-sites.com, Skopje Fortress; seen as a search summary). Battlements, stone pattern, the other towers and the city are invented.
- Order of cause and effect is built in: wing beat, then dust and trees; touch-down, then shake and falling grit; no fire. This avoids the faults S14 reports.
- The dragon's action is 241 frames; our clips end at 121, so the LTX pass needs two clips that share the middle frame.
- **Owner's choice (26 Dec 2026): the air view, `kale_drone`.** The landing was softened afterwards: hardest speed change about 9 g before, about 3 g now; hind feet touch at 5.62 s, front feet at 5.79 s, largest slip afterwards 3 cm (measured in the scene, not judged by eye). `kale_drone clay` is the guide for LTX.
- **Version 3 (owner's changes, 26 Dec 2026):** dragon twice as big (about 48 m long, wings about 54 m), stones fall from the tower, the tail breaks the wall, movement more fluid. Now 12 s, 289 frames: three LTX clips of 97 frames that share their end frames. This replaces the 10 s, 241-frame plan and the softened landing described above.
  - *Breaking:* `fracture.js` cuts tower top and wall into 766 uneven stones; Rapier (Apache-2.0) computes the fall once, then it is replayed. Only stones the feet or tail reach, their edges and what they carried come loose (179 of 766).
  - *Fluid movement, what made the difference:* curves smoothed over time instead of stopping at each key; head, neck and tail follow the body with a delay, like a wave; banking calculated from the turn; wings fold on the upstroke and keep their bone length; slower beats for a bigger animal; small breathing and weight shifts while it sits.
  - *Wings (27 Dec, owner: movement approved, wings more natural):* the wing is a bent line, not a board. Shoulder leads, elbow, wrist and tip follow about a sixth of a beat later; push down is longer in reach and quicker, the lift is half folded; the wing sweeps forward on the way down, twists, and the skin fills with air; it glides between beats; left and right differ in the turn and when it catches its balance. Rule: check the tip speed. The first version reached 190 m/s and looked nervous; fewer, slower beats brought it to about 120 m/s.
  - *Reason for each event:* the parapet breaks under one front foot, the dragon loses balance, the tail swings round to catch it and goes through the wall.
  - Measured: feet within 1 cm of their place after 6.0 s, body braking peak about 4 g at 5.0 s in the air.
  - Final preview: `HD=1 MB=4 PART=1/4 node render.mjs kale_drone` (parts 1 to 4 together), then `PART=join`.
- **Footage, own flight:** Regulation on unmanned aircraft 115/24 applies EU Regulation 2019/947 directly from 1 January 2025 (Art. 2, p. 1; Art. 11, p. 4). Operators are registered (Art. 6(1), p. 3); the Civil Aviation Agency can set no-fly zones and must publish them with their validity (Art. 7, p. 3). The ban reported by MIA on 24 March 2025 named streets around Macedonia Square, Parliament and Government; the Kale is not named and no end date is given. So: check the Agency's current zone list and ask the fortress manager about commercial filming before any flight.
- **Footage, bought:** search results list drone clips of the Kale at Adobe Stock (no. 480323965) and Pond5 (bvstudio). Both pages refused our reader, so movement, resolution, price and terms are not checked. Needed: slow circle, round tower in view, daylight, 10 s or more, commercial licence that allows changes and AI processing.
- **The 3D camera must follow the footage, never the other way round:** any real clip has its own path, so the scene is matched to it before the final guide is rendered.

### 14.1 Critical review and rebuild (27 Dec 2026, asked for by the owner)
**What was wrong.** The owner saw that the wall curved round the city. Correct: the Kale is a ring of thick walls on a hill with the city on every side. The error was ours: the shape was invented when public map data existed. Movement, breaking and wings had been polished on a wrong place.

| Point | Before | Craft rule | Now |
|---|---|---|---|
| Place | One invented curved wall, city on one side | Reference before modelling | Ground plan, streets and 1700 footprints from OpenStreetMap, heights from public terrain tiles; closed hilltop ring, Vardar, Vodno |
| Landing tower | Solid, with battlements, 11 m wide | Same | Open at the top, plain rim, about 1 m wall, 8.8 m wide (map and a drone photo) |
| Colour | Yellow blocks, chosen by eye | Measure on photos | Sunlit wall #c9b38c, photo #c8bc94; tone mapping changed from ACES to Neutral, which keeps colours |
| Light | Sun almost behind the camera, flat | Light from the side shows form | Sun 30 degrees high in the south-east (a mid-October morning), about 60 degrees to the side of the camera |
| Camera | Constant circle, looking down on the dragon like a toy | A camera a person could operate [12]; "If you get too close, much of the scale starts to fall apart" [13] | Drone move with a reason: high and wide shows the place, then it sinks to the dragon's height. Slower than 5 m/s, 24 mm lens |
| Frame | Wings cut off for 3 s | "Leave space, move the camera as if something's there" [13] | Dragon whole in the picture from the first frame |

**Where we differ from the craft on purpose.** McGarvey (Godzilla, 2014) wanted the view of a person "rather than this floating, God's-eye perspective" [12]. The owner chose the air view. So the air view stays the wide shot, and a finished film needs at least two more: a person's view from the street looking up, and a close view of claws and falling stones. One 12 s shot is not a scene.

**Rules from now on**
1. A real place is never invented. Map, heights and photos come first; show the owner a plan view before any animation.
2. Write down what is real, estimated and invented. Here: plan, land heights and footprints real; colours, wall and tower heights estimated from photos; windows, most building heights, most trees and houses beyond about 1 km invented.
3. Order: place, camera, light, blocking, movement, effects. Get approval at each step. We did movement before place and paid for it.
4. For the real shot, write down lens, camera height, distance, tilt and time of day: camera data from the original shot is used for line-up [14]. The 3D camera then follows the footage.
5. Ask for changes with one sentence on place, one on action, one on feeling. Reference photos beat adjectives.
6. Reference photos are for looking at only; they do not go into the film, the AI step or the repository without a licence.

**Limits.** The wall that breaks is a straight line, at most 3.3 m off the mapped one. The ground behind it was lowered so the tail fits. Published wall thickness is up to 2.85 m; the drone photo shows about 1 m at the top; we use 2.0 to 2.4 m. The north-west corner is open because the map shows no wall there. The ground view `kale` was set for the old fortress and is not refitted.

**Licence.** Any published picture made from this scene needs the credit "(c) OpenStreetMap contributors" [15]; `kale_map.json` is under the ODbL. The credit is not needed where only the dragon is used on real footage.

- Files: `bake_kale.py` (map and heights to `kale_map.json`), `skopje.js` (place), `kale.html` (performance), `shots/kale_drone.json` (camera).

## 15. Second queue: what the tutorials left open (27 Dec 2026)
Kit: `render/studio_box/queue_test/` (`run.py plan` lists all 50 clips). Every "Try" row of the three learning documents was checked. Results follow here after the run.

| Test | Question | Clips | Source |
|---|---|---|---|
| **K** dragon on the Kale | Does guide + first and last picture turn the 3D dragon into a real-looking shot over three joined parts? One long take of 289 frames as rival (KL); cut-out with Alpha Gen (KA) | 6 + 1 + 3 | S14 1:05-4:15, S15 |
| **X** blast | "It explodes" against a chain of causes; the chain also with Wan 2.2 (XW) | 4 + 2 | S14 14:31-15:10; S3 scored Wan higher here |
| **F** changing face | Plain or ordered thoughts, each at 5 s and 8 s (invented person) | 8 | S11 10:29-11:55, S9 8:32-9:04 |
| **Z** size | "Gigantic" against size and weight tied to things in the picture | 6 | S5 11:29-12:08 |
| **P** push-in | "Zooms in" against a described walk with a fixed lens | 6 | S9 12:06-12:22 |
| **L** look block | Four headings (light, colour, lens, film) against our style tail, without a guide | 6 | S9 7:05-8:09 |
| **T** camera at rest | "The camera stands still" against the four "tripod" clips of 26 Dec, same picture and seeds | 4 | section 13 |
| **O** effect first | Trembling water and a shadow before the creature is seen | 2 | S5 14:16-15:07 |

Two to four seeds each: a direction, not proof. X, F, Z, P and L are judged from coded sheets before the key is opened.

**Left out, with the reason**
- Water-Simulation and Clean-Plate: the maker's licence pages are not accepted for these two.
- Character LoRA and the caption question: need a training run and a recurring character.
- Reference sheet of a person: only useful for a film with a recurring person.
- Shadow side of faces, high diagonal angle, neutral shots between scenes: taste and editing, no measurable question.
- Wan for assembly, style words with a guide, night, cut-out of hair and glass: already tested.
- Real client product and a real drone clip of the Kale: material and rights are missing.

**Faults found in our own preparation before any money was spent**
1. The dragon text said grey-green; ours is dark red. It named a river that is not in the picture and put the wall break into the wrong part (it starts at frame 172, so in part 2). *Rule: write the text with the 3D frames open beside it, then read it once more against each frame.*
2. The push-in text named grass; the picture shows sand.
3. The text of the long take had 249 words; the maker's limit is 200. `plan` now stops on this, on wrong clip lengths and on missing inputs.
4. *Rule: rehearse the whole box run first.* All jobs were accepted by the real ComfyUI (same version, no graphics card, empty model files), and the start script ran from beginning to end against a stand-in. This cannot show picture quality, memory use or speed.

### 15.1 Results (27 Dec; F, X, P, Z and L sorted from coded sheets, six moments per clip, key opened afterwards)
| Test | Result | Rule |
|---|---|---|
| **F** face, 8 clips | Sorted 8 of 8 correctly. Ordered thoughts: she reads, worries, and smiles only at the end. Plain text: she smiles from the middle on. Same at 5 s and 8 s | **Write a feeling as steps in order** (reads, frowns, stops, understands, smiles) |
| **X** blast, 4 clips | Sorted 4 of 4 correctly. "The rock face explodes" gives a little sliding dust. The chain (jets, front moves out, breaks into blocks, falls, dust rolls forward) gives a real collapse | **Never write "explodes". Write the chain of causes** |
| **P** push-in, 6 clips | Both texts move the camera forward with real depth. "Zooms in" went closer in all three seeds; the described walk with a fixed lens stayed further back | No gain from the long walk text. A short "the camera zooms in" is enough ("moves in" is our rewording, not tested); add the distance if it matters |
| **T** camera at rest, 4 clips | No tripod in the picture any more. The camera still drifts in at least two of four, and in one the car rolls back | "The camera stands still" is the right wording, but not a guarantee. If it must stand still, use first and last picture from the same viewpoint |
| **Z** size, 6 clips | Sorted 6 of 6 correctly, but **the tutorial's advice lost**. "Gigantic" gives a whale as big as a house block (3 of 3). Size tied to cars, roofs and people gives a whale about as long as two or three cars, between the houses instead of above them (3 of 3) | **For huge, write "gigantic" and show it from far away or above a city.** (Only the word was tested; the view from far is advice.) Many comparisons with small things pull the camera down to those things |
| **L** look block, 6 clips | Sorted 6 of 6 correctly. The four headings really bring the light we asked for: one window on the left, dark room, green glass, sideways move. **But "50 mm lens" puts real camera lenses on the table (3 of 3)**, and "deep green glass" becomes green bottles and glasses. The style tail gives a clean, bright, ordinary picture with no such objects | **Use the headings for light and colour. Never write "lens", "mm" or a camera part**; write "seen from table height, close". Name a colour only on the thing that should have it |
| **O** effect first, 1 of 2 clips | The winged shadow crosses the wall and leaves before anything is seen. It works as an idea, but the shape is soft, more like a person with wings. The trembling water is too small to see | Good as an opening shot; the shadow needs a first picture of its own |

Two to four seeds each: a direction, not proof. **Not made:** the second O clip, the two Wan blast clips (XW) and all ten K clips (the guided parts, the long guided take and the cut-out); the picture program was stopped to free memory for the music, and the owner had already rejected the hand-animated 3D preview of the dragon.

## References
Videos and web pages have no page numbers; minutes are given in the text.
1. S11: Deno. "Realistic AI Video Tutorial (Muse Video 2 + Opus 5.6)" (Korean title; the document carries the English one). https://www.youtube.com/watch?v=6eOvZnWAmPc (owner's transcript; video not watched)
2. S12: Deno. "Making a Video from a GPT6.3 Astra C++ Previz - Seedance 2.6" (Korean). https://www.youtube.com/watch?v=SlE8oO2WQDU (same)
3. S13: Dan - Smart Tutorials. "VoxCPM 2 Review + Tutorial - 2026". https://www.youtube.com/watch?v=vewPHw0kBwI (same)
4. Lightricks. *LTX-2*, README, section on writing prompts ("Keep within 200 words"). https://github.com/Lightricks/LTX-2 (read 26 Dec 2026)
5. Layout-To-Render card. https://huggingface.co/Lightricks/LTX-2.5-22b-IC-LoRA-Layout-To-Render (read 25 Dec 2026)
6. TechNode, "ByteDance launches Seedance 2.6 with improved video editing and extension", 16 Dec 2026. https://technode.com/2026/12/16/bytedance-launches-seedance-2-6-with-improved-video-editing-and-extension/ (search summary only; no open weights mentioned)
7. S14: "AI VFX: Add Stunning Effects to Real Footage (Muse Video 2)". https://www.youtube.com/watch?v=Znhhv1xUVaE (owner's transcript; video not watched)
8. S15: Jonathan Wimbush. "LTX Alpha Gen Changed My Entire VFX Pipeline (ComfyUI Tutorial)". https://www.youtube.com/watch?v=mzn9R9RJIHs (same)
9. S16: "Finally... Long videos with AI-generated audio, FREE and UNLIMITED" (Spanish; the document carries the English title). https://www.youtube.com/watch?v=N8gHhtN7aM4 (same)
10. Lightricks. Model cards of Alpha Gen 0.9 and Day-To-Night 0.9. https://huggingface.co/Lightricks/LTX-2.5-22b-IC-LoRA-Alpha-Gen and https://huggingface.co/Lightricks/LTX-2.5-22b-IC-LoRA-Day-To-Night (read 26 Dec 2026, after the owner accepted the licence)
11. Our own tests: `EXACT_3D_TO_AI_VIDEO_2026-12-25.md` section 7, `WIREFRAME_VIDEO_METHODOLOGY.md` section 5, `SYNTHETIC_VOICES_VOXCPM_2026-12-25.md`
12. D. E. Williams, "Godzilla: King of the Monsters", *American Cinematographer*, 1 June 2014 (Seamus McGarvey, ASC, BSC). https://theasc.com/article/king-of-the-monsters-2014/ (read 27 Dec 2026)
13. J. Light, "You Can Sell Kaiju Scale Without a Blockbuster Budget", *No Film School*, 15 Oct 2026; the second quote is Takashi Yamazaki as cited there. https://nofilmschool.com/indie-monster-movie-vfx-scale (read 27 Dec 2026)
14. S. Zwerman, J. A. Okun (eds.), *The VES Handbook of Visual Effects*, 2nd ed., Focal Press; excerpt "Acquisition/Shooting", *VFX Voice*, 24 June 2018. https://vfxvoice.com/acquisition-shooting/ (read 27 Dec 2026; the excerpt gives no page numbers)
15. OpenStreetMap, copyright and licence. https://www.openstreetmap.org/copyright (map data taken 27 Dec 2026). Heights: AWS Terrain Tiles, https://registry.opendata.aws/terrain-tiles/
16. Photos looked at for shape and colour (not stored in the repository): Atlas Obscura, https://www.atlasobscura.com/places/skopje-fortress; Komoot, https://www.komoot.com/highlight/187812; "Skopje fortress Kale walk & fly tour", preview pictures only, https://www.youtube.com/watch?v=enEYglssyWE; Ermakvagus, https://ermakvagus.com/Europe/Macedonia/Kale%20Fortress/Kale%20Fortress.htm

## 16. Dragon lord, portal and horde: staging (27 Dec)
Owner request: a crowned fairy dragon, lord of dragon kind, lands on the Kale, casts a spell, a portal opens in the sky and a horde pours out over Skopje.
- **Fault (owner):** in the first blocking the portal opened behind the dragon and he looked away from it. Cause: the portal was put where the city view was, not where the character looks.
- **Rule: eyeline first.** Decide what the character looks at, put the event there, then place the camera so that the face or the back of the head and the event are in the same picture. The look comes before the act, the act before its effect.
- **Rule: measure it.** `probe(i).eye` in `render/previz/kale.html` gives the angle between the head and the event. Limit: under 3 degrees from the moment the act starts. Now: 0.8 degrees at 1.5 s, spell thread starts at 1.9 s.
- **Three shots, one action each:** `kale_lord` (landing, tail breaks the wall), `kale_spell` (looks up, casts, portal opens), `kale_horde` (over his shoulder, the horde comes toward us).
- **Design:** the Heroes of Might and Magic IV creature was looked at for general traits only (fairy dragon, feelers, spell caster). No picture of it is used in the scene, an AI step or this repository. Ours: sapphire skin, gold belly, veined violet wings, lit feelers, leaf-shaped tail, seven-point crown.

## 17. Step back: the dragon example done the way the tutorial does it (27 Dec, asked for by the owner)
**What went wrong.** S14 never animates the dragon. It gives a video model a real drone shot, **one picture** of the dragon sitting on that castle, and a **short text** with one action; the same request is run again when a take has faults [S14 1:05-3:21]. The speaker says the result "moves like a real animal with real muscles" [S14 2:50]. We animated a dragon by hand in 3D and polished it for days: the one part the video model brings with it. Hand-made movement stayed stiff, and each correction led to the next render.
**Rule: replicate the source first, change one thing at a time afterwards.** A 3D guide is for the camera, a real place and exact products. It is not the source of living movement until a test shows that it is better.

**What this test asks:** does LTX-2.5 on our own box give a flying and landing dragon with natural weight from pictures and text alone?
Kit: `render/studio_box/queue_test/replica.py`. 241 frames (10 s), 4 seeds each. RH: the drone hovers (first and last picture from one point). RC: the drone moves in.
**Pass:** in at least 2 of 4 takes wings beat, neck and tail bend, the landing shows weight, the dragon keeps one shape, fortress and city stay as in the picture. **Fail in all 8:** the shot needs shorter parts (flight, landing) or the 3D guide (group K), decided from the clips and not by another round of 3D polishing.

| Lesson | Source | In this test |
|---|---|---|
| Picture of the subject on the real place first | S14 1:31-1:39 | yes: 3D dragon laid into the photo of the place, then made real by Qwen |
| Short text, only what is seen, start time and direction named | S14 1:48-2:04 | yes: "at about two seconds ... from the upper right", 154 to 159 words (limit 200) |
| One clear action, about 10 s | S14 2:04-2:19 | yes: fly in and land. Spell, portal and horde are separate shots later |
| Same request again, choose the best | S14 3:04-3:21; S9 15:30; S11 15:06 | yes: 4 seeds per version |
| Cause before effect | S14 14:31-15:10 | yes: wing wind, then trees; touch-down, then shake and dust |
| Wrong position: repair the picture, not the words | S11 7:08-7:44; test B | yes: the place is fixed by first and last picture |
| Empty place first, one shared light | S5 5:13-5:45 | yes: empty fortress picture is the first frame |
| Each picture has one job | S5 8:22-8:33 | yes: place / dragon on the place |
| Size tied to something visible | S5 12:01-12:08 | yes: by the last picture (dragon on the tower) |
| Weight through what bends and what stays | S5 11:29-11:45 | yes in the text: trees bend, picture shakes, dust jumps |
| "Shot on" wording, no "cinematic" | S14 18:04-19:06 | yes: "real drone footage of a real animal" |
| Name only what the camera sees | S11 8:43-9:20 | yes |
| Count objects in the repaired picture against the layout | test B | done by eye before any clip is started |
| "Tripod" puts a tripod into the picture | section 13 | word not used |
| Camera needs a guide | test A | **open risk**: no guide here, only fixed first and last pictures |
| Three gates: picture, moving preview, final | S7 4:54-5:46 | pictures are checked before clips |
| Real footage as the base | S14 1:05 | **not met**: we have no licensed drone clip of the Kale; the place is a photo made from our map-true 3D |
| Sound effects | S14 2:04 | left out: our films carry music only |
| Enlarge to 4K, night, snow, robots, octopus, faces, voices | S11, S13, S14 | not part of this shot |

### 17.1 First result (27 Dec, clip `pearl_alive`, seed 81)
One finished picture and one short text, LTX-2.5 on our own box, 121 frames, 1280 x 704, 215 s, no 3D guide: the dragon lowers its neck, beats its wings, crouches and spreads them again. Neck, back and tail bend; scales, antlers, tower and city keep their shape in the nine moments checked. **For a living creature this is the standard route: design the creature as a picture first, then let the video model move it.** One clip so far, not yet the landing on the Kale.
Weak: it beats the wings although the text only asks to open them; light on the right gets stronger.

**Creature design rules (each one paid for with a rejected picture)**
| Rule | What happened |
|---|---|
| Start from a blank page (Qwen-Image-2512, text only, 40 steps, 1664 x 928). A 3D model may give place and size, never the look | every version traced from our 3D dragon stayed a small blue lizard |
| Design the hero large and alone; place him in the wide shot afterwards | about 400 pixels in the drone picture are too few for a face |
| Show several designs that differ in kind, let the owner choose, then improve only the chosen one | the version the agent liked best was the one the owner liked least |
| No human headwear on an animal. Never write "crown": describe horns, antlers, rings on the horns | the word "crown" gave a metal crown on top of the head each time |
| Small faults: cut the part out, enlarge it to 1280 x 704, repair at strength 0.8 with the fault in the negative text, lay it back with a soft edge (`design.py crop`) | repairing the whole picture did not close the mouth and turned the head; the enlarged repair closed it and moved nothing else |
| If a repair spoils something else, take only the repaired spot and keep the rest of the approved picture | the first antler repair softened the dragon's face |
| Look at the picture before writing its caption | a grinning dragon was sent as "mouth closed" |

### 17.2 From one dragon to a sequence (27 Dec, own box, LTX-2.5 and Qwen, no 3D guide)
Final cut of the day, 29 s + 6 s outro: Kale fly-by, sunset landing, tail breaks the tower, close shot with the gold starting to glow, portal, horde, Pearl King, wings open. Internal test, not through the QA gate. Music: our own ACE-Step beds (`music/moods_dragon.py`), no speech found by `audio_audit.py`. All clips judged from sampled moments, not every frame.

| Rule | What happened |
|---|---|
| **Our own creature must be in the first picture** (this rule first read: in the first AND the last picture) | with an empty first picture the model invented another dragon (2 of 2 takes); with ours in both it stayed ours (2 of 2). Later takes stayed ours from a first picture alone: a last picture only when the end pose must be sure |
| Paint a fault out before the model sees it | the tiara came back in every repair as long as it was in the source; negative text alone did not stop it |
| Small repeated ornaments: place them by hand, then let the model add light and wear | the model's own horn rings looked like doughnuts (`rings.py`) |
| Two pictures of one shot: make the second by editing the first, then line both up (`line.py`) | made separately, the fortress stood there twice and the city changed |
| Crowd or horde: open portal as first picture, short text, **no end picture** | the edited end picture looked like a collage; from text alone hundreds of dragons stream out believably, but small as birds (the text had asked for "the far ones as small as birds"; one of its two versions also asked for a few that pass close to the tower) |
| A named character never comes from text | the "white dragon with antlers" became a smooth glowing deer. He gets his own shot from his own picture |
| New background for a character: cut him out of his own clip and place him by hand (`entrance.py`) | the model either painted a fantasy picture or left the new background out |
| Join two shots with a close shot that carries the change | bright landing and dark portal did not fit; the glowing gold and darkening sky between them give the change a reason |
| Eyes must point where the next shot shows the thing | he looks to the upper right, the portal opens in the upper right. The owner rejected the version in which he had his back to it |
| Cut before the clip runs empty | with first and last picture the last 1 to 2 s are almost still |
| Landing on an empty tower: first picture with the flying dragon and the empty tower, last picture with him sitting on it (`sunset.py`) | 2 of 2 takes land with weight, stones fly, and the end fits the next shot exactly. The empty tower must be brought to the size of the tower in the last picture first (`tower.py`) |
| Destruction by the tail: name the chain (tail swings, hits, stones break out, fall, dust) | the tower broke in 2 of 2 wide takes; in one of them it grew back |
| A head that is not in the first picture is invented | the close shot of the tail came back with a wrong head |
| Music on the same box: close ComfyUI completely first (`kill -9` if needed) | `/free` left 40 of 48 GB in use and all six pieces failed; afterwards 9 s each, plus 2 min to load |
| Keep the build of the music: plain volume and a limiter, not `loudnorm` | `loudnorm` lifted the quiet start and flattened the rise |
| For a glow, name where it starts and the order it travels | "from the veins around the eye into the rings, one after the other" worked in 2 of 2 takes |

**Open:** the city in the portal and horde shots is invented and does not match the Kale shot; there are three different towers (Kale, sunset tower, round tower in the portal shots); the Kale shot is in daylight and the next one at sunset; the horde needs a few large dragons near the camera.

