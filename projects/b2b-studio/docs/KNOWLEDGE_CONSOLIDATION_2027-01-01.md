# Knowledge consolidation: models, methods, fixes and workarounds (1 Jan 2027)

Asked for by the owner on 1 Jan 2027: one in-depth review of everything tested and learned from 25 Dec 2026 to 1 Jan 2027, for all models and for MAGI-2 above all, with every method, fix and workaround from the tutorials and from our own tests.

**What this file is.** A review of the evidence and one place to look things up. The rule book stays `VIDEO_STANDARD_PRACTICE.md`; owner rules there and in the repository `CLAUDE.md` win over every line here.
**How it was made.** Every record in section 12 and the box scripts were read again in full on 1 Jan 2027. No clip was watched again and nothing new was rendered. Where two records disagree, section 9 says so. The limits of this review are in section 11.
**Corrected the same day.** A second agent read these records on 1 Jan 2027 and found faults this review had missed. They are findings 20 to 23 in section 9; the lines they touch are corrected below.

## 1. The short version
1. **The first picture decides the clip.** A faulty start picture gave a faulty clip and a good one a good clip in the ten portal shots. A place, a person or a prop that is not in the start picture gets invented. Approve pictures before clips.
2. **Living movement comes from the video model.** Hand-made 3D movement was rejected as robotic. A 3D guide is for camera paths and rigid things. A picture in the middle of a shot makes a creature pose there.
3. **One clip, one or two actions.** LTX: 3 to 4 s. MAGI-2 runs 10 s, but the last of four exact actions was dropped in both takes.
4. **Exact things are never redrawn.** The real Blender object over an AI background is the only route that kept the gearbox and ATP synthase true.
5. **Text alone holds neither camera nor place.** With a grey guide the path was right in 18 of 18 clips, without one in 0 of 6.
6. **Words put things into the picture.** "Tripod", "50 mm lens", "crown", "low golden sun" and "round lamps" each drew the object or the wrong light in our own clips; a presenter reports the same for "traffic light glow" (S11). Name only what the camera should see.
7. **Write the cause, the effect, and what stays afterwards.** "Explodes" gave a little dust; the chain of causes gave a real collapse. Damage heals and fire starts early unless the text says otherwise.
8. **Four tools, four jobs.** MAGI-2 preview moves bodies best. LTX-2.5 gives the most takes per hour and the exact end picture. SeedVR2 sharpens. Blender is exact. Details: section 3; which one for which shot: section 4.
9. **A clip is judged in motion.** The agent's verdicts from still pictures were overturned by the owner again and again (section 2).
10. **Most of our rules rest on one to six clips.** "3 of 3" still allows a true rate of 29 %. They are working rules, to be confirmed by the next clip.
11. **Licence, consent and rights come before the rental.** Four models are closed to us by their papers, not by their quality (MAGI-2 full, SANA few-step, HappyWan, H3). The New Year film waits for consent.
12. **Rendering costs cents; attention costs days.** A usable second costs about the same on MAGI-2 and on the full LTX (section 8). What differs is the wait: 17 minutes a take against 3 to 4.

## 2. How strong is the evidence
| Grade | Meaning | Examples |
|---|---|---|
| **O** | the owner saw it move and gave a verdict | rejected: the 3D dragon, the first dragon film, the swoop from pasted pictures, the number that fades in, three throw takes; accepted: the corrected throw take, the New Year film as it is; "Bravo" after the first MAGI-2 clips (31 Dec) |
| **T+** | own test, counted over several clips or seeds | guide against no guide; stop line; the four routes for exact objects; ten portal shots |
| **T1** | own test, one or two clips, judged by the agent from stills | every MAGI-2 prompt lesson; the Wan swoop; the SeedVR2 comparison |
| **M** | maker's own page: card, licence, guide, code | sizes, frame counts, licences, prices |
| **S** | said or shown by a presenter; transcript read, video not watched | S1 to S16 and the three later videos (MAGI-2, SANA, LTX repeats) |
| **P** | published paper | MechVerse, T2ICountBench, RealMaster, DAR; the perching study |

**What a small count can carry.** Exact 95 % range of the true rate (Clopper and Pearson 1934 [P5]):

| Seen | True rate could be | Seen | True rate could be |
|---|---|---|---|
| 3 of 3 | 29 to 100 % | 18 of 18 | 82 to 100 % |
| 4 of 4 | 40 to 100 % | 0 of 6 | 0 to 46 % |
| 6 of 6 | 54 to 100 % | 2 of 12 | 2 to 48 % |
| 10 of 10 | 69 to 100 % | 4 of 5 | 28 to 99.5 % |

**Reading our record with this**
- **Strong enough to act on:** guide against no guide (18 of 18 against 0 of 6: the ranges do not meet); the exact-object routes (the shape scores repeat over three seeds: 0.46, 0.44, 0.47 without a guide, 0.87 three times with it, 0.94 and 0.93 for the Blender object over an AI background); every owner verdict.
- **A direction only:** everything with two to four clips per version. That is most of sections 13, 15 and 16 of the standard.
- **One clip:** nearly every MAGI-2 prompt lesson. "His neck keeps its length" worked once and failed once.
- **Who judged:** the agent, from stills at 8 pictures a second or fewer, in almost every test. The owner's blind choice for tests A and D of 26 Dec is still open.
- **Comparisons that changed more than one thing:** MAGI-2 against LTX on the dragon (same start pictures, but other length, size, prompt form; not blind); Wan at 40 against 20 steps (also another seed); the tutorial's "name the anatomy" (words and seed changed together).
- **The owner's eye against the agent's.** Between 26 Dec and 1 Jan the owner rejected, after seeing it move, work the agent had sent as good or usable: the 3D dragon, the staging of the portal, the first film, the swoop, the "2027" reveal, the throw (three rounds). The agent's "best so far" is a candidate, never a result.
- **Tutorials.** Nineteen videos were read as transcripts; none was watched (owner's decision of 25 Dec: the frame check was skipped). Six were sponsored or paid by a seller of the tool shown (S2, S6, S11, S13, S14, S16) and four more promote the maker or an offer (S1, S5, S9, S12); S3 is independent but has one judge and two seeds. Of eleven tutorial ideas tested on LTX on 26 and 27 Dec, three gave no gain or lost outright (size by comparison, the long push-in text, "how it was filmed" style words) and two held only in part (the look block put camera lenses on the table; plain boxes left grey blocks in the final picture).
- **Ranking lists** (Artificial Analysis) rank the hosted full models with general viewers. The MAGI-2 preview and the 4-bit packs are not in those numbers, and no list tests creatures.

## 3. Model sheets
### 3.1 MAGI-2 preview (Sand AI): the best mover we have
**What we ran**
| Item | Value | Grade |
|---|---|---|
| Maker, release, size | Sand AI, August 2026, 114B | M |
| Licence | Apache 2.0 (licence file read in the maker's code repository). Its sound decoder has its own licence; we leave it out | M |
| What we load | community 4-bit pack `colinb83/MAGI-2-preview-NVFP4`, text reader from `sand-ai/MAGI-2-preview`, node pack `Colnb83/comfyui-magi2-native` at `dc3b745`, ComfyUI at `77a66bf`, PyTorch 2.14.1 for CUDA 13.0. Repository revisions are fixed and every large file is checked by sha256 (`render/studio_box/magi_test/files.txt`, `setup.sh`) | own scripts |
| Box | one 96 GB card (RTX PRO 6000), driver 580 or newer, about 64 GB free RAM, no partial offload. Download: 72 GB model, 13.5 GB finisher, 52 GB text reader, 2.8 GB VAE | M, own run |
| Settings | 896x512 or 512x896, 12.5 pictures a second, 10 s, 50 steps, UniPC sampler, guidance 5.0, shift 7.0, the pack's default negative text (`magi.py`) | own run |
| Inputs | text, a seed, and one picture. The picture is a reference, fitted with bars; it is not an exact first frame. No last picture | M, own run |
| Time | 987 to 1014 s per clip: about 20 s a step plus about 75 s for reading the prompt, decoding and fetching. A new box is ready after about 17 min | own run |
| Cost | about $0.38 per clip at $1.39 an hour; loading about $0.60; paid download traffic on some hosts comes on top | own run |
| Its own 1080p finish | 5 more steps at 1920x1088 and 25 pictures a second, 1098 s more. **Not usable:** knitted texture on scales, stones and city, white strip on the right edge | own run |
| Prompt text | every take was made with the text on main up to commit `9a4988b`. It broke several of our own wording rules (section 9, finding 20). The scripts were reworded on 1 Jan 2027; **no take has been made with the new text** | own scripts |

**What it did well**
| Strength | Seen in | Grade |
|---|---|---|
| Flight and landing of a creature over 10 s with the body whole; judged better than our LTX turn and landing | two turns, three landings | T1, not blind; O: "Bravo" |
| A written change is followed at the first try: "one single impact", "the crater and the cracks stay", "comes back flying to the right" | one clip each | T1 |
| Readable numbers from text alone: "2026" and "2027" | tests A and B, text only | T1 |
| A whole story in one uncut shot: throw, fire trail, blast, shrapnel, number, pull-back | test B, two takes | T1 |
| Corrections by text work: four faults named after take 1 were gone in take 2 (she turned round, trail burned early, weak throw, person too small at the end) | one pair of takes | T1 |
| A person's face holds from a close start picture | three clips | T1; O accepted the film |

**Where it fails, and what we do about it**
| Fault | Seen in | Workaround |
|---|---|---|
| Always 10 s, and the last 3 to 4 s stand still | landings 1 and 2 | give the last seconds their own action ("slowly raises his head and looks up"); plan to keep 3 to 6 s |
| 12.5 pictures a second looks slightly choppy | every clip; an accepted fault of the New Year film | **not solved.** ffmpeg in-between pictures were fine in the turn but tore the wings and doubled the flag in the landing. A learned in-between model is untested (section 10) |
| Small picture; its own finisher is unusable | both tries | SeedVR2 7B on the approved take (3.5) |
| No last picture: no sure end pose, no matched hand-over to the next shot | this pack | join in the edit (flash join, or cut closer where both takes do the same thing); use LTX when the end must be exact |
| Invents another place when the camera leaves the start picture | turn 2: flat city, orange light and a second flag tower from 3.5 to 6.5 s | keep the action inside the start picture, or cut those seconds |
| "Fixed camera" is obeyed in landings, not in long flight | turn 1 | accept a following camera for flight |
| Proportions drift: the neck grows | landing 1; landing 3 from about 2.5 s | cut before it shows; take the close shot from another clip |
| Colour drifts: pale wings | turn 1; turn 2 from 2.5 to 6 s | state the colour "from both sides in sun and in shade"; helped in part |
| Effect late or from nowhere | stones about 0.5 s after touchdown; round boulders from nowhere | "in the same instant"; name what breaks and where the pieces go |
| Touches down twice | landing 1 | "one single impact: all four feet hit the wall together", "the feet stay planted" |
| A readable number fades in like a sign instead of bursting out | all five takes in which the number had to form from the text (three from text alone, two from a start picture of the person); O rejected | start a second clip from a picture in which the number already explodes |
| The last of several exact actions is dropped | fire trail missing in both four-action takes | one action per clip for hand work |
| Small hand action: the lighter never opens, or pops open within a frame or two | two takes | prop large in the start picture; one action per shot |
| A throw goes the wrong way, or happens twice | three throw rounds; O rejected | direction step by step (it fixed the direction but added a large wind-up); "one swing, one lighter leaves the open hand, the hand comes down and stays" |
| The flame goes out at the release and relights | the accepted take | not solved |
| A face far from the camera is soft; it can smear just before a bright flash | joined film | closer start picture; cut about 0.15 s earlier |
| 17 minutes a take | every take | grey previz first; stop a running take as soon as the one before it shows a prompt fault |
| A hot machine more than doubles the time | Singapore box: 47 s a step | read clock and temperature in the first 2 to 3 minutes; change the machine |

**How we write its prompt.** The model reads a structured caption; the form comes from the maker's own prompt file inside the pack (`vendor/magi2/inference/prompt_enhancement/prompts/i2v.md`). Our working version is in `magi_test/magi.py` (function `cap`) and `nye_test/magi_nye.py`.
| Field | What we put there |
|---|---|
| `core_caption` | one sentence with the whole action, opening "Starting from the first frame, ..." |
| `format_and_structure` | "10-second live-action shot ..., one continuous take, chronological, no cut" |
| `visual_design` | how it was filmed: light source and what it falls on, matte surfaces, natural motion blur |
| `continuity_requirements` | what must stay the same: head, horns, neck length, wing shape, colours, size; "exactly two wings, four legs, one tail"; towers and walls keep their place; one continuous take |
| `reference_bank` | the subject with its anatomy named, the place, and a line for the first frame |
| `shot_timeline` | blocks with times. Each block: action and physics, **the background's own motion**, camera with the shot size |
| `visible_text` | the words that must be readable, and when |
| `generation_requirements` | "in motion from the first frame"; weight and momentum; natural joints |
Rules that came out of our takes: repeat the body direction in every time block; state the starting condition of anything that changes ("dark and unlit", "only at this moment ... catches fire"); give the end size as a share of the picture height; write one impact, damage that stays, and an action for the last seconds.

**Working order (used for the New Year film):** grey previz, free; start pictures, approved by the owner; one take per action, stopped at the first prompt fault; the owner approves the small take; SeedVR2 on approved takes only; join in overexposure; own music fitted to the hits, then the outro; `qa_gate.py` with the faults written down.

**What we do not know about it**
1. Is a take repeatable with the same seed? It was never run twice.
2. Are 30 or 40 steps as good as 50? Our runner refuses fewer than 30, a floor we set ourselves from the tutorial's warning about the 6-step shortcut. Never compared.
3. Does a learned in-between model give clean 25 pictures a second?
4. Does it hold a product, a label or a machine? Every MAGI-2 clip of ours shows a creature, or a person with fire.
5. How long will the community pack stay online? We hold no copy of the 140 GB of weights; fixed revisions help only while the repositories exist.
6. The full model's quality: untested by choice (3.2).

### 3.2 MAGI-2 full: off limits
Released 28 Dec 2026, 482B. Its licence counts as commercial any use by a for-profit organisation, "including internal technology selection", tests, demonstrations and promotion, and it covers the films too [M1]. **Not used and not tested** until the maker permits it in writing; the draft request in `MAGI2_RESEARCH_2026-12-31.md` has not been sent. Its list place (seventh, best open model, read 29 Dec) is for the hosted full model and says nothing about the preview we run.

### 3.3 LTX-2.5 (Lightricks): the workhorse
| Version | Settings | Time measured | Use |
|---|---|---|---|
| distilled (int8 in ComfyUI, or bf16) | 8 steps, guidance 1 | 56 s per 5 s clip on an RTX PRO 6000 96 GB; 88 to 112 s on an RTX 6000 Ada 48 GB at 1280x704; 123.5 s on Modal (L40S) | tests, previews, calm bulk shots; every guided shot so far |
| full ("dev", bf16), one stage | 30 steps, guidance 3.5 | 256 to 280 s per 5 s clip. Speed test of 5 Dec: 1920x1088 6.6 min, 1536x864 3.6 min, 1280x704 2.8 min | hero shots. **Never under 30 steps:** 20 steps smeared the moving car |
| full, the maker's two-stage script `ti2vid_two_stages` | 1920x1088, 30 steps, pictures at any frame with a strength | 73 to 97 frames in 190 to 240 s; 121 frames in 7 to 10 min; 11 min to load the model | creatures and people: start picture, and a last picture when the end pose must be sure |

- **Sizes:** one stage needs both sides divisible by 32; two stages and Layout-To-Render need 64. Safe for both: 1280x704, 704x1280, 1920x1088. 1536x864 is one-stage only; 1280x720 fits neither. Frames are 8n+1 (73, 97, 121) [M].
- **Prompt:** literal, in time order, up to 200 words [M]; positive wording (owner rule); rules in section 5.3.
- **Licence:** LTX-2.x Community Licence: free under $10M yearly revenue, worldwide, gated; AI disclosure and provenance marks must stay; handing a fine-tune to a client may need a paid licence [M]. The add-ons sit behind the maker's licence page: accepted by the owner on 26 Dec for Alpha Gen and Day-To-Night; not accepted for Water-Simulation and Clean-Plate (record of 27 Dec), nor for the Pixel-Spatial-Upscaler (it came up in the sharpness work of 1 Jan and is in no earlier record).
- **Repeatability:** the same job twice gave 121 identical frames on one box (`render/clean_box`). A second box is untested, and `render/setup_full.sh` still installs the newest commits.

**Add-ons and side uses**
| Add-on | Job | Our result | Limits |
|---|---|---|---|
| Layout-To-Render at 1.0 | follows a grey clay video | path and camera right in 10 of 10 portal shots and 18 of 18 test clips; gearbox shape 0.87 (true film 0.92, without guide 0.46) | copies the shapes it gets; **holds shape, not colour** (a second red segment in 3 of 3 guided ATP clips); ATP synthase failed narrowly even with the guide (0.85 against 0.90 for the true film); a living creature comes out stiff |
| Alpha Gen | cut-out of the main subject | right subject in 6 of 6; curls, glass and dust kept | chooses the subject itself; light rim, small holes in hair, hard lower edge; up to 145 frames, 8n+1, at film size, empty prompt |
| Day-To-Night | night version of a finished clip | camera, car and colour held in 3 of 3 | adds small lamps; weaker beam than a repainted start picture; the card asks for the full model, we ran the distilled one |
| Duration Predictor | suggests the clip length from the text | **not run by us** | sees only the text, never the picture |
| Sound to picture | the mouth follows a voice file | one test: 200 to 228 s per 5 to 6 s clip | speech only when a customer asks |
| x2 enlarger with full second stage | larger picture | **changed the person and the prop** | never on real people |
| Detail pass over a finished clip (noise 0.42, 0.63, 0.80) | sharper picture | almost no gain | use SeedVR2 |

**How its pictures behave (own tests, T1 unless counted)**
- Start picture only: the best action; the end is free (the dragon slid off the wall).
- Start and last picture: a sure end pose and no hanging; the last 1 to 2 s are almost still.
- A picture in the middle: the creature poses there, at strength 1.0, 0.6 and 0.4 alike.
- Several pictures along a path: a second creature, hovering, a double landing, or "a stiff model enlarging in size" when the pictures are scaled copies of one pose (O).
- Size between pictures may grow by about 1.6 times per step at most.
- As soon as the camera leaves the start picture the place is invented (same in Wan and MAGI-2).

**Weak spots:** hands and small objects, faces appearing in objects, liquids and pouring, readable text, the number of gears, fast spins and turns, the word "explodes", and, by the owner's handover of 31 Dec, a written number that changes inside one shot (not tested again here).

### 3.4 Wan 2.2 (Alibaba, open): second model, rarely worth its time
- **Licence:** Apache 2.0 for the VACE-Fun A14B version [M]. No official open weights newer than 2.2 were found.
- **Own results.** Swoop, one start picture: 48 min for 81 frames at 1280x720 and 40 steps gave a real dive and turn with the body whole, but round towers and a sunny sky from 3 s and a wing through the wall; 24 min at 20 steps (other seed) failed completely after 0.8 s. VACE-Fun with an edge guide kept the gearbox shape (0.94) but recoloured it and once invented a whole room; it failed on ATP synthase (0.78). 370 to 530 s per clip of 81 frames on a shared 48 GB card.
- **Against LTX:** about 7 times slower at full steps. S3 scored Wan higher for an explosion (9 to 6) and for assembly (9 to 7), with one judge, two seeds and fast low-step versions. **We never ran Wan on an explosion:** the two Wan blast clips planned for 27 Dec do not appear in the results.
- **Use:** only when a shot still fails on LTX after the method is fixed, or when a comparison is the goal. One model per rental: loading both took 27 minutes.

### 3.5 SeedVR2 7B: the sharpener
- **What we run:** `numz/ComfyUI-SeedVR2_VideoUpscaler` at a fixed commit, Apache 2.0 as recorded, models checked by sha256, 17 GB to download: `render/studio_box/sharpen/seedvr2.sh IN.mp4 OUT.mp4 [short side]` (batch 41, overlap 3, lab colour correction).
- **Result (1 Jan 2027):** 512x896 to 1088x1904; face, prop and movement kept; eyes, hair, jewellery and fabric crisper, in the explosion too. 8 s took about 3.5 min on an RTX PRO 6000. On 5 Dec: 1280x704 to 1080p in 2.7 min per 5 s clip. Grade T1, compared on 1:1 crops; the owner accepted the film made with it.
- **Limits:** it does not change the number of pictures a second. It is a model that adds detail, so compare every face with the approved small take at full size.

### 3.6 Looked at, not used
| Model | Why not | Kept from it |
|---|---|---|
| SANA-Video 2.5 (NVIDIA, 16B) | the fast version was trained with MiniMax H3 and NVIDIA's own pages disagree on its licence: treat it and its clips as H3 material; no speed gain over LTX distilled (5.0 against 5.3 s at 8 steps, the maker's own figures); in one person's blind test it won 5 of 20 pairs against H3 and was weak at action | compare blind, in motion; check the licence of a distilled model's teacher |
| HappyWan (Alibaba) | closed, hosted only ($0.083 a second at 720p, $0.165 at 1080p); no seed; clips from the console trial may not be used commercially; needs the owner to lift "Vast only" | its prompt rules, used for LTX (5.3) |
| MiniMax H3, pi-H3 | licence excludes EU, UK, USA, South Korea: never on open YouTube or the studio site, never through the relay in Germany | parked; pi-H3 is 14 times faster at 4 steps but carries the same licence |
| Muse Video 2, Seedance, Kling | hosted and paid; excluded by the owner unless asked | directing lessons of S5, S9, S11, S12, S14 |
| Cosmos3-Nano | third choice for guided exact objects; never needed | |
| Kandinsky 6.0 Pro | 30 min per clip in the 5 Dec test | |
| Free generator sites (S4, S16) | nobody says who holds the uploaded pictures or what rights the result has; two of the offers are LTX-2.5, which we run ourselves, and H3 | |

### 3.7 Picture models
| Model | Job | What we learned |
|---|---|---|
| The owner's Gemini and Grok pictures | creature poses, start and last pictures, real-person start pictures | the best source for poses. Edit every picture of a shot from ONE base picture, in a new chat each, with only the named picture attached: such sets matched in 1,565 to 2,217 points, a set from another master in 4 (`hero_test/keyframe_match.py`) |
| Qwen-Image-Edit-2511 (Apache 2.0) | repaint a 3D frame as a photo; small repairs; official product photo into a scene | 30 to 40 steps, guidance 4; from the 3D frame at strength 0.95 (retry with a new seed at 0.92 to 0.93). 170 to 220 s per 1280x704 picture at 30 steps on a shared card; about 5 min at 40 steps on an RTX 6000 Ada. **Fails at creature poses** (six banked-turn pictures rejected). One outside test found edges moved by about 8 pixels |
| Qwen-Image-2512, text only | blank-page creature design | 40 steps, 1664x928. Every design traced from our 3D dragon stayed a small lizard |
| HiDream-O1-Image, full, 50 steps (MIT) | new photoreal scenes and backgrounds | about 80 s per 2560x1440 picture. Adds people, lettering and windows; drew an impossible gearbox; faint square blocks on plain walls. **Backgrounds only, never a mechanism** |
| Ming-Image-0.2-Design (MIT) | clean product hero shots | won the perfume shot on 5 Dec; speed not measured |
| Higgsfield Soul ID, Seedream 5.5 | likeness, AZ project only | owner's exception of 1 Dec; the identity goes into the first frame |
| Not allowed for commercial work | Qwen-Image-2.1, FLUX.2 dev and klein 9B | non-commercial or paid licence |

### 3.8 Exact 3D and previews
- **Blender 5.3.1** (`render/blender`): the final picture when every part must be exact. 0.8 s a frame for the ATP film, about 2.2 s for the gearbox. `passes.py` makes clay, edges, depth, part map and the object on transparent; `geometry_check.py` measures the share of true edges in a clip.
- **three.js previz** (`render/previz`): camera, place and rhythm; 121 frames in about 20 s on a processor. Modes: beauty, `clay`, `depth`, `camera` (camera only), `wire`, `wirecam`. **CineBox** is for fast blocking only.
- **Limits:** a previz cannot show contact between bodies or living movement. A real place is built from map, heights and photos, never invented.

### 3.9 Sound
- **ACE-Step 1.5 (MIT):** our own music beds. About 9 s per piece plus 2 min loading once ComfyUI is closed completely; −16 LUFS, true peak −1.5.
- **VoxCPM2 (Apache 2.0):** a designed voice for a spoken customer version. 140 English lines without a wrong word; **Macedonian failed** (31 and 34 % word errors against 9 % for the Gemini voice). Voices A to F are samples, not studio voices (owner, 26 Dec).
- **Rule:** music only. Speech only when a customer asks, then the voice file comes first and the model's own sound stays off.

### 3.10 Judges and checks: what each one can and cannot see
| Check | Sees | Does not see |
|---|---|---|
| Stills at 8 pictures a second, by the agent | size, tail, legs, posture, doubled things | rhythm, weight, whether it feels alive; sound |
| The owner's eye, in motion | everything that matters | costs the owner's time: send only labelled tests with named faults |
| `tools/qa_gate.py` | retired films, grade or sign-off for the exact file, streams, size, length, black, frozen and silent stretches, peak, outro button, speech | dips in the music, which model made the film (licence), consent, whether the film is good |
| NIM judges (5 Dec) | hard defects: 8 of 8 | taste: their ranking moved when only the order changed. `judge_vid.py`, named then as next to build, is not in the repository |
| Higgsfield precision analysis | liquids and physics (caught 2 of 3 known defects) | "who holds this": missed a bottle rising with no hand. Public films only. A CLEAN never clears a shot |
| `geometry_check.py` | true edges in the right place | an added part, a wrong colour, a false rotation |
| `ab_test.py` score | sideways camera moves | a camera that turns with the subject (shot 3 scored −0.25 against its own plan) |
| `keyframe_match.py` | whether two pictures show the same place | whether the pose is right |

## 4. Which route for which shot
| The shot needs | Route | Evidence |
|---|---|---|
| Every part exact: gearbox, molecule, client CAD | Blender final picture, or the Blender object over an AI background | T+: gearbox 0.94 and 0.93, ATP synthase 0.92 and 0.91; the true films score 0.92 and 0.90 |
| An exact camera path, rigid subject | grey clay guide + LTX Layout-To-Render at 1.0, repainted first frame | T+: 10 of 10, 18 of 18 |
| Calm product, food, atmosphere | start picture + text, LTX distilled; the full model for the one or two hero shots | in use since November |
| Creature flight, landing, a long body action | MAGI-2 preview from one start picture; keep 3 to 6 s; SeedVR2 | T1, O |
| A short quick creature shot, or an end pose that must be exact | LTX full, two stages, 3 to 4 s, start picture and, for the end, a last picture; two seeds | T1 |
| A readable number or sign that changes | MAGI-2; for a burst, a second clip from a picture of the burst | T1, O |
| Explosion, collapse | chain of causes. LTX did a rock face; MAGI-2 did a number blast. Wan untested by us | T1 |
| Crowd or horde | LTX: the open portal as start picture, short text, no last picture; large ones near the camera placed as pictures | T1 |
| Night version of a finished daylight film | Day-To-Night add-on; check the product for added lamps | T1: 3 of 3 |
| A real logo or label behind a moving subject | Alpha Gen cut-out, real file laid behind | T1: 6 of 6 |
| A small hand action with a prop | one action per shot, prop large in the start picture; otherwise cut around it | T1, weak |
| A real person | only with that person's written consent, asked for when the photos arrive; the face comes from a close start picture; SeedVR2 to sharpen, never the LTX enlarger | O; standard, section 16.9 |
| A spoken customer version | voice file first, then LTX sound to picture | T1 |
| Sharper or larger | SeedVR2 7B | T1 |
| Map, diagram, line-drawn explainer | code animation | S10, untried |

## 5. Methods
### 5.1 Order of work
1. Story settled; look block written. 2. Route per shot (section 4). 3. A real place from map and photos; plan view to the owner. 4. Grey previz of the whole film with its cuts. 5. Start pictures on one strip, approved. 6. One shot made and approved before a second is started. 7. Takes: one or two for a normal shot, two seeds for LTX creature shots, one take per action on MAGI-2. 8. Choice in motion, blind when versions are compared. 9. Hard trimming to the clean seconds. 10. Sharpen the approved takes only. 11. Music fitted to the hits, outro. 12. Watch the whole film in motion, listen, run the gate.
No music and no outro before the owner has approved the shots. No second shot before the first is approved.

### 5.2 Pictures
- Locations first and empty, with room where the action happens and one shared light for the film.
- One picture, one job: place, person or product.
- All pictures of one shot come from ONE base picture; make the last picture by editing the first, then line both up in size and place (`queue_test/line.py`, `tower.py`).
- Our own creature stands in the first AND the last picture. A named second character needs its own picture.
- Design a creature large and alone on a blank page; show designs that differ in kind; let the owner choose; improve only the chosen one. Place it in the wide shot afterwards.
- Repairs: paint the fault out before the model sees it; one small thing per instruction; cut the part out, enlarge it, repair at strength 0.8, lay it back with a soft edge (`queue_test/design.py crop`); never stack two repairs.
- Text for a picture is written from the 3D frame itself: what is left, right, front and back, which end of the car is seen, and only objects that are there.
- Count lines, signs and objects in every repaired picture against its layout. Look at the picture before writing its caption. Look at frame 0 of every shot.
- Eye line: decide what the character looks at, put the event there, keep free sky between snout and event.

### 5.3 Prompts
| Rule | Where it comes from | Grade |
|---|---|---|
| Brief is not prompt: plan with size, weight, cause and mood; write only what the camera sees | S11 | S, in use |
| Key action = move, direction, force, reaction; weight shows in what gives way (knees, dust, stones) | HappyWan guide | M, in use |
| Effects as a chain of causes; never "explodes" | S14; test X, 4 of 4 | T1 |
| A feeling as steps in order (reads, frowns, stops, understands, smiles) | S11, S9; test F, 8 of 8 | T+ |
| Huge things: "gigantic", seen from far or above a city; comparisons with cars and people made them small | test Z, 3 of 3 against 3 of 3, one subject | T1 |
| Look block for light and colour; never "lens", "mm" or a camera part; a colour only on the thing that has it | test L | T1 |
| Light: name the source when it is in the picture, colour and direction when it is not, and what it falls on | S11, S14 | S |
| "The camera stands still", never "tripod" (seen on LTX; our MAGI-2 prompts of 31 Dec said "on a tripod" and no tripod was noted). A guarantee needs a guide or first and last picture from one viewpoint | test T | T1 |
| "The camera moves in on X" is enough; the long walk with a fixed lens gave no gain | test P | T1 |
| Style words changed nothing visible once guide and start picture were given | test D | T1 |
| Name the anatomy; give every effect a target; give the background its own motion; state the shot size | MAGI-2 video | S; used in every MAGI-2 take |
| State the starting condition of anything that changes, and what stays afterwards | New Year takes, landing 3 | T1 |
| Direction in every time block; end size as a share of the picture height | New Year takes | T1 |
| A throw: hand and object move the same way; where the fingers open; one swing | New Year takes | T1, O |
| Screen direction carries over the cut | HappyWan guide; rough edit 2 | M, T1 |
| A real flyer swoops up to its perch: dive below it, glide up, lose speed, touch softly. Never "drops", "with his full weight" (one rejected LTX film; our MAGI-2 landings contained these phrases and were not called brick-like: section 9, finding 21) | self-audit; perching study [P6] | P (abstract only), O |
| Fixing a take: name the fault, restate size, path and end state; leave the rest alone; test only the faulty part | S5, S9 | S, in use |
| The length follows the action; never extra seconds "to be safe" | LTX repeats video; our dragon clips | S, T1 |
| Positive wording only | owner rule; "no sword" drew swords | O |

### 5.4 Guides and exact objects
- Three layers for an exact object: the whole moving guide from Blender, two or three repainted pictures, and the real Blender object with its shadow laid back on top. Only the last layer guarantees the shape.
- A clay guide shows form, camera and motion: no light, dust or glow, but enough set detail for the move to show. Boxes are enough to try movement; in the final guide visible things keep their real outline.
- A client product needs geometry from official photos or CAD, or a camera-only guide. Generic blocks at 1.0 give a block-shaped machine.
- Clean edges, never a mesh with every triangle.
- A test changes one thing: same pipeline, weights, size and seeds. Check the scorer on cases with a known answer first.

### 5.5 Takes, choice and cutting
- LTX: two seeds per shot, cut out the best 1 to 2 s; cut off the frozen first half to full second and the still end.
- MAGI-2: one take per action; look at each take before the next starts.
- Compare versions as A, B, C in shuffled order, in motion, and choose before opening the key.
- S9 used 46 of 355 clips and S11 32 of a little over 100: plan for choosing, not for luck.

### 5.6 Joins
- Hard cuts between shots. A dissolve between two framings of one object reads as ghosting.
- Same view, two takes: cut about 1.5 times closer at a moment both takes share.
- Two clips across a blast: join in overexposure (`render/studio_box/flash_join.py`): raise the exposure until the brightest parts burn out, cut while white, let it fall over about 0.5 s. Cut where the person has nearly the same size; match clothes and jewellery in both start pictures.
- The last picture of one shot is the first picture of the next when the place stays the same.
- A close shot between two shots carries a change of light or place.

### 5.7 Sharpness and pictures a second
- SeedVR2 on approved takes only (3.5). Not the LTX enlarger, not an LTX detail pass, not MAGI-2's own finisher.
- 12.5 to 25 pictures a second is open (section 10). Until then: in-between pictures only where every picture of the fast beat has been looked at.

### 5.8 Music
- Fit the track to the film: find the loud attacks in the track and the brightness jumps in the film, slide the sections so they meet, join sections where the sound is most alike, in a quiet passage (0.16 s crossfade). The last hit lands 0.2 s after the outro starts, when the logo appears.
- Keep the build of a track: plain volume and a limiter, not `loudnorm`.
- The agent cannot hear. It measures loudness, peaks, silence and speech; the owner listens.

### 5.9 Checks before anyone sees a clip
First and last frame side by side (same person, colours, number of parts); 8 pictures a second for creatures (path, speed, posture, size, tail); the critical second in slow motion; the list of faults in sections 13 and 16 of the standard; then the gate on the exact file. A test clip goes to the owner only as a labelled test with its faults named.

### 5.10 Renting
Credit checked, estimate with downloads and disk, the owner's yes, allowed territory, a hard self-destroy, `render/studio_box/shoot.py` for the round, every clip fetched with sha256 as it finishes, clock and temperature read in the first minutes, box destroyed, spend reported. Versions fixed by commit and sha256, as in `magi_test/setup.sh` and `sharpen/seedvr2.sh`.

## 6. Fixes and workarounds
Problem, cause, fix, and where it was seen. "O" marks a fault the owner found. Numbers such as 16.5 are sections of the standard; 17.2 is section 17.2 of the third tutorial record; letters such as "test T" are the tests of 26 and 27 Dec in that record.

**A. Creatures and bodies**
| Problem | Cause | Fix or workaround | Seen |
|---|---|---|---|
| Moves like a robot | hand-made 3D movement; a guide copies what it gets | one good picture and a short text with one action | O, 27 Dec; HappyWan's guide warns the same |
| Lands like a brick | the text said "drops onto ... with his full weight" | write the real path: dive below the perch, glide up, lose speed, touch softly | O; self-audit |
| Approach looks like a stiff model growing | one cut-out pasted at 42, 68 and 100 % as middle pictures; flight straight at a standing camera | never a scaled copy as a movement picture; cross the picture, bank, show the belly, let the camera follow; better: one start picture and free movement | O; gone in all four free clips of 16.3 |
| A second creature appears | size jump between pictures too large, or an empty first picture | steps of about 1.6 times; our creature in the first and the last picture | L1; 2 of 2 against 2 of 2 |
| Hangs or poses in mid-air | a picture in the middle of the shot | pictures at the start and the end only | 16.5, four clips |
| Hovers, lands twice | middle pictures followed loosely (0.6 to 0.8) | none is best; if used, follow them strictly (0.8 to 0.9) | L3 against L4 |
| Slides off the wall | start picture only | the landed pose as the last picture | 16.2 against 16.7 |
| Good action but unsure end, or sure end but tame action | start-only against start and last picture | make both and cut from one to the other | 16.7 |
| First half second frozen | the model starts from a still | cut it off; MAGI-2: "in motion from the first frame" | 16.5 |
| The end stands still | the action is over before the clip is | cut earlier; give the end its own action; set the length from the action | 17.2; MAGI-2 landings |
| An action plays twice, a subject doubles | more seconds than action; start from text only | length from the action; always a start picture | S only: 44 clips of one maker |
| The clip breaks in the middle | five actions in 5 s | one or two actions per 3 to 4 s | 16.3: three of four clips |
| Nose on the stones, neck too long | drift; "head stays high" was followed in 1 of 4 | choose the seed; cut around it; close shot from another take | 16.7 |
| Body doubles in size at touchdown, tail grows | first and last picture differ in size and pose | last picture edited from the first, lined up; check at 8 pictures a second | O; self-audit |
| Wings are flat sheets | vague words | "two large leathery bat-like wings, each with a thick arm bone, long finger bones" | S; all MAGI-2 takes |
| Leaves to the left, lands facing right | shots planned one by one | the next shot opens where the last one ended | rough edit 2 |
| Wing colour differs between shots | separate start pictures | one base picture; state the colour | open |

**B. Place, camera, continuity**
| Problem | Cause | Fix or workaround | Seen |
|---|---|---|---|
| Camera or car path wrong | text alone | clay guide | 0 of 6 against 18 of 18 |
| Camera drifts although the text says fixed | text does not hold a camera | guide, or first and last picture from one viewpoint | test T: at least 2 of 4 still drift |
| A tripod stands in the picture | the word "tripod" | "the camera stands still" | 3 clips, then 0 of 4 |
| Camera lenses on the table | "50 mm lens" | "seen from table height, close" | 3 of 3 |
| A new castle or city appears | the camera leaves the start picture | stay inside the picture, or give a last picture of the real place; name what stays in place | 16.3 both models; held in 8 of 8 in 16.5; MAGI-2 turn 2 |
| The place is not recognised | invented geometry; an image model repainted it | map, heights and photos first; compare with photos before any clip | O; self-audit |
| Two pictures of one shot do not match | made from different masters | one base picture; `keyframe_match.py` | 1,565 to 2,217 points against 4 |
| Car stops over the line | the gap is not visible and the text is vague | a view that shows the gap, and a text with distance, early braking and final state | 4 of 4 against 2 of 12 (grouped after seeing the result: a hint) |
| Invented road markings | the image model | count against the 3D layout | 3 of 3 |
| Grey blocks in the background | boxes in the final guide | real outlines in the final guide | 3 of 3 |
| A glide shows no movement | plain background in the guide | give the set detail; the start picture must show the same set | 25 Dec |
| The shot opens inside a pillar | frame 0 not looked at | look at frame 0 | portal shot 9 |
| Bright shot will not cut to a dark one | jump in light | a close shot between them that carries the change | 17.2 |
| The character looks away from the event | the event was placed where the view was | eye line first; measure the angle (under 3 degrees) | O |
| A huge thing comes out small | comparisons with small things pull the camera down | "gigantic", from far or above a city | test Z |

**C. People, hands, props**
| Problem | Cause | Fix or workaround | Seen |
|---|---|---|---|
| She turns round | "keeps walking" said once | "face and chest towards us" in every time block | take 1 against take 2 |
| The person ends as a dot | "very wide" | end size as a share of the picture height | take 1 against take 2 |
| A small prop action fails | prop tiny in a waist-up picture | one action per shot; prop large in the start picture | two takes |
| The arm comes forward and the object flies back | "tosses it over her shoulder" | hand and object move the same way; name where the fingers open | O; corrected take approved |
| The arm goes up twice, a second flame | nothing said one throw | "one swing, one lighter leaves the open hand, the hand comes down and stays" | corrected take |
| The face changes | LTX enlarger with full second stage | SeedVR2; never that enlarger on a real person | 1:1 crops |
| The face smears before a flash | late cut | look at the face frame by frame near the join; cut about 0.15 s earlier | New Year film |
| Ground, rubble and clothes differ over a join | two start pictures | match both pictures; hide the join in the flash | accepted fault |
| A feeling comes too early | plain text | steps in order | 8 of 8 |
| A prop word summons a weapon | "staff", "sword" | name the prop by size and look | AZ |
| A real label garbles | generated text | Alpha Gen with the real file behind the subject; end cards always from official files | test E; standard, section 1 |

**D. Effects, fire, numbers**
| Problem | Cause | Fix or workaround | Seen |
|---|---|---|---|
| "Explodes" gives a little dust | one word | what bursts first, what it pushes, what falls, what stays | 4 of 4 |
| Fire burns before its cause | no starting state | "dark and unlit"; "only at this moment ... catches fire" | take 1 against take 2 |
| An effect stops in the air | no target | say what it hits | S |
| Rain, fog and clouds freeze | the background has no motion of its own | background motion in every block | S |
| A number fades in like a sign | formed from text | second clip from a picture of the number already exploding | O; five takes against one |
| Damage heals, a tower grows back | nothing said what stays | "the crater and the cracks stay in the wall"; cut before it heals | landing 3; 1 of 2 in 17.2 |
| A glow spreads anyhow | no order | where it starts and the order it travels | 2 of 2 |
| A horde looks like birds | text only | large ones near the camera placed as pictures | O; open |
| A dark red mirror patch on the wet ground | model output | recolour it to the ground around it, in the edit | New Year film (working session; the script is kept privately) |

**E. Pictures**
| Problem | Cause | Fix or workaround | Seen |
|---|---|---|---|
| The model draws the defect | the defect is named in the text | describe what should be there | slop repairs |
| A fault returns in every repair | it is still in the source | paint it out first | the tiara |
| A repair changes other things | the whole picture was repaired | cut out, enlarge, repair, lay back; keep only the repaired spot | closing the dragon's mouth |
| A second repair blurs | stacked repairs | new seed at 0.92 to 0.93 | portal |
| Everything is repainted | two things in one instruction | one small thing per instruction | portal |
| The picture leaves the layout | the text describes another view | write the text from the 3D frame | portal |
| Headlights on the back of the car | "round lamps" on a rear view | say which end is seen; name spare wheel and tail lamps | shots 1 and 7 |
| A metal crown on an animal | the word "crown" | horns, antlers, rings on the horns | every time |
| Sunset instead of daylight | "low golden sun" | name the light that is there | 16.4 |
| No real banked turn from Qwen | creature poses are beyond it | the owner's Gemini pictures for poses | 6 pictures |
| The design stays a lizard | traced from 3D | blank page for the look | design rounds |
| Repeated ornaments look like doughnuts | model-made | place by hand, then let the model add light and wear (`rings.py`) | horn rings |

**F. Exact objects and guides**
| Problem | Cause | Fix or workaround | Seen |
|---|---|---|---|
| Gear count changes, teeth melt | keyframes only | moving guide; or the Blender object over an AI background | 0.46, 0.87, 0.94 |
| A guided clip shows a false rotation | the guide holds shape, not colour | the Blender picture where colour carries meaning | 4 of 5 clips |
| The score passes added parts | it sees only true edges | count the parts and check the colours by eye | Wan scored 0.94 while it recoloured the gearbox and once invented a room |
| The scorer does not fit the shot | the camera turns with the car | self-test first; judge by eye | shot 3 |
| The guide was ignored without an error | `ltx_batch.py` rendered text-only under a guided name | a tool that cannot do the job must stop; identical files mean no guide | the tool now refuses such jobs |
| Triangles drawn into the film | a mesh wireframe | clean edges | method note |

**G. Cut, sharpness, sound**
| Problem | Cause | Fix or workaround | Seen |
|---|---|---|---|
| Two clips do not join | different takes | flash join, or cut closer | New Year film; 16.7 |
| In-between pictures tear fast motion | ffmpeg interpolation | look at every picture; leave fast beats as they are | rough edit 3 |
| A small, soft clip | MAGI-2 size | SeedVR2 7B | 1 Jan |
| The music hit misses the picture | film cut to a fixed track | fit the track to the film | New Year film |
| A section join is heard | it sat on a drum hit | join in a quiet stretch | New Year film |
| Quiet start lifted, rise flattened | `loudnorm` | plain volume and a limiter | 17.2 |
| Music dips where a voice was | the voice was cut out of an old mix | one new bed over the whole film | owner rule |
| Music fails on the render box | ComfyUI still holds the memory | close it completely first | 40 of 48 GB in use |
| A spoken line repeats | clip longer than the line | voice file first, model sound off | S: 0 of 15 |
| A designed voice differs each time | description only | frozen, levelled reference with its exact words | 0.26 to 0.35 against 0.78 to 0.84 |

**H. Boxes and money**
| Problem | Cause | Fix or workaround | Seen |
|---|---|---|---|
| A paid hour without a clip | a stuck file, hidden errors, self-destroy | `shoot.py` | 28 Dec; then 4 of 4 clips in 24 min |
| Step time doubles | hot machine | clock and temperature in the first minutes; other machine | 47 against about 19 s |
| The bill is higher than the GPU time | paid download traffic and disk | read `inet_down_cost`; download only what the test needs; count it in the limit | $1.65 against a limit of $1.50 |
| The relay refuses a file | 5 MB limit in `box.py put` | split, rejoin, compare sha256 | 1 Jan |
| The queue looks finished but is empty | ComfyUI memory fault after about 3 h | restart between batches; count the outputs | a long LTX run |
| Builds fail, torch swapped | pip changed the CUDA version | pin torch first, constraints file, import check | 1 Dec |
| The software changes under us | newest commits installed | fixed commits and sha256 | `setup_full.sh` still open |
| A stranger's page at a wheel host | `whl.natten.org` | install nothing from there | 27 Dec |
| An asset is lost with the box | destroyed before pulling | pull with sha256 as each file appears | AZ, 1 Dec |

## 7. How the work itself went wrong, and what answers it
A rule written after a failure is worth little until it has held in use. Status on 1 Jan 2027:

| Failure | Rule | Status |
|---|---|---|
| Kept producing after a weak shot | no second shot, music or outro before the owner approves the first | held on the New Year film |
| Judged movement from stills | 8 pictures a second; the owner sees it move | in use; still the agent's eye first |
| Described results as wished | a failed clip is reported as failed; faults are named with every test clip | in use; the owner still found the throw direction and the fading number first |
| Prompts from imagination | look up the real movement; show the path as a drawing first | used once (grey previz, New Year film); no creature shot since |
| Did not warn that our tools might not do it | say it before the work | used for MAGI-2 full and HappyWan; missed for sharpening with LTX |
| A paid hour lost | `shoot.py` for every round | held in several rounds |
| A version with outro sent without the gate | the gate on every such file | held: the New Year film was checked and stays blocked |
| A set rule had to be repeated (no speech) | the gate scans for speech | held |
| A real place invented | map and photos first | written; no new place built since |
| Own notes not searched before a paid test | search them first | written 1 Jan; not yet used |
| A spending limit passed | limits include downloads and disk | written 1 Jan; not yet used |
| Consent asked last | ask when the photos arrive | written 1 Jan; not yet used; the consent is still open |
| A liked test recorded as an approval (voices) | a test is not an approval | corrected 26 Dec |
| Own wording rules not applied to own prompts four days later (MAGI-2, 31 Dec); found by a second agent, not by the author | search every prompt file for the banned words before a paid take (command in the standard, section 16.9) | written 1 Jan; not yet used |

## 8. Numbers to plan with
| Job | Time | Note |
|---|---|---|
| LTX-2.5 distilled, 5 s, 1280x704 | 56 s (96 GB card), 88 to 112 s (48 GB card) | 8 steps |
| LTX-2.5 full, two stages, 1920x1088 | 190 to 240 s for 3 to 4 s; 7 to 10 min for 5 s | 30 steps |
| LTX-2.5 distilled + clay guide | 150 to 245 s | shared card |
| MAGI-2 preview, 10 s, 896x512 | 987 to 1014 s | 50 steps; own finisher 1098 s more, unusable |
| SeedVR2 7B, 8 s to 1088x1904 | about 3.5 min | 96 GB card |
| Wan 2.2, 81 frames, 1280x720 | 48 min at 40 steps | total failure at 20 steps |
| Qwen-Image-Edit-2511, one picture | 170 to 220 s (30 steps, shared card); about 5 min (40 steps, RTX 6000 Ada) | |
| HiDream, one picture 2560x1440 | about 80 s | 50 steps |
| ACE-Step, one music piece | about 9 s plus 2 min loading | ComfyUI closed |
| Blender | 0.8 to 2.2 s a frame | processor |
| three.js previz, 121 frames | about 20 s | processor |
| New box until ready | MAGI-2 about 17 min; LTX full about 11 min for the model alone; all three stages of the studio box about 15 min | |

Prices paid per hour: $0.57 to $0.83 for a 48 GB card, $1.34 to $1.39 for a 96 GB card. Download traffic is extra on some hosts: about $12 to $13 per TB was seen, so 100 GB of models can cost more than the GPU time of a short test.

**Cost of a usable second (our arithmetic from the figures above, at $1.39 an hour).** MAGI-2: about 1000 s for a take of which 3 to 6 s are kept, so 170 to 330 s of card time, or 6 to 13 cents, per kept second. Full LTX, two stages: 190 to 240 s for a take of which 1 to 2 s are kept, so 95 to 240 s, or 4 to 9 cents; with the two-seed rule, twice that. The money is the same order. The wait is not: three MAGI-2 takes an hour against fifteen to eighteen LTX takes.

**Rentals on record, 25 Dec to 1 Jan:** $0.71, $3.42, $0.62, $1.90, $2.85 (self-audit), $1.18, $1.91 (lost hour, shared credit), about $1.20 (four landings), about $1.30, about $1.80, $1.65. Together about $18.50. At least four sessions have no cost line in the repository (16.3, 16.4, 16.5 and the first MAGI-2 dragon session), and for the New Year takes the record gives three figures without saying which takes each covers. The real total is higher and cannot be rebuilt from the repository.

## 9. Critical review of our own record
What was stale, contradictory or missing when the records were read together, and what this change corrected.

| # | Finding | Action |
|---|---|---|
| 1 | The standard's first line said "updated 2026-12-27"; its sections run to 1 Jan 2027 | corrected |
| 2 | Section 0 of the standard says "LTX-2.5 on a rented box for ALL generations" (owner, 29 Nov). Since then Wan 2.2 (27 Dec) and the MAGI-2 preview (31 Dec) were used on the owner's word, and the accepted New Year film is a MAGI-2 film | owner's text left as it is; section 1 now lists what was approved case by case. **Owner's decision needed:** is the MAGI-2 preview a standing second engine? |
| 3 | The engine table (section 1) named LTX as the only video engine and had no row for the full LTX, MAGI-2, SeedVR2 or Wan | rows added |
| 4 | Three different "defaults" for LTX stood side by side: distilled for every generation (section 1), full at 1536x864 "for every shot" (5 Dec note), full for hero shots only (section 11) | section 1 now gives one reading, marked as the agent's; note added to the 5 Dec record |
| 5 | Section 2 asks for "holds on the final frame" and moderate motion; section 16 says to cut before the clip runs empty and to give the end its own action | scope note added: the first is for calm product shots |
| 6 | The MAGI-2 note still called sharpness "the open problem" and proposed LTX; LTX failed that test and SeedVR2 solved it | corrected |
| 7 | The same note adopted "24 or 25 pictures a second only", and the accepted film runs at 12.5 | marked there as open, with the reason |
| 8 | The method table (section 15) showed MAGI-2 without SeedVR2 and Wan without our own results | rows updated |
| 9 | Section 12 still said a Wan trial "needs the owner's approval first"; the trial ran on 27 Dec, but on a swoop, never on an explosion | line updated |
| 10 | The wireframe note still listed the same-pipeline control as "NOT built; needed before the test"; a no-guide control ran on 26 Dec in test A | status line added there |
| 11 | The Higgsfield analysis note opens with "not yet piloted" and contains the pilot of the same day | header corrected |
| 12 | Section 4b asks for that analysis on every new render and every film going to the site. The sign-off files of the three films published on 25 Dec (portal, gearbox, ATP synthase) name only our own frame review | not changed; owner to decide whether the rule stays as written or is limited to AI-video shots. Private films are rightly never uploaded |
| 13 | `render/setup_full.sh` still installs the newest commits, a week after the gap was written down; the newer scripts fix every version | open work, free (section 10) |
| 14 | `render/studio_box/README.md` says "Not the RTX PRO 5000/6000 generation"; the full LTX, MAGI-2 and SeedVR2 all ran on that card | the line holds for the studio box's own pinned PyTorch (built for CUDA 12.6) only; the newer setups install their own versions. Noted here, README unchanged |
| 15 | "Better than LTX on two dragon shots" rests on five clips, one reviewer and no blind look; rough edit 3 has no verdict | wording kept, grade stated in 3.1 |
| 16 | Wan for explosions is still one presenter's score; our own Wan blast clips do not appear in the results | stated in 3.4 and the method table |
| 17 | At least four rentals have no cost line | stated in section 8 |
| 18 | `judge_vid.py` and the set of clips with known verdicts, planned on 5 Dec, are not in the repository | open work, free |
| 19 | The standard's sections are numbered out of order (7, 7b, 9, 10, 8, 11) | left alone: other files link to these numbers |
| 20 | **Found by a second agent on 1 Jan, missed here.** The MAGI-2 prompts of 31 Dec broke wording rules this review itself lists: "on a tripod" (turn 1, all three landings), "drops" and "with his full weight" (landings), "explode" (test A), and negatives against the owner's rule of 1 Dec: "no cut" (every take), "without turning", "without looking back" (test A). The private New Year prompts carry "no cut" and "explode" too, the two that made the accepted film included. None of the faults these rules predict (a tripod, a brick-like landing, a weak blast) was noted in the takes | scripts reworded by that agent and merged (`e66dcea`). The MAGI-2 note now names the commit of the text the takes were made with (`9a4988b`). **The new text has never been rendered.** A search command for every paid take is in the standard |
| 21 | The rule "never drops, never with his full weight, touch softly" is written as general. It rests on one rejected LTX film. On MAGI-2, landing 1 said "drops" after a described braking and the owner praised it; landings 2 and 3 carried both phrases, for the single heavy impact the owner asked for, and were not called brick-like | scope note added to the standard. Old text against new text with one seed is now part of test 3 (section 10) |
| 22 | This review said the number faded in "in all four text-only takes". There were five takes in which it had to form from the text: three from text alone, two from a start picture of the person. The results table also lacked the two throw takes, one of which is half of the accepted film | corrected here, in the standard and in the MAGI-2 note |
| 23 | `china_auto/cut_auto.py` (8 Dec) describes its clips as "MAGI-2 / Seedance". The job scripts beside it make them with MiniMax H3, and the repository holds no MAGI-2 vehicle clip, script or result. The line matters because H3 material has a territory licence | not changed: it is another agent's film folder. Owner to confirm which model made those clips. On the records we hold, MAGI-2 has never been tried on a product |

## 10. Open tests and decisions
**Tests** (each paid one needs the owner's yes; times and prices are our estimates from section 8):
| # | Test | Why | Cost |
|---|---|---|---|
| 1 | **Clay guide on one real client product**, geometry from official photos or CAD | the only open test that serves paid client work directly; open since 25 Dec while a dragon and a greeting film took the week | about one hour on a 48 GB card, under $1 |
| 2 | MAGI-2 at 25 pictures a second: a learned in-between model after SeedVR2, against ffmpeg | the one known fault of every MAGI-2 film. Pass: no torn wing and no doubled flag at full size in any picture of the fast beat. Read the model's licence before renting | rides on any SeedVR2 rental |
| 3 | MAGI-2 landing 3 (seed 1303): twice with the text it was made with (commit `9a4988b`), once with the reworded text of 1 Jan; then 30 and 40 steps against 50 | without a repeat, "the same take with one change" cannot be promised. Only after the repeat can the third clip show what the rewording did: one change at a time. 30 steps would cut a take from 17 to about 11 minutes | five clips (three at 50 steps, one each at 30 and 40), about $1.75 plus $0.60 loading |
| 4 | LTX: our clip length against the Duration Predictor's, same picture and seed | open since 31 Dec; may explain hanging and extra wing beats | two to four clips |
| 5 | MAGI-2 on one product shot | only if the owner wants it for client work: does it hold a label and a machine? | one or two clips |
| 6 | Wan 2.2 on one explosion against LTX with the chain-of-causes text | only when a client shot needs it | about one hour |
| 7 | HappyWan, two takes at 720p | only if the owner lifts "Vast only" and agrees to send four pictures to Alibaba | $1.65 |

**Free work:** fix the versions in `setup_full.sh`; build the set of clips with known verdicts and `judge_vid.py`; a second-box run of the repeat test when a box is rented anyway.

**Decisions that are the owner's:** the MAGI-2 preview as a standing second engine; sending the licence request to Sand AI; for the New Year film the person's written consent, the legal check on the lighter and the publishing approval; the verdict on dragon rough edit 3; the blind choices of tests A and D; the licence pages of the three unread LTX add-ons.

## 11. What is weak in this review
- It is built from our own records, most of them written by the agent whose judgement section 2 questions. No clip was watched again.
- A second agent read the same records within hours of the merge and found faults this review had missed (findings 20 to 23), among them that our own prompts broke rules the review lists. A review by the author of the records does not replace a second reader.
- Counts are as recorded. Where a record gives no count, none was added.
- The agent cannot hear; every statement about sound comes from a measurement.
- Prices are those paid on the day. Licences were read on the maker's pages on the dates given in each record; this is not legal advice.
- The owner's spoken verdicts are taken from the working session of 25 Dec to 1 Jan; only some are quoted in the repository.

## 12. Sources
**Our records** (all in `projects/b2b-studio/`): `VIDEO_STANDARD_PRACTICE.md`; `docs/MAGI2_RESEARCH_2026-12-31.md`; `docs/SANA_VIDEO_2.5_RESEARCH_2026-12-31.md`; `docs/LTX25_REPEATS_AND_CLIP_LENGTH_2026-12-31.md`; `docs/HAPPYWAN_RESEARCH_2026-12-29.md`; `docs/SELF_AUDIT_2026-12-27.md`; `docs/AI_FILM_TUTORIALS_LEARNINGS_PART3_2026-12-26.md` (S11 to S16, tests of 26 and 27 Dec, dragon); `docs/AI_FILM_TUTORIALS_LEARNINGS_PART2_2026-12-25.md` (S4 to S10); `docs/LTX25_VFX_TUTORIALS_LEARNINGS_2026-12-25.md` (S1 to S3); `docs/EXACT_3D_TO_AI_VIDEO_2026-12-25.md`; `docs/WIREFRAME_VIDEO_METHODOLOGY.md`; `docs/SYNTHETIC_VOICES_VOXCPM_2026-12-25.md`; `docs/VIDEO_PIPELINE_REVIEW_2026-12-22.md`; `docs/HIGGS_VIDEO_ANALYSIS_METHOD_2026-12-24.md`; `docs/VIDEO_WORKFLOW_TOOLKIT_2026-12-24.md`; `docs/METHOD_model_judging_2026-12-05.md`; `render/studio_box/README.md`.
**Scripts read:** `render/studio_box/magi_test/` (`setup.sh`, `files.txt`, `magi.py`, `magi_l2.py`, `magi_more.py`, `q.sh`), `nye_test/magi_nye.py`, `sharpen/seedvr2.sh`, `hero_test/*.txt`, `render/setup_full.sh`.

**Videos** (transcripts supplied by the owner; none watched): S1 to S16 with their links in the three tutorial records above; "MAGI-2 Is Out in ComfyUI!", https://www.youtube.com/watch?v=cWXka1ETJN0; SANA-Video 2.5, https://www.youtube.com/watch?v=Fk5kIYsPC84; LTX-2.5 repeats, https://www.youtube.com/watch?v=r_9dq5kt01w.

**Makers' pages** (read on the dates given in each record)
- M1. Sand AI, MAGI Model Community License v1.0, sections I.6, III.1, V.3. https://huggingface.co/sand-ai/MAGI-2/blob/main/LICENSE
- M2. Sand AI, MAGI-2 preview and its licence. https://huggingface.co/sand-ai/MAGI-2-preview ; https://github.com/SandAI-org/MAGI-2-preview/blob/main/LICENSE
- M3. colinb83, MAGI-2-preview-NVFP4, and node pack. https://huggingface.co/colinb83/MAGI-2-preview-NVFP4 ; https://github.com/Colnb83/comfyui-magi2-native
- M4. Lightricks, LTX-2.5 card, Layout-To-Render card, prompting guide, licence. https://huggingface.co/Lightricks/LTX-2.5 ; https://huggingface.co/Lightricks/LTX-2.5-22b-IC-LoRA-Layout-To-Render ; https://docs.ltx.io/open-source-model/usage-guides/prompting-guide ; https://github.com/Lightricks/LTX-2/blob/main/LICENSE-2_x
- M5. Alibaba Cloud, HappyWan API reference, prompt guide, prices, service terms: links in `HAPPYWAN_RESEARCH_2026-12-29.md`.
- M6. NVIDIA, SANA-Video 2.5 card and documentation. https://huggingface.co/Efficient-Large-Model/SANA-Video_2.5 ; https://nvlabs.github.io/Sana/docs/sana_video25/
- M7. Artificial Analysis, image to video list. https://artificialanalysis.ai/video/leaderboard/image-to-video

**Papers**
- P1. Jain R, Patel M, et al. MechVerse: Evaluating Physical Motion Consistency in Video Generation Models. 2026. https://doi.org/10.48550/arXiv.2605.14843
- P2. Guo X, Huo J, et al. Text-to-Image Diffusion Models Cannot Count, and Prompt Refinement Cannot Help. 2025. https://doi.org/10.48550/arXiv.2503.06884
- P3. Cohen-Bar D, Sobol I, et al. RealMaster: Lifting Rendered Scenes into Photorealistic Video. 2026. https://doi.org/10.48550/arXiv.2603.23462
- P4. Chen J, Chen M, et al. Video Models as Native 4D Renderers. 2026. https://doi.org/10.48550/arXiv.2608.00094
- P5. Clopper CJ, Pearson ES. The use of confidence or fiducial limits illustrated in the case of the binomial. *Biometrika* 1934;26(4):404-413. https://doi.org/10.1093/biomet/26.4.404 (record checked at Crossref on 1 Jan 2027; the ranges in section 2 were computed by us with this method).
- P6. KleinHeerenbrink M, France LA, Brighton CH, Taylor GK. Optimization of avian perching manoeuvres. *Nature* 2022;607(7917):91-96. https://doi.org/10.1038/s41586-022-04861-4 (record checked at Crossref on 1 Jan 2027; only the abstract, p. 91, was read).
For P1 to P4 the abstracts were checked on 25 Dec 2026; the figures quoted from them in our records come from research agents' reading of the papers.
