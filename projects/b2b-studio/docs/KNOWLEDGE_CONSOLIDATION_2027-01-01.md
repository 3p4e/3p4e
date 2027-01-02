# Knowledge consolidation: models, methods, fixes and workarounds (1 Jan 2027)

Asked for by the owner on 1 Jan 2027: one in-depth review of everything tested and learned from 25 Dec 2026 to 1 Jan 2027, for all models and for MAGI-2 above all, with every method, fix and workaround from the tutorials and from our own tests.

**What this file is.** A review of the evidence and one place to look things up. The rule book stays `VIDEO_STANDARD_PRACTICE.md`; owner rules there and in the repository `CLAUDE.md` win over every line here.
**How it was made.** Every record in section 12 and the scripts listed there were read again in full on 1 Jan 2027. No clip was watched again and nothing new was rendered. Section 9 lists the disagreements that were found; the list is not complete. The limits of this review are in section 11.
**Corrected the same day.** A second agent read these records on 1 Jan 2027 and found faults this review had missed. They are findings 20 to 23 in section 9; the lines they touch are corrected below.
**Audited on 2 Jan 2027.** Eight separate agents checked this review, the standard and the MAGI-2 note against the scripts, the other records, the makers' pages and the session log. Six others then tried to knock their findings down. What survived was corrected below and in the files it concerns. Six fresh agents then checked the result: five the corrected lines, one the three documents as a whole. The outcome is finding 24, its limits are in section 11.

## 1. The short version
1. **The first picture decides the clip.** In the ten portal shots a faulty start picture gave a faulty clip. A good one is needed but not enough: shot 3 grew a second air pipe and needed another clip seed. A place, a person or a prop that is not in the start picture gets invented. Approve pictures before clips.
2. **Living movement comes from the video model.** Hand-made 3D movement was rejected as robotic. A 3D guide is for camera paths and rigid things. A picture in the middle of a shot makes a creature pose there.
3. **One clip, one or two actions.** LTX: 3 to 4 s. MAGI-2 runs 10 s, but the last of four exact actions was dropped in both takes.
4. **Exact things are never redrawn.** The real Blender object over an AI background is the only route that kept the gearbox and ATP synthase true.
5. **On LTX, text alone does not hold the camera.** With a grey guide the planned path was right in 18 of 18 clips, without one in 0 of 6; a camera told to stand still drifted in at least 2 of 4. The place held in 8 of 8 clips whose text asked for a camera in one spot and named what stays (these clips were also shorter, with fewer actions, than those that lost the place).
6. **Words put things into the picture.** "Tripod", "50 mm lens", "crown", "low golden sun" and "round lamps" each drew the object or the wrong light: the first two in our own LTX clips, the other three in our own start, end and design pictures; a presenter reports the same for "traffic light glow" (S11). Name only what the camera should see.
7. **Write the cause, the effect, and what stays afterwards.** "Explodes" gave a little dust; the chain of causes gave a real collapse. Damage healed in one of two LTX takes and fire started early in two MAGI-2 takes: write what stays and what starts dark.
8. **Four tools, four jobs.** MAGI-2 preview moved the dragon better than LTX did (five clips, our own view, not blind). LTX-2.5 gives the most takes per hour and the exact end picture. SeedVR2 sharpens. Blender is exact. Details: section 3; which one for which shot: section 4.
9. **A clip is judged in motion.** The agent's verdicts from still pictures were overturned by the owner again and again (section 2).
10. **Most of our rules rest on one to six clips.** "3 of 3" still allows a true rate of 29 %. They are working rules, to be confirmed by the next clip.
11. **Licence, consent and rights come before the rental.** MAGI-2 full is closed to us by its licence. H3, and SANA few-step which we treat as H3 material, are limited by territory, and H3 is parked by the owner. HappyWan is hosted only and waits for the owner to lift "Vast only". The New Year film waits for consent.
12. **Rendering costs cents; attention costs days.** A usable second costs about the same on MAGI-2 and on the full LTX (section 8). What differs is the wait: 17 minutes a take against 3 to 4.

## 2. How strong is the evidence
| Grade | Meaning | Examples |
|---|---|---|
| **O** | the owner saw it move and gave a verdict | rejected: the 3D dragon, the first dragon film, the swoop from pasted pictures, the number that fades in, three throw takes; accepted: the corrected throw take, the New Year film as it is; "Bravo" after the first MAGI-2 clips (31 Dec) |
| **T+** | own test, counted over eight clips or more | guide against no guide; stop line; the four routes for exact objects; ten portal shots |
| **T1** | own test, one to six clips, judged by the agent from stills | every MAGI-2 prompt lesson; the Wan swoop; the SeedVR2 comparison |
| **M** | maker's own page: card, licence, guide, code | sizes, frame counts, licences, prices |
| **S** | said or shown by a presenter; transcript read, video not watched | S1 to S16 and the three later videos (MAGI-2, SANA, LTX repeats) |
| **P** | published paper | MechVerse, T2ICountBench, RealMaster, DAR; the perching study |

**What a small count can carry.** Exact 95 % range of the true rate (Clopper and Pearson 1934 [P5]):

| Seen | True rate could be | Seen | True rate could be |
|---|---|---|---|
| 3 of 3 | 29 to 100 % | 18 of 18 | 81 to 100 % |
| 4 of 4 | 40 to 100 % | 0 of 6 | 0 to 46 % |
| 6 of 6 | 54 to 100 % | 2 of 12 | 2 to 48 % |
| 10 of 10 | 69 to 100 % | 4 of 5 | 28 to 99.5 % |

**Reading our record with this**
- **Strong enough to act on:** guide against no guide (18 of 18 against 0 of 6: the ranges do not meet, but they assume independent clips; these were two shots of one scene on LTX distilled, judged from four stills a clip); the exact-object routes (gearbox shape scores, which repeat over three seeds: 0.46, 0.44, 0.47 without a guide, 0.87 three times with it, and 0.94 and 0.93 for the Blender object over two AI backgrounds; on ATP synthase the guide failed narrowly, 0.84 to 0.85); every owner verdict.
- **A direction only:** everything with two to four clips per version. That is most of sections 13, 15 and 16 of the standard.
- **One clip:** nearly every MAGI-2 prompt lesson. "His neck keeps its length" worked once and failed once.
- **Who judged:** the agent, from stills at 8 pictures a second or fewer, in almost every test. The owner's blind choice for tests A and D of 26 Dec is still open.
- **Comparisons that changed more than one thing:** MAGI-2 against LTX on the dragon (same start pictures, but other length, size, prompt form; not blind); Wan at 40 against 20 steps (also another seed); the tutorial's "name the anatomy" (words and seed changed together); every before-and-after pair of our own MAGI-2 takes, in sections 3.1 and 6 too (a new text always came with a new seed or a new start picture).
- **The owner's eye against the agent's.** Between 26 Dec and 1 Jan the owner rejected, after seeing it move, work the agent had sent as good or usable: the 3D dragon, the staging of the portal, the first film, the swoop, the "2027" reveal, the throw (three rounds). The agent's "best so far" is a candidate, never a result.
- **Tutorials.** Nineteen videos were read as transcripts; none was watched (YouTube blocks our machine; for S1 to S3 the owner also decided on 25 Dec to skip the frame check). Six were sponsored or paid by a seller of the tool shown (S2, S6, S11, S13, S14, S16) and five more promote the maker or an offer (S1, S5, S9, S10, S12); S3 is independent but has one judge and two seeds. Of eleven tutorial ideas tested on LTX on 26 and 27 Dec, three gave no gain or lost outright (size by comparison, the long push-in text, "how it was filmed" style words) and three held only in part (the look block put camera lenses on the table; plain boxes left grey blocks in the final picture; changing the picture alone stopped the car in 1 of 4 clips, picture and exact text together in 4 of 4). In the night test, naming the lights gave no gain over "it is night".
- **Ranking lists** (Artificial Analysis) rank the hosted full models with general viewers. The MAGI-2 preview and the 4-bit packs are not in those numbers, and no list tests creatures.

## 3. Model sheets
### 3.1 MAGI-2 preview (Sand AI): our best mover on the dragon so far
**What we ran**
| Item | Value | Grade |
|---|---|---|
| Maker, release, size | Sand AI, August 2026, 114B | M |
| Licence | Apache 2.0 (licence file read in the maker's code repository). Its sound decoder has its own licence; we leave it out | M |
| What we load | community 4-bit pack `colinb83/MAGI-2-preview-NVFP4`, text reader from `sand-ai/MAGI-2-preview`, node pack `Colnb83/comfyui-magi2-native` at `dc3b745`, ComfyUI at `77a66bf`, PyTorch 2.14.1 for CUDA 13.0. Repository revisions are fixed and every large file is checked by sha256 (`render/studio_box/magi_test/files.txt`, `setup.sh`) | own scripts |
| Box | one 96 GB card (RTX PRO 6000), driver 580 or newer, free RAM by the pack's own figures: about 10 GB with our setting (text reader on the card), about 64 GB in its default mode; more RAM makes loading faster, no partial offload. Download: 72 GB model, 13.5 GB finisher, 56 GB text reader, 2.8 GB VAE | M, own run |
| Settings | 896x512 (the size in `magi.py`) or 512x896 (private New Year files), 12.5 pictures a second, 10 s, 50 steps (the maker's setting is 100, about 32 min a clip; not tried by us), UniPC sampler, guidance 5.0, shift 7.0, the pack's default negative text (`magi.py`) | own run |
| Inputs | text, a seed, and one picture. The picture is a reference, fitted with bars; it is not an exact first frame. No last picture | M, own run |
| Time | 987 to 1014 s per clip on the five dragon takes, 981 to 1032 s on four New Year takes (session log): the 50 steps at 19 to 20 s each take almost all of it; the rest is reading the prompt, decoding and saving. A new box is ready after about 17 min | own run |
| Cost | about $0.39 per clip at $1.39 an hour; loading about $0.60: 17 min of box time ($0.39) and about $0.20 of paid download traffic in Japan (about $0.40 in Singapore) | own run; session log, 31 Dec |
| Its own 1080p finish | 5 more steps at 1920x1088 and 25 pictures a second, 1098 s more. **Not usable:** knitted texture on scales, stones and city, white strip on the right edge | own run |
| Prompt text | turns 1 and 2, landings 1 to 3 and test A were made with the text on main up to commit `9a4988b`; the other New Year takes used private prompt files that are not in the repository. Both broke several of our own wording rules (section 9, finding 20). The scripts were reworded on 1 Jan 2027 (`magi_nye.py` in three more places on 2 Jan); **no take has been made with the new text** | own scripts |

**What it did well**
| Strength | Seen in | Grade |
|---|---|---|
| Flight of a creature over 10 s with the body whole (both turns), and landings that stay one dragon (all three, though the neck grew in two); judged better than our LTX turn and landing | two turns, three landings | T1, not blind; O: "Bravo" after turn 1 and landing 1 only (session log, 31 Dec) |
| A written change is followed at the first try: "one single impact", "the crater and the cracks stay", "comes back flying to the right" (he does, from about 4 to 7.5 s, then he turns into the camera) | one clip each | T1 |
| Readable numbers from text alone: "2026" and "2027" | tests A and B, text only | T1 |
| A whole story in one uncut shot: throw, fire trail, blast, shrapnel, number, pull-back | test B, two takes | T1 |
| Corrections by text work: four faults named after take 1 were gone in take 2 (she turned round, trail burned early, weak throw, person too small at the end) | one pair of takes, the seed changed too (2711, 2712); a few red glints on the trail were left | T1 |
| A person's face holds from a close start picture | three clips | T1; O accepted the film |

**Where it fails, and what we do about it**
| Fault | Seen in | Workaround |
|---|---|---|
| Always 10 s, and the last 3 to 4 s stand still | landings 1 and 2; both texts told him to stand there for the last 4 to 5.5 s, with a head movement | give the last seconds one clear movement ("slowly raises his head and looks up" worked in landing 3, one take); plan to keep 3 to 6 s |
| 12.5 pictures a second looks slightly choppy | every clip; an accepted fault of the New Year film | **not solved.** ffmpeg in-between pictures were fine in the turn but tore the wings and doubled the flag in the landing. A learned in-between model is untested (section 10) |
| Small picture; its own finisher was unusable at 1920x1088 (1280x720 not tried) | one try (turn 1) | SeedVR2 7B on the approved take (3.5) |
| No last picture: no sure end pose, no matched hand-over to the next shot | this pack | join in the edit (flash join, or cut closer where both takes do the same thing); use LTX when the end must be exact |
| Invents another place when the camera leaves the start picture | turn 2: flat city, orange light and a second flag tower from 3.5 to 6.5 s (the prompt asked for one fixed camera and for a turning camera at once) | keep the action inside the start picture, or cut those seconds |
| "Fixed camera" is obeyed in landings, not in long flight | turn 1 only; turn 2 cannot be counted, its text asked for a fixed and a turning camera at once | accept a following camera for flight; before the turn 2 text is used again, take "one fixed camera" out of that text only (it stands in the shared list `KEEP` of `magi.py`, which the landings use too) |
| Proportions drift: the neck grows | landing 1; landing 3 from about 2.5 s | cut before it shows; take the close shot from another clip |
| Colour drifts: pale wings | turn 1; turn 2 from 2.5 to 6 s | state the colour "from both sides in sun and in shade"; helped in part |
| Effect late or from nowhere | stones about 0.5 s after touchdown; round boulders from nowhere | not solved: "in the same instant" stood in both texts and held in landing 2 only. Naming small pieces and their path gave small stones in landing 3 (one take). Cut around it |
| Touches down twice | landing 1 | "one single impact: all four feet hit the wall together", "the feet stay planted" |
| A readable number fades in like a sign instead of bursting out | all five takes in which the number had to form from the text (three from text alone, two from a start picture of the person); O rejected | start a second clip from a picture in which the number already explodes |
| The last of several exact actions is dropped | fire trail missing in both four-action takes (2714, 2715) | one action per clip for hand work |
| Small hand action: the lighter never opens, or pops open within a frame or two | 2714 and 2715 | not tried yet: prop large in the start picture, one action per shot |
| A throw goes the wrong way, or happens twice | three throw rounds; O rejected | direction step by step (the take with it, which also had another seed, had the right direction but a large wind-up); "one swing, one lighter leaves the open hand, the hand comes down and stays" |
| The flame goes out at the release and relights | the accepted take | not solved |
| A face far from the camera is soft; it can smear just before a bright flash | joined film | closer start picture; cut before the smear starts (it began about 0.15 s before the flash) |
| 17 minutes a take | every take | grey previz first; stop a running take as soon as the one before it shows a prompt fault |
| A hot machine more than doubles the time | Singapore box: 47 s a step | read clock and temperature in the first 2 to 3 minutes; change the machine |

**How we write its prompt.** The model reads a structured caption; the form comes from the maker's own prompt file inside the pack (`vendor/magi2/inference/prompt_enhancement/prompts/i2v.md`). Our working version is in `magi_test/magi.py` (function `cap`) and `nye_test/magi_nye.py`. The form has eleven fields: the first four below, `narrative_and_emotional_design` and `audio_design` sit inside `global_caption`, the other five beside it.
| Field | What we put there |
|---|---|
| `core_caption` | one sentence with the whole action, opening "Starting from the first frame, ..." |
| `format_and_structure` | "10-second live-action shot ..., one continuous take, chronological" |
| `visual_design` | how it was filmed: light source and what it falls on, matte surfaces, natural motion blur |
| `continuity_requirements` | what must stay the same: head, horns, neck length, wing shape, colours, size; "exactly two wings, four legs, one tail"; towers and walls keep their place; one continuous take |
| `reference_bank` | the subject with its anatomy named, the place, and a line for the first frame |
| `shot_timeline` | blocks with times. Each block: action and physics, **the background's own motion**, camera with the shot size |
| `visible_text` | the words that must be readable, and when |
| `generation_requirements` | "in motion from the first frame"; weight and momentum; natural joints |
| `narrative_and_emotional_design`, `audio_design`, `audio_event_timeline` | one line of mood; one short line of sound; an empty list, because we leave the sound out |
Rules that came out of our takes: repeat the body direction in every time block; state the starting condition of anything that changes ("dark and unlit", "only at this moment ... catches fire"); give the end size as a share of the picture height; write one impact, damage that stays, and an action for the last seconds.

**Working order (came out of the New Year film, for the next film of this kind; not yet used from start to end):** grey previz, free, approved by the owner; start pictures, approved by the owner; one take per action, stopped at the first prompt fault; the owner approves the small take; SeedVR2 on approved takes only; join in overexposure; own music fitted to the hits, then the outro; `qa_gate.py` with the faults written down.

**What we do not know about it**
1. Is a take repeatable with the same seed? It was never run twice. By default small differences are to be expected (pack README: about 0.8 % at one model output). The maker's switch `MAGI2_DETERMINISTIC=1` is meant to remove them at some cost in speed; our pack reads it, we have not tried it.
2. Is 50 as good as the maker's own setting of 100 steps, and are 30 or 40 as good as 50? Only the script of landing 2 (`magi_l2.py`) refuses fewer than 30; `magi.py` and `magi_more.py` take any number. The 30 is a floor we set ourselves from the tutorial's warning about the 6-step shortcut. Never compared.
3. Does a learned in-between model give clean 25 pictures a second?
4. Does it hold a product, a label or a machine? Every MAGI-2 clip of ours shows a creature, or a person with fire.
5. How long will the community pack stay online? We hold no copy of the 144 GB of weights; fixed revisions help only while the repositories exist.
6. The full model's quality: untested by choice (3.2).

### 3.2 MAGI-2 full: off limits
Released 28 Dec 2026, 482B. Its licence counts as commercial any use by a for-profit organisation, "including internal technology selection", tests, demonstrations and promotion, and it covers the films too [M1]. **Not used and not tested** until the maker permits it in writing; the draft request in `MAGI2_RESEARCH_2026-12-31.md` has not been sent. Its list place (seventh, best open model, read 29 Dec) is for the hosted full model and says nothing about the preview we run.

### 3.3 LTX-2.5 (Lightricks): the workhorse
| Version | Settings | Time measured | Use |
|---|---|---|---|
| distilled (int8 in ComfyUI, or bf16) | 8 steps, guidance 1 | 56 s per 5 s clip on an RTX PRO 6000 96 GB; 88 to 112 s on an RTX 6000 Ada 48 GB at 1280x704; 123.5 s on Modal (L40S) | tests, previews, calm bulk shots; every guided shot so far |
| full ("dev", bf16), one stage | 30 steps, guidance 3.5 | bf16, 5 s clip, speed test of 5 Dec: 1920x1088 6.6 min, 1536x864 3.6 min, 1280x704 2.8 min. (The older int8 file of the full model took 256 to 280 s at 1280x704 on 1 Dec) | hero shots. **Never under 30 steps:** 20 steps smeared the moving car |
| full, the maker's two-stage script `ti2vid_two_stages` | 1920x1088, 30 steps, pictures at any frame with a strength | 73 to 97 frames in 190 to 240 s; 121 frames in 7 to 10 min; 11 min to load the model | creatures (so far only the dragon; not tried with a person): start picture, and a last picture when the end pose must be sure |

- **Sizes:** one stage needs both sides divisible by 32; two stages and Layout-To-Render need 64. Safe for both: 1280x704, 704x1280, 1920x1088. 1536x864 is one-stage only; 1280x720 fits neither. Frames are 8n+1 (73, 97, 121) [M].
- **Prompt:** literal, in time order, up to 200 words [M]; positive wording (owner rule); rules in section 5.3.
- **Licence:** LTX-2.x Community Licence: free under $10M yearly revenue, worldwide, gated; a clip must be clearly called AI-generated wherever it is shown, and provenance marks and metadata must stay; handing a fine-tune to a client may need a paid licence [M]. The add-ons sit behind the maker's licence page: accepted by the owner on 26 Dec for Alpha Gen and Day-To-Night; for Layout-To-Render only one note says so (`projects/az/README.md`, 8 Dec) and the owner's confirmation is open (section 10); not accepted for Water-Simulation and Clean-Plate (record of 27 Dec), nor for the Pixel-Spatial-Upscaler (it came up in the sharpness work of 1 Jan and is in no earlier record). Our scripts load the main model and Layout-To-Render from open copies (`render/setup_full.sh`, `render/studio_box/exact_test/models.lock`); the same licence applies.
- **Repeatability:** the same job twice gave 121 identical frames on one box (`render/clean_box`), with the distilled int8 file in ComfyUI. For the full model no repeat is on record. A second box is untested, and `render/setup_full.sh` still installs the newest commits.

**Add-ons and side uses**
| Add-on | Job | Our result | Limits |
|---|---|---|---|
| Layout-To-Render at 1.0 | follows a grey clay video | path and camera right in 10 of 10 portal shots and 18 of 18 test clips; gearbox shape 0.87 (true film 0.92, without guide 0.46) | copies the shapes it gets; **holds shape, not colour** (a second red segment in 3 of 3 guided ATP clips); ATP synthase failed narrowly even with the guide (0.85 against 0.90 for the true film); a living creature was not tried (HappyWan's guide warns of a stiff result when the figure's movement in the guide is not complete) |
| Alpha Gen | cut-out of the main subject | right subject in 6 of 6; curls, glass and dust kept | chooses the subject itself; light rim, small holes in hair, hard lower edge; up to 145 frames, 8n+1, at film size, empty prompt |
| Day-To-Night | night version of a finished clip | camera, car and colour held in 3 of 3 | adds small lamps; weaker beam than a repainted start picture; the card asks for the full model, we ran the distilled one |
| Duration Predictor | suggests the clip length from the text | **not run by us** | sees only the text, never the picture |
| Sound to picture | the mouth follows a voice file | 200 to 228 s per 5 to 6 s clip on a shared card (25 Dec). Earlier run, 3-4 Dec: seven clips of 3.0 to 5.7 s at about 1 min each on a 48 GB A6000, same small model and size (`projects/park-god/PRODUCTION_LOG.md` in the repository root) | speech only when a customer asks |
| x2 enlarger with full second stage | larger picture | **changed the person and the prop** | never on real people |
| Detail pass over a finished clip (noise 0.42, 0.63, 0.80) | sharper picture | almost no gain | use SeedVR2 |

**How its pictures behave (own tests, T1 unless counted)**
- Start picture only: the best action; the end is free (the dragon slid off the wall).
- Start and last picture: a sure end pose and no hanging; the last 1 to 2 s are almost still.
- A picture in the middle: the creature poses there, at strength 1.0, 0.6 and 0.4 alike.
- Several pictures along a path: a second creature, hovering, a double landing, or "a stiff model enlarging in size" when the pictures are scaled copies of one pose (O).
- Size between pictures may grow by about 1.6 times per step at most (a working figure from one failed clip, L1 in 16.2).
- As soon as the camera leaves the start picture the place is invented (same in Wan and MAGI-2).

**Weak spots:** hands and small objects, faces appearing in objects, liquids and pouring, readable text, the number of gears, fast spins and turns, the word "explodes", and, by the owner's handover of 31 Dec, a written number that changes inside one shot (not tested again here).

### 3.4 Wan 2.2 (Alibaba, open): second model, rarely worth its time
- **Licence:** Apache 2.0, for the picture-to-video weights (M8) and for the VACE-Fun A14B version [M]. No official open weights newer than 2.2 were found.
- **Own results.** Swoop, one start picture: 48 min for 81 frames at 1280x720 and 40 steps gave a real dive and turn with the body whole, but round towers and a sunny sky from 3 s and a wing through the wall; 24 min at 20 steps (other seed) failed completely after 0.8 s. VACE-Fun, run only in the fast version (4-step add-on, 8 steps, guidance 1), kept the gearbox shape with an edge guide (0.94) but recoloured it and once invented a whole room; with a depth guide it failed on ATP synthase (0.78 and 0.79); edges were not tried there. 370 to 530 s per clip of 81 frames on a shared 48 GB card.
- **Against LTX:** about 7 times slower at full steps, although LTX made the larger picture (48 min at 1280x720 against 7 min at 1920x1088, 2.3 times as many pixels). Against the one-stage LTX time at 1280x704 (2.8 min, 5 Dec) it is about 17 times. S3 scored Wan higher for an explosion (9 to 6) and for assembly (9 to 7), with one judge, two seeds and fast low-step versions. **We never ran Wan on an explosion:** the two Wan blast clips planned for 27 Dec do not appear in the results.
- **Use:** only when a shot still fails on LTX after the method is fixed, or when a comparison is the goal. One model per rental: loading both took 27 minutes.

### 3.5 SeedVR2 7B: the sharpener
- **What we run:** `numz/ComfyUI-SeedVR2_VideoUpscaler` at a fixed commit, Apache 2.0 (M8), models checked by sha256, 17 GB to download: `render/studio_box/sharpen/seedvr2.sh IN.mp4 OUT.mp4 [short side]` (batch 41, overlap 3, lab colour correction).
- **Result (1 Jan 2027):** 512x896 to 1088x1904; face, prop and movement kept; eyes, hair, jewellery and fabric crisper, in the explosion too. 8 s took about 3.5 min on an RTX PRO 6000. On 5 Dec: 1280x704 to 1080p in 2.7 min per 5 s clip. Grade T1, compared on 1:1 crops (crops and explosion: session log, 1 Jan); the owner accepted the film made with it.
- **Limits:** it does not change the number of pictures a second. It is a model that adds detail, so compare every face with the approved small take at full size. The maker warns of occasional oversharpening on fairly clean AI clips such as 720p, and of weakness on very large motions: check both on every pass.

### 3.6 Looked at, not used
| Model | Why not | Kept from it |
|---|---|---|
| SANA-Video 2.5 (NVIDIA, 16B) | the fast version was trained with MiniMax H3 and NVIDIA's own pages disagree on its licence: treat it and its clips as H3 material; about level with LTX distilled on 5 s clips at 8 steps (5.0 against 5.3 s), 2.9 s at 4 steps, 1.4 times faster on 15 s clips (the maker's own figures); in one person's blind test it won 5 of 20 pairs against H3 and was weak at action | compare blind, in motion; check the licence of a distilled model's teacher |
| HappyWan (Alibaba) | closed, hosted only (in Frankfurt $0.083 a second at 720p and $0.165 at 1080p, in Singapore $0.10 and $0.20; reference videos are billed too); no seed; clips from the console trial are for judging the model only: no commercial use, and not to be given to any third party; needs the owner to lift "Vast only" | its prompt rules, used for LTX (5.3); directing lessons of S5 |
| MiniMax H3, pi-H3 | licence excludes EU, UK, USA, South Korea: never on open YouTube or social media, never through the relay in Germany; on our own pages at most behind the country block, and whether even that holds is the owner's decision (section 10) | parked; one presenter measured pi-H3 at 4 steps 14 times faster than H3 at 20 steps (S8); it carries the same licence |
| Muse Video 2, Seedance, Kling | hosted and paid; excluded by the owner unless asked | directing lessons of S9, S11, S12, S14 |
| Cosmos3-Nano | third choice for guided exact objects; never needed | |
| Kandinsky 6.0 Pro | 30 min per clip in the 5 Dec test | |
| Free generator sites (S4, S16) | nobody says who holds the uploaded pictures or what rights the result has; two of the offers are LTX-2.5, which we run ourselves, and H3 | |

### 3.7 Picture models
| Model | Job | What we learned |
|---|---|---|
| The owner's Gemini pictures | creature poses, start and last pictures, real-person start pictures | the best source for poses. Edit every picture of a shot from ONE base picture: one such set (three comparisons) matched in 1,565 to 2,217 points, a set from another master in 4 (`hero_test/keyframe_match.py`). A new chat for each picture, with only the named picture attached, is our advice; its effect was not measured |
| Qwen-Image-Edit-2511 (Apache 2.0) | repaint a 3D frame as a photo; small repairs; official product photo into a scene | 30 to 40 steps, guidance 4; from the 3D frame at strength 0.95 (retry with a new seed at 0.92 to 0.93). With the fp8 file: 170 to 220 s per 1280x704 picture at 30 steps on a shared card; about 5 min at 40 steps on an RTX 6000 Ada (picture size not recorded; the script's default is 1664x944). **Fails at creature poses** (six banked-turn pictures rejected). One outside test found edges moved by about 8 pixels |
| Qwen-Image-2512, text only | blank-page creature design | 40 steps, 1664x928. Every design traced from our 3D dragon stayed a small lizard |
| HiDream-O1-Image, full, 50 steps (MIT) | new photoreal scenes and backgrounds | about 80 s per 2560x1440 picture. Adds people, lettering and windows; drew an impossible gearbox; faint square blocks on plain walls. **Backgrounds only, never a mechanism** |
| Ming-Image-0.2-Design (MIT) | clean product hero shots | won the perfume shot on 5 Dec; speed not measured |
| Higgsfield Soul ID, Seedream 5.5 | likeness, AZ project only | owner's exception of 1 Dec; the identity goes into the first frame |
| Not allowed for commercial work | Qwen-Image-2.1, FLUX.2 dev and klein 9B | non-commercial or paid licence |

### 3.8 Exact 3D and previews
- **Blender 5.3.1** (`render/blender`): the final picture when every part must be exact. On the rented 48 GB box 0.8 s a frame for the ATP film (graphics card) and about 2.2 s for the gearbox (processor); on our own 4 processor cores about 40 s and about 19 s. `passes.py` makes clay, edges, depth, part map and the object on transparent; `geometry_check.py` measures the share of true edges in a clip.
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
| The owner's eye, in motion | everything that matters | costs the owner's time: send only what passes (raw tests: section 5.9) |
| `tools/qa_gate.py` | retired films, a sign-off for the exact file (always needed), an earlier grade F of that film (blocks until the fix is named and graded again), one picture track and one sound track, picture from the first to the last moment, both readable, size, length, black, frozen and silent stretches, peak, the gold button of the end card on the last picture, speech (only where silero-vad is installed; otherwise the line says NOT RUN, counts as passed at preview and blocks at publish) | dips in the music, hiss loud enough to hear where music should be, sound on one side only, a voice whose left and right cancel each other out, which model made the film (licence), consent, whether the film is good |
| NIM judges (5 Dec) | hard defects in still pictures: both known ones, in all 8 readings (2 pictures, 2 judges, 2 orders); on clips the same two judges graded the deployed films from 5 Dec on (`tools/vqa`, tried first on four films with known faults): cf_wine_6 got an F for its fused hands; the pouring film (cf_wine_1), which the owner later rejected, is not among the films they flagged, so they passed it or never graded it; no hit rate is on record | taste: their ranking moved when only the order changed. `judge_vid.py`, named then as next to build, is not in the repository |
| Higgsfield precision analysis | liquids and physics (caught 2 of 3 shots that we had marked; only one of the three, the pouring film, is a fault the owner confirmed) | "who holds this": missed a bottle rising with no hand. Public films only. A CLEAN never clears a shot |
| `geometry_check.py` | true edges in the right place | an added part, a wrong colour, a false rotation |
| `ab_test.py` score | sideways camera moves | a camera that turns with the subject (shot 3 scored −0.25 against its own plan) |
| `keyframe_match.py` | whether two pictures show the same place | whether the pose is right |

## 4. Which route for which shot
| The shot needs | Route | Evidence |
|---|---|---|
| Every part exact: gearbox, molecule, client CAD | Blender final picture, or the Blender object over an AI background | T+: gearbox 0.94 and 0.93, ATP synthase 0.92 and 0.91; the true films score 0.92 and 0.90 |
| An exact camera path, rigid subject | grey clay guide + LTX Layout-To-Render at 1.0, repainted first frame | T+: 10 of 10, 18 of 18 |
| Calm product, food, atmosphere | start picture + text, LTX distilled; the full model for the one or two hero shots | in use since November |
| Creature flight, landing, a long body action | MAGI-2 preview from one start picture, each time with the owner's yes; keep 3 to 6 s; SeedVR2 (not yet tried on a creature) | T1, O |
| A short quick creature shot, or an end pose that must be exact | LTX full, two stages, 3 to 4 s, start picture and, for the end, a last picture; two seeds | T1 |
| A readable number that changes (words and signs untried) | MAGI-2, each time with the owner's yes. Formed inside the shot, the new number came as a sign in five of five takes and the owner rejected it: make it as a second clip from a picture of the burst | T1, O |
| Explosion, collapse | chain of causes. LTX did a rock face; MAGI-2 did a number blast. Wan untested by us | T1 |
| Crowd or horde | LTX: the open portal as start picture, short text, no last picture. The dragons came out small as birds; large ones near the camera, placed as pictures, are an idea without a clip | T1 for the route, film rejected |
| Night version of a finished daylight film | Day-To-Night add-on; check the product for added lamps | T1: 3 of 3 |
| A real logo or label behind a moving subject | Alpha Gen cut-out, real file laid behind | T1: 6 of 6 |
| A small hand action with a prop | one action per shot, prop large in the start picture (not tried yet); otherwise cut around it | advice: not tested; the fault: T1, two takes |
| A real person | only with that person's written consent, asked for when the photos arrive; the face comes from a close start picture; SeedVR2 to sharpen, never the LTX enlarger | O; standard, section 16.9 |
| A spoken customer version | voice file first, then LTX sound to picture | T1 |
| Sharper or larger | SeedVR2 7B | T1 |
| Map, diagram, line-drawn explainer | code animation | S10, untried |

## 5. Methods
### 5.1 Order of work
1. Story settled; look block written. 2. Route per shot (section 4). 3. A real place from map and photos; plan view to the owner. 4. Grey previz of the whole film with its cuts, approved. 5. Start pictures on one strip, approved. 6. One shot made and approved before a second is started. 7. Takes: one or two for a normal shot, two seeds for LTX creature shots, one take per action on MAGI-2. 8. Choice in motion, blind when versions are compared. 9. Hard trimming to the clean seconds. 10. Sharpen the approved takes only. 11. Music fitted to the hits, outro. 12. Watch the whole film in motion, listen, run the gate.
No music and no outro before the owner has approved the shots. No second shot before the first is approved.

### 5.2 Pictures
- Locations first and empty, with room where the action happens and one shared light for the film.
- One picture, one job: place, person or product.
- All pictures of one shot come from ONE base picture; make the last picture by editing the first, then line both up in size and place (`queue_test/line.py`, `tower.py`).
- Our own creature stands in the first picture; add a last picture when the end pose must be sure. A named second character needs its own picture.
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
| Effects as a chain of causes; never "explodes" | S14; test X, 2 of 2 with the chain, 2 of 2 little dust with "explodes"; all 4 clips sorted correctly, blind | T1 |
| A feeling as steps in order (reads, frowns, stops, understands, smiles) | S11, S9; test F (face, 27 Dec), 4 of 4 with the ordered text; all 8 clips sorted correctly, blind | T+ |
| Huge things: "gigantic" (tested over a city street; seen from far is advice, not tested); comparisons with cars and people made them small | test Z, 3 of 3 against 3 of 3, one subject | T1 |
| Look block for light and colour; never "lens", "mm" or a camera part; a colour only on the thing that has it | test L | T1 |
| Light: name the source when it is in the picture, colour and direction when it is not, and what it falls on. No gain in our night test, where the start picture already showed the night | S11, S14; test C | S |
| "The camera stands still", never "tripod" (seen on LTX; our MAGI-2 prompts of 31 Dec said "on a tripod" and no tripod was noted). A guarantee needs a guide or first and last picture from one viewpoint | test T | T1 |
| "The camera zooms in on X" is enough; the long walk with a fixed lens gave no gain. "Moves in" is our rewording, not part of the test | test P | T1 |
| Style words changed nothing visible once guide and start picture were given | test D | T1 |
| Name the anatomy; give every effect a target; give the background its own motion; state the shot size | MAGI-2 video | S; used in every MAGI-2 take |
| State the starting condition of anything that changes, and what stays afterwards | New Year takes, landing 3 | T1 |
| Direction in every time block; end size as a share of the picture height | New Year takes | T1 |
| A throw: hand and object move the same way; where the fingers open; one swing | New Year takes | T1, O |
| Screen direction carries over the cut | HappyWan guide; rough edit 2 | M, T1 |
| A real flyer swoops up to its perch: dive below it, glide up, lose speed, touch softly. Never "drops", "with his full weight" (one rejected LTX film; our MAGI-2 landings contained these phrases and the agent noted no brick-like fall in them: section 9, finding 21) | self-audit; perching study [P6] | P (abstract only), O |
| Fixing a take: name the fault, restate size, path and end state; leave the rest alone; test only the faulty part | S5, S9 | S, in use |
| The length follows the action; never extra seconds "to be safe" | LTX repeats video; our dragon clips fit it, but on them length alone was not tested (section 10, test 4); in our face test 5 s and 8 s gave the same result (test F) | S |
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
- Fit the track to the film: find the loud attacks in the track and the brightness jumps in the film, slide the sections so they meet, join sections where the sound is most alike, in a quiet passage (session log, 1 Jan), with a 0.16 s crossfade. The last hit lands 0.2 s after the outro starts, when the logo appears.
- Keep the build of a track: plain volume and a limiter, not `loudnorm`; set the volume so that the film still measures −16 LUFS.
- The agent cannot hear. It measures loudness, peaks, silence and speech; the owner listens.

### 5.9 Checks before anyone sees a clip
First and last frame side by side (same person, colours, number of parts); 8 pictures a second for creatures (path, speed, posture, size, tail); the critical second in slow motion; the list of faults in sections 13 and 16 of the standard; then the gate on the exact file. Only what passes goes to the owner (standard, section 0). Raw test clips were also shown, often because the owner asked to see them. On 27 Dec 50 drafts went out, many with known faults, and some were praised (self-audit, section 4); since then each one is meant to go as a test with the faults we know (section 7). The rule "send only what passes" has no general written exception for that; only for the New Year film the owner asked for raw tests with their faults (session log, 31 Dec). So it is an open decision (section 10).

### 5.10 Renting
Credit checked, estimate with downloads and disk, the owner's yes, allowed territory, a hard self-destroy, `render/studio_box/shoot.py` for the round (for MAGI-2 with `READY_MIN=25 CLIP_MIN=30`), every clip fetched with sha256 as it finishes, clock and temperature read in the first minutes, box destroyed, spend reported. Repositories and model files fixed by commit and sha256, as in `magi_test/setup.sh` and `sharpen/seedvr2.sh`; Python packages fixed by a lock file, as in `render/clean_box` (the other two do not do this yet).

## 6. Fixes and workarounds
Problem, cause, fix, and where it was seen. "O" marks a fault the owner found. Numbers such as 16.5 are sections of the standard; 17.2 is section 17.2 of the third tutorial record; letters such as "test T" are the tests of 26 and 27 Dec in that record (test F is the face test of 27 Dec). L1 and L3 are landing clips in section 16.2 of the standard. Tests A and B in section 3.1 are New Year takes.

**A. Creatures and bodies**
| Problem | Cause | Fix or workaround | Seen |
|---|---|---|---|
| Moves like a robot | hand-made 3D movement; a guide copies what it gets | one good picture and a short text with one action | O, 27 Dec; HappyWan's guide warns the same |
| Lands like a brick | the text said "drops onto ... with his full weight" | write the real path: dive below the perch, glide up, lose speed, touch softly. Not proven: the text with this path (`hero_test/land.txt`) gave no accepted clip in 16.2, and the best LTX touchdown (16.7, T 1) says "drops straight down" | O; self-audit; section 9, finding 21 |
| Approach looks like a stiff model growing | one cut-out pasted at 42, 68 and 100 % as middle pictures; flight straight at a standing camera | never a scaled copy as a movement picture; cross the picture, bank, show the belly, let the camera follow; better: one start picture and free movement | O; gone in both models in 16.3 (one of the four clips failed after 0.8 s) |
| A second creature appears | size jump between pictures too large (one clip, not proven), or an empty first picture | steps of about 1.6 times; our creature in the first picture | clip L1 in 16.2; 2 of 2 against 2 of 2 (17.2) |
| Hangs or poses in mid-air | a picture in the middle of the shot | pictures at the start and the end only | 16.5, four clips |
| Hovers, lands twice | pictures in the middle of the shot; whether their strength matters is not proven | no picture in the middle (16.5: hung at 1.0, 0.6 and 0.4) | clip L3 in 16.2, one clip |
| Slides off the wall | start picture only | the landed pose as the last picture | grade T1. The slide was seen in one clip (16.2, start picture only). No slide is noted in the five clips with the landed pose as the last picture (L1, L3, L4 in 16.2; E 1, E 2 in 16.7), but none either in the two clips of 16.7 with a start picture only |
| Good action but unsure end, or sure end but tame action | start-only against start and last picture | make both and cut from one to the other | 16.7 |
| First half second frozen | the model starts from a still | cut it off; MAGI-2: "in motion from the first frame" | 16.5 |
| The end stands still | the action is over before the clip is | cut earlier; give the end its own action; set the length from the action | 17.2; MAGI-2 landings |
| An action plays twice, a subject doubles | more seconds than action; start from text only | length from the action; always a start picture | S only: 44 clips of one maker |
| The clip breaks in the middle | five actions in 5 s | one or two actions per 3 to 4 s | 16.3: two of the three clips at full steps; cause not tested on its own. Shot length from 16.5 |
| Nose on the stones, neck too long | drift; "head stays high" was followed in 1 of 4 | choose the seed; cut around it; close shot from another take | 16.7 |
| Body doubles in size at touchdown, tail grows | first and last picture differ in size and pose | last picture edited from the first, lined up; check at 8 pictures a second | O; self-audit |
| Wings are flat sheets | vague words | "two large leathery bat-like wings, each with a thick arm bone, long finger bones" | S (words and seed changed together); in the text of all five MAGI-2 dragon takes |
| Leaves to the left, lands facing right | shots planned one by one | the next shot opens where the last one ended | rough edit 2 |
| Wing colour differs between shots | separate start pictures | one base picture. The colour in the text alone did not hold (P 2: violet, not dark red); it was recoloured in the edit | rough edit 2; open |

**B. Place, camera, continuity**
| Problem | Cause | Fix or workaround | Seen |
|---|---|---|---|
| Camera or car path wrong | text alone | clay guide | 0 of 6 against 18 of 18 |
| Camera drifts although the text says fixed | text does not hold a camera | guide, or first and last picture from one viewpoint | test T: at least 2 of 4 still drift |
| A tripod stands in the picture | the word "tripod" | "the camera stands still" | 3 of 18 clips with the word, then 0 of 4 without it (a hint) |
| Camera lenses on the table | "50 mm lens" | "seen from table height, close" (our advice, not tried) | test L: 3 of 3, one scene |
| A new castle or city appears | the camera leaves the start picture | stay inside the picture, or give a last picture of the real place; name what stays in place | 16.3 both models; held in 8 of 8 in 16.5; MAGI-2 turn 2 |
| The place is not recognised | invented geometry; an image model repainted it | map, heights and photos first; compare with photos before any clip | O; self-audit |
| Two pictures of one shot do not match | made from different masters | one base picture; `keyframe_match.py` | 1,565 to 2,217 points against 4 |
| Car stops over the line | the gap is not visible and the text is vague; or the two false white lines painted into the diagonal start picture | a view that shows the gap, and a text with distance, early braking and final state | 4 of 4 against 2 of 12 (grouped after seeing the result: a hint) |
| Invented road markings | the image model | count against the 3D layout | 3 of 3 |
| Grey blocks in the background | boxes in the final guide | real outlines in the final guide | 3 of 3 |
| A glide shows no movement | plain background in the guide | give the set detail; the start picture must show the same set | 25 Dec |
| The shot opens inside a pillar | frame 0 not looked at | look at frame 0 | portal shot 9 |
| Bright shot will not cut to a dark one | jump in light | a close shot between them that carries the change | 17.2 |
| The character looks away from the event | the event was placed where the view was | eye line first; measure the angle (under 3 degrees) | O |
| A huge thing comes out small | comparisons with small things pull the camera down | "gigantic"; seen from far is advice, not tested | test Z |

**C. People, hands, props**
| Problem | Cause | Fix or workaround | Seen |
|---|---|---|---|
| She turns round | "keeps walking" said once | "face and chest towards us" in every time block | take 1 against take 2 |
| The person ends as a dot | "very wide" | end size as a share of the picture height | take 1 against take 2 |
| A small prop action fails | prop tiny in a waist-up picture | not tried yet: one action per shot; prop large in the start picture | 2714 and 2715 |
| The arm comes forward and the object flies back | "tosses it over her shoulder" | hand and object move the same way; name where the fingers open | O; corrected take approved |
| The arm goes up twice, a second flame | nothing said one throw | "one swing, one lighter leaves the open hand, the hand comes down and stays" | corrected take |
| The face changes | LTX enlarger with full second stage | SeedVR2; never that enlarger on a real person | 1:1 crops |
| The face smears before a flash | late cut | look at the face frame by frame near the join; cut before the smear starts (it began about 0.15 s before the flash) | New Year film |
| Ground, rubble and clothes differ over a join | two start pictures | match both pictures; hide the join in the flash | accepted fault (private sign-off, 1 Jan) |
| A feeling comes too early | plain text | steps in order | test F: 4 of 4 with the ordered text |
| A prop word summons a weapon | "staff", "sword" | name the prop by size and look | AZ |
| A real label garbles | generated text | Alpha Gen with the real file behind the subject; end cards always from official files | test E; standard, section 1 |

**D. Effects, fire, numbers**
| Problem | Cause | Fix or workaround | Seen |
|---|---|---|---|
| "Explodes" gives a little dust | one word | what bursts first, what it pushes, what falls, what stays | test X: a real collapse in 2 of 2 with the chain, only a little dust in 2 of 2 with the one word |
| Fire burns before its cause | no starting state | "dark and unlit"; "only at this moment ... catches fire" | take 1 against take 2 |
| An effect stops in the air | no target | say what it hits | S |
| Rain, fog and clouds freeze | the background has no motion of its own | background motion in every block | S |
| A number fades in like a sign | formed from text | second clip from a picture of the number already exploding | O; five takes against one |
| Damage heals, a tower grows back | nothing said what stays | "the crater and the cracks stay in the wall"; cut before it heals | landing 3; 1 of 2 in 17.2 |
| A glow spreads anyhow | no order | where it starts and the order it travels | worked in 2 of 2; no take without an order for comparison |
| A horde looks like birds | not proven: text only; the text asked for "the far ones as small as birds" (one of its two versions also for a few that pass close to the tower; `queue_test/design.py`) | large ones near the camera placed as pictures | found by the agent; open |
| A dark red mirror patch on the wet ground | model output | recolour it to the ground around it, in the edit | New Year film (working session; the script is kept privately) |

**E. Pictures**
| Problem | Cause | Fix or workaround | Seen |
|---|---|---|---|
| The model draws the defect | the defect is named in the text | describe what should be there | slop repairs |
| A fault returns in every repair | it is still in the source | paint it out first | the small metal crown on the dragon's head, 27 Dec |
| A repair changes other things | the whole picture was repaired | cut out, enlarge, repair, lay back; keep only the repaired spot | closing the dragon's mouth |
| A second repair blurs | stacked repairs | new seed at 0.92 to 0.93 | portal |
| Everything is repainted | two things in one instruction | one small thing per instruction | portal |
| The picture leaves the layout | the text describes another view | write the text from the 3D frame | portal |
| Headlights on the back of the car | "round lamps" on a rear view | say which end is seen; name spare wheel and tail lamps | shots 1 and 7 |
| A metal crown on an animal | the word "crown" | horns, antlers, rings on the horns | every time |
| Sunset instead of daylight | "low golden sun" | name the light that is there | 16.4 |
| No real banked turn from Qwen | cause not known; it failed at this pose in all six tries | the owner's Gemini pictures for poses | 6 pictures |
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
| A section join could be heard | it sat on a drum hit | join in a quiet stretch | New Year film, before sending (session log, 1 Jan) |
| Quiet start lifted, rise flattened | `loudnorm` | plain volume and a limiter | 17.2 |
| Music dips where a voice was | the voice was cut out of an old mix | one new bed over the whole film | owner rule |
| Music fails on the render box | ComfyUI still holds the memory | close it completely first | 40 of 48 GB in use |
| A spoken line repeats | clip longer than the line | voice file first, model sound off | S: with a voice file the line was repeated in 0 of 15 clips |
| A designed voice differs each time | description only | frozen, levelled reference with its exact words: better in the numbers. Open: on 26 Dec the owner said that the six test voices are not frozen and not our set voices; whether that meant the method or only these six is not settled | similarity 0.26 to 0.35 against 0.78 to 0.84 |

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
| Kept producing after a weak shot | no second shot, music or outro before the owner approves the first | half held on the New Year film: music and outro waited; the second shot was made and joined before the first was accepted, and the owner asked to see it (session log, 1 Jan) |
| Judged movement from stills | 8 pictures a second; the owner sees it move | in use; still the agent's eye first |
| Described results as wished | a failed clip is reported as failed; faults are named with every test clip | in use; the owner still found the throw direction first; the agent had noted the number fault on 31 Dec (test A), yet four more takes formed the number from the text |
| Prompts from imagination | look up the real movement; show the path as a drawing first | the looked-up path of a bird went into the text of the landing of 27 Dec (`hero_test/land.txt`); a drawing is on record for none of the 25 creature clips made after the rule (27, 28 and 31 Dec); used once in another form (grey previz for the New Year film, made after the owner asked for one) |
| Did not warn that our tools might not do it | say it before the work | used for MAGI-2 full and HappyWan; missed for sharpening with LTX |
| A paid hour lost | `shoot.py` for every round | held in several rounds |
| A version with outro sent without the gate | the gate on every such file | partly held: the gate was run on the New Year film and blocks it; the owner still received it, told of the three faults and the block (session log, 1 Jan). Rule 7 has no written exception for that: owner's decision |
| A set rule had to be repeated (no speech) | the gate scans for speech (since 24 Dec) | held for new films; for stored films with speech (`docs/HANDOVER_SOUND_2026-12-25.md`) no record says they are done |
| A real place invented | map and photos first | written 27 Dec, broken four hours later (self-audit, section 4), followed that evening (standard, section 16.1); no new place built since |
| Own notes not searched before a paid test | search them first | written 1 Jan; not yet used |
| A spending limit passed | limits include downloads and disk | downloads: known since 29 Nov (standard, section 7) and missed again on 1 Jan; disk: added 1 Jan; not yet used as a limit |
| Consent asked last | ask when the photos arrive | the need for written consent was in our records since 23 Nov (`MONETIZATION_REVIEW.md`) and was not kept for the New Year takes; the timing rule was written 1 Jan, not yet used; the consent is still open |
| A liked test recorded as an approval (voices) | a test is not an approval | corrected 26 Dec |
| Own wording rules not applied to own prompts: negatives on 25 Dec (`exact_test/portal.py`; that rule is of 1 Dec), "drops" seven hours after its own rule (`hero_test/touch.txt`, LTX, 28 Dec), both again on 31 Dec (MAGI-2); found by second readers, not by the author | search every prompt file for the banned words before a paid take (command in the standard, section 16.9) | written 1 Jan; not yet used |

## 8. Numbers to plan with
| Job | Time | Note |
|---|---|---|
| LTX-2.5 distilled, 5 s, 1280x704 | 56 s (96 GB card), 88 to 112 s (48 GB card) | 8 steps |
| LTX-2.5 full, two stages, 1920x1088 | 190 to 240 s for 3 to 4 s; 7 to 10 min for 5 s | 30 steps |
| LTX-2.5 distilled + clay guide | 150 to 245 s | shared card |
| MAGI-2 preview, 10 s, 896x512 | 987 to 1014 s | 50 steps; own finisher 1098 s more, unusable |
| SeedVR2 7B, 8 s to 1088x1904 | about 3.5 min | 96 GB card |
| Wan 2.2, 81 frames, 1280x720 | 48 min at 40 steps | total failure at 20 steps |
| Qwen-Image-Edit-2511 (fp8 file), one picture | 170 to 220 s (30 steps, shared card); about 5 min (40 steps, RTX 6000 Ada, picture size not recorded) | |
| HiDream, one picture 2560x1440 | about 80 s | 50 steps |
| ACE-Step, one music piece | about 9 s plus 2 min loading | ComfyUI closed |
| Blender | rented 48 GB box: 0.8 s a frame (ATP synthase), about 2.2 s (gearbox); our own 4 processor cores: about 40 s and about 19 s | on the rented box the ATP film ran on the graphics card, the gearbox on the processor |
| three.js previz, 121 frames | about 20 s | processor |
| New box until ready | MAGI-2 about 17 min; LTX full about 11 min for the model alone; all three stages of the studio box about 15 min | |

Prices paid per hour: $0.64 to $0.83 for a 48 GB card in the last week of December (older rentals on record: from $0.40), $1.34 to $1.39 for a 96 GB card. Download traffic is extra on some hosts: about $12 to $13 per TB was seen, so 100 GB of models can cost more than the GPU time of a short test.

**Cost of a usable second (our arithmetic from the figures above, at $1.39 an hour).** MAGI-2: about 1000 s for a take of which 3 to 6 s are kept, so 170 to 330 s of card time, or 6 to 13 cents, per kept second (the New Year film kept about 7.5 s of each of its two takes: about 5 cents, rejected takes not counted). Full LTX, two stages: 190 to 240 s for a take of which 1 to 2 s are kept, so 95 to 240 s, or 4 to 9 cents; with the two-seed rule, twice that. The money is the same order. The wait is not: three MAGI-2 takes an hour against fifteen to eighteen LTX takes.

**Rentals on record, 25 Dec to 1 Jan:** $0.71, $3.42, $0.62, $1.90, $2.85 (self-audit), $1.18, $1.91 (lost hour, shared credit), about $1.20 (four landings), about $1.30, about $1.80, $1.65. Together about $18.50. The last three cover: $1.30 the two takes of New Year test B with loading; $1.80 the two takes from the picture of the person, the exploding-number clip and two restarts; $1.65 the sharpness test. Five sessions had no cost line in the repository; the session log gives: swoop test (16.3) about $1.90 plus downloads, six edited pictures (16.4) about $0.40 (not read from a bill), dive and turn clips (16.5) about $1.00, the first MAGI-2 session with New Year test A about $4.25, the throw takes of 1 Jan $1.67. With these about $28. Other sessions used the same credit, so this is not an exact total.

## 9. Critical review of our own record
What was stale, contradictory or missing when the records were read together, and what this change corrected.

| # | Finding | Action |
|---|---|---|
| 1 | The standard's first line said "updated 2026-12-27"; its sections run to 1 Jan 2027 | corrected |
| 2 | Section 0 of the standard says "LTX-2.5 on a rented box for ALL generations" (owner, 29 Nov). Since then Wan 2.2 (25 Dec, and 27 Dec on the owner's word) and, on the owner's word, the MAGI-2 preview (31 Dec) were used, and the accepted New Year film is a MAGI-2 film | owner's text left as it is; section 1 now lists what was approved case by case. **Owner's decision needed:** is the MAGI-2 preview a standing second engine? |
| 3 | The engine table (section 1) named only LTX and MiniMax H3 as video engines and had no row for the full LTX, MAGI-2, SeedVR2 or Wan | rows added |
| 4 | Three different "defaults" for LTX stood side by side: distilled for every generation (section 1), full at 1536x864 "for every shot" (5 Dec note), full for hero shots only (section 11) | section 1 now gives one reading, marked as the agent's; note added to the 5 Dec record |
| 5 | Section 2 asks for "holds on the final frame" and moderate motion; section 16 says to cut before the clip runs empty and to give the end its own action | scope note added: the first is for calm product shots |
| 6 | The MAGI-2 note still called sharpness "the open problem" and proposed LTX; LTX failed that test and SeedVR2 solved it for the New Year film | corrected |
| 7 | The same note adopted "24 or 25 pictures a second only", and the accepted film runs at 12.5 | marked there as open, with the reason |
| 8 | The method table (section 15) showed MAGI-2 without SeedVR2 and Wan without our own results | rows updated |
| 9 | Section 12 still said a Wan trial "needs the owner's approval first"; Wan ran on 25 Dec (gearbox, ATP synthase) and on 27 Dec (swoop), never on an explosion | line updated |
| 10 | The wireframe note still listed the same-pipeline control as "NOT built; needed before the test"; a no-guide control ran on 26 Dec in test A | status line added there |
| 11 | The Higgsfield analysis note opens with "not yet piloted" and contains the pilot of the same day | header corrected |
| 12 | Section 4b asks for that analysis on every new render and every film going to the site. The sign-off files of the three films published on 25 Dec (portal, gearbox, ATP synthase) name only our own frame review | since 2 Jan the standard reads it as public films only, and each call needs the owner's OK; owner to decide whether it stays for every public film or is limited to AI-video shots. Private films are rightly never uploaded |
| 13 | `render/setup_full.sh` still installs the newest commits, a week after the gap was written down; `hero_test`, `magi_test` and `sharpen` fix the commits and the model files, but not the Python packages; PyTorch is fixed there by the box image or in `magi_test/setup.sh`, but not for the full LTX in `hero_test/setup.sh`; all packages are fixed in `render/clean_box` (the exact, guide and queue tests install LTX through it) and in `voice_test/requirements.lock` | open work, free (section 10) |
| 14 | `render/studio_box/README.md` says "Not the RTX PRO 5000/6000 generation"; the full LTX, MAGI-2 and SeedVR2 all ran on that card | the line holds for the studio box's own pinned PyTorch (built for CUDA 12.6) only; the newer setups install their own versions. Noted here, README unchanged |
| 15 | "Better than LTX on two dragon shots" rests on five clips, one reviewer and no blind look; rough edit 3 has no verdict | wording kept, grade stated in 3.1 |
| 16 | Wan for explosions is still one presenter's score; our own Wan blast clips do not appear in the results | stated in 3.4 and the method table |
| 17 | Five sessions had no cost line in the repository | costs added in section 8 from the session log |
| 18 | `judge_vid.py` and the set of clips with known verdicts, planned on 5 Dec, are not in the repository | open work, free |
| 19 | The standard's sections are numbered out of order (7, 7b, 9, 10, 8, 11) | left alone: other files link to these numbers |
| 20 | **Found by a second agent on 1 Jan, missed here.** The MAGI-2 prompts of 31 Dec broke wording rules this review itself lists: "on a tripod" (turn 1, all three landings), "drops" and "with his full weight" (landings), "explode" (test A), and negatives against the owner's rule of 1 Dec: "no cut" (every take), "without turning", "without looking back" (test A). Added 2 Jan: the dragon text also says "several times larger than a horse", before and after the rewording, close to the size comparisons that made things small in test Z; no size fault was noted. The private New Year prompts carry "no cut" and "explode" too, the two that made the accepted film included. None of the faults these rules predict (a tripod, a brick-like landing, a weak blast) was noted in the takes | scripts reworded by that agent and merged (`e66dcea`). The MAGI-2 note now names the commit of the text the takes were made with (`9a4988b`). On 2 Jan three more phrases of `nye_test/magi_nye.py` were reworded ("explosion" in the sound line; the numbers "stand dark and unlit" before the fire; "face and chest towards us" in the third block). **The new text has never been rendered.** A search command for every paid take is in the standard |
| 21 | The rule "never drops, never with his full weight, touch softly" is written as general. It rests on one rejected LTX film. On MAGI-2, landing 1 said "drops" after a described braking and the owner praised it; landings 2 and 3 carried both phrases, for the one single impact the owner asked for; the agent noted no brick-like fall, the owner has given no verdict on these two. Our four LTX touchdowns of 28 Dec (standard, 16.7) said "drops straight down" too; the agent called none of them brick-like and two of them the best of the round (no owner verdict) | scope note added to the standard. Old text against new text with one seed is now part of test 3 (section 10) |
| 22 | This review said the number faded in "in all four text-only takes". There were five takes in which it had to form from the text: three from text alone, two from a start picture of the person. The results table also lacked the two throw takes, one of which is half of the accepted film | corrected here, in the standard and in the MAGI-2 note |
| 23 | `china_auto/cut_auto.py` (8 Dec) describes its clips as "MAGI-2 / Seedance". The job scripts beside it make them with MiniMax H3, and the repository holds no MAGI-2 vehicle clip, script or result. The line matters because H3 material has a territory licence | not changed: it is another agent's film folder. Owner to confirm which model made those clips. On the records we hold, MAGI-2 has never been tried on a product |
| 24 | **Audit of 2 Jan 2027.** 236 findings by eight readers. After the second reading 160 held, 73 held in part, 2 fell and 1 is open: two edit texts for Qwen-Image-Edit-2511 name the thing to remove (`queue_test/design.py`, the ornament between the antlers; `exact_test/portal.py`, the headlights seen from behind), against the rule in section 1 of the standard. Whether the thing went away all the same is not settled: the pictures before and after are not in the repository. Three faults would have cost money: the standard named only the runner's 14-minute limit, which would have destroyed a MAGI-2 box during its first take (on 31 Dec it was raised by hand; the default is still 14, so start with `READY_MIN=25 CLIP_MIN=30`); the command given for the old prompt text brought back a mix that was never rendered; the start script still made the 1080p finish we had rejected. A fourth would have cost work: `flash_join.py` was written for 512x896 only; at other sizes it stopped with an error or, when the number of pictures happened to fit, wrote a scrambled picture without one (always at 896x512). Many others were claims wider than their evidence: advice never tried written as a cure, one clip written as a rule, two changes at once written as one cause. **Third check, same day:** five fresh readers went through the 251 corrected lines and found 40 that needed another touch. A sixth read the three documents in full and noted 43 more points, 30 in older text and 13 in words the corrections had just written; two were serious: an e-mail rule that pointed to an old bulk sender, and an H3 film on open YouTube. Each was looked up at its source before anything was changed. **Last check:** three more readers tried to prove the 97 lines changed after that wrong, and the scripts too. 24 lines needed one more touch, none of them grave, and the quality gate had four more holes. These are corrected as well; the checking of the texts stopped there. Because every film passes through the gate, one more reader did nothing but attack it with made-up films, and found seven more holes | corrected in this file, the standard, the MAGI-2 note, four other notes and the scripts. The script changes were tested with a stand-in for ComfyUI, with the real runner against a stand-in box and with made-up clips, not on a rented box. Fourteen holes in the quality gate are closed. The first seven: a speech scan that broke read "not installed" and passed at preview; sound that could not be read passed; damaged parts of picture or sound passed, because ffmpeg still reports success; a film whose sound runs longer than its picture was judged by the last picture of the film checked before it; music that stops early or starts late was not heard as silence; a scan that did not start counted as nothing found; a second sound track was never listened to. The seven from the attack: a picture that starts seconds after the sound (a cut without re-encoding, `-c copy`, makes such files); black at the very start; a black or frozen stretch under film grain; a gap in the music with faint noise in it, as a removed voice can leave behind; gold anywhere in the last picture taken for our end card; words shorter than 0.4 s; a second picture track. It also no longer blocks a healthy film for sound a fraction longer than the picture or for a title tag in an old character set. The repaired gate was then run over all 51 films of the public catalogue (automatic checks only): none had slipped through a hole. 46 pass, two still end with the old card, and in three the speech tool reports 1.9 s of a voice; the sound of that passage is identical in all three, so it belongs to one shared music bed, not to an old voice-over (nobody has listened to it). Two copies of the old gate lie on the Mumbai server (`/opt/bd_work/qa_gate.py`, `/opt/bd_work/qa/qa_gate.py`); no script or timer there calls them, and they still have all fourteen holes, so they are to be replaced before anyone uses them. What needs the owner is in section 10 |

## 10. Open tests and decisions
**Tests** (each paid one needs the owner's yes; times and prices are our estimates from section 8):
| # | Test | Why | Cost |
|---|---|---|---|
| 1 | **Clay guide on one real client product**, geometry from official photos or CAD | the only open test that serves paid client work directly; open since 25 Dec while a dragon and a greeting film took the week | about one hour on a 48 GB card, under $1 |
| 2 | MAGI-2 at 25 pictures a second: a learned in-between model after SeedVR2, against ffmpeg | the one known fault of every MAGI-2 film. Pass: no torn wing and no doubled flag at full size in any picture of the fast beat. Read the model's licence before renting | rides on any SeedVR2 rental |
| 3 | MAGI-2 landing 3 (seed 1303): twice with the text it was made with (commit `9a4988b`), ComfyUI restarted between the two (an identical job otherwise comes back from the cache in seconds and proves nothing), once with the reworded text of 1 Jan; then 30 and 40 steps against 50 | without a repeat, "the same take with one change" cannot be promised. Only after the repeat can the third clip show what the rewording did: one change at a time. 30 steps would cut a take from 17 to about 11 minutes. Pass (our proposal): touchdown, cracks and the look up fall on the same second in both old takes; small differences are normal (section 3.1) | five clips (three at 50 steps, one each at 30 and 40): about 97 min with loading and restarts, about $2.45. The job file is ready: `magi_test/q_repeat.sh`; its head says how to start it. Two things it needs are not in the repository: the start picture `f_flare2.jpg` and the node pack `pack.tgz`; without either one the box waits 25 paid minutes and is then destroyed. The job file is needed because the scripts call every one of these clips `L3_540` and the runner fetches each name only once, and because the old script waits without end on a fresh box. Tried with the real runner against stand-ins, not on a rented box. The box's limit of 84 min (`onstart.sh`) must go up to 120 |
| 4 | LTX: our clip length against the Duration Predictor's, same picture and seed | open since 31 Dec; may explain hanging and extra wing beats | two to four clips |
| 5 | MAGI-2 on one product shot | only if the owner wants it for client work: does it hold a label and a machine? | one or two clips |
| 6 | Wan 2.2 on one explosion against LTX with the chain-of-causes text | only when a client shot needs it | one clip of each: about 1.3 to 1.4 hours with loading, about $2 on a 96 GB card; a second Wan seed adds 48 min |
| 7 | HappyWan, two takes at 720p | only if the owner lifts "Vast only" and agrees to send four pictures to Alibaba | $1.65 |

**Free work:** fix the versions in `setup_full.sh`, and the Python packages in `magi_test/setup.sh` (before test 3), `hero_test/setup.sh` and `sharpen/seedvr2.sh`; build the set of clips with known verdicts and `judge_vid.py`; a second-box run of the repeat test when a box is rented anyway.

**Decisions that are the owner's:** the MAGI-2 preview as a standing second engine; sending the licence request to Sand AI; for the New Year film the person's written consent, the legal check on the lighter and the publishing approval; the verdict on dragon rough edit 3; the blind choices of tests A and D; the licence pages of the three unread LTX add-ons; which LTX version is the default (finding 4); whether the Higgsfield check covers every film (finding 12); which model made the `china_auto` clips (finding 23); whether "From Vineyard to Bottle" stays on open YouTube: it was built from an H3 film, the owner approved the upload (`docs/STATUS_2026-12-24.md`), but section 6 of the standard keeps H3 films off open YouTube, and an approval does not change the licence. The agent recommends setting it to private until the owner decides.
**Added by the audit of 2 Jan:** whether the publishing delegation of 24 Dec holds for later films (standard, §0b); whether a film the gate blocks, or a raw test clip, may be shown to the owner with its faults named; whether the agent may remove a film without asking; a take at the maker's 100 steps in test 3 (about 32 min more; `CLIP_MIN` must then go up to 45, and the box limit and the end time in `q_repeat.sh` to about 155 min) and a 1280x720 finish in test 2 (about 9 min more per clip by an outside benchmark; it needs the MAGI-2 box, not a SeedVR2 rental); whether the gate should also block at preview when its speech tool is missing; whether the licence page of Layout-To-Render was accepted (the only note is `projects/az/README.md`); how the stored films with speech are cleaned: the owner ordered it on 25 Dec, the scan of that day found clear speech in 114 of 172 masters, 33 of 173 work files and all 24 files of the pitch backup (`docs/HANDOVER_SOUND_2026-12-25.md`), and no record says it was done; open is whether a music version goes beside each voiced master or replaces it; which rule holds for showing H3 films on our own site (standard, section 6); whether the retired cf_wine_1 may stay in the game Slop Hunt (standard, §4c); what happens to `cf_energy_3_social` and `cf_it_5_commercial`, which are on the site with the old Macedonian end card, an old grade F and no sign-off, so the gate blocks both; whether the old bulk mail senders in `outreach/email/` get a lock, and whether the two mail timers on the Mumbai server are switched off (standard, section 8). Two points need a legal look against the LTX-2.x licence: our web build strips all metadata from the clips (`launch/site_work/build_media.py`), and our delivery terms ask for an AI label only where a platform or law requires it (`DELIVERY_AND_LICENCE.md`).

## 11. What is weak in this review
- It is built from our own records, most of them written by the agent whose judgement section 2 questions. No clip was watched again.
- A second agent read the same records within hours of the merge and found faults this review had missed (findings 20 to 23), among them that our own prompts broke rules the review lists. A review by the author of the records does not replace a second reader.
- The audit of 2 Jan 2027 was made from files, by agents of the same kind as the author. No clip was watched, except turn 2 of MAGI-2 at two pictures a second to settle one contradiction, and no rental bill was opened. Only 2 of 236 findings fell, which is a low share, so the author checked 37 of them again at the source (all 17 graded high and 20 of the held ones, drawn by a fixed rule): all 37 agreed. The corrections were not better than the first text: 53 of 251 corrected lines, about one in five, needed another touch (40 named by the five readers of these lines, 13 more by the reader of the whole text or by one outside the own part).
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
- M8. Licences read on 2 Jan 2027. SeedVR2, Apache 2.0: https://github.com/ByteDance-Seed/SeedVR/blob/main/LICENSE ; https://huggingface.co/ByteDance-Seed/SeedVR2-7B ; https://github.com/numz/ComfyUI-SeedVR2_VideoUpscaler . ACE-Step 1.5, MIT: https://github.com/ace-step/ACE-Step-1.5/blob/main/LICENSE . Wan 2.2, Apache 2.0: https://github.com/Wan-Video/Wan2.2/blob/main/LICENSE.txt ; https://huggingface.co/Wan-AI/Wan2.2-I2V-A14B

**Papers**
- P1. Jain R, Patel M, et al. MechVerse: Evaluating Physical Motion Consistency in Video Generation Models. 2026. https://doi.org/10.48550/arXiv.2605.14843
- P2. Guo X, Huo J, et al. Text-to-Image Diffusion Models Cannot Count, and Prompt Refinement Cannot Help. 2025. https://doi.org/10.48550/arXiv.2503.06884
- P3. Cohen-Bar D, Sobol I, et al. RealMaster: Lifting Rendered Scenes into Photorealistic Video. 2026. https://doi.org/10.48550/arXiv.2603.23462
- P4. Chen J, Chen M, et al. Video Models as Native 4D Renderers. 2026. https://doi.org/10.48550/arXiv.2608.00094
- P5. Clopper CJ, Pearson ES. The use of confidence or fiducial limits illustrated in the case of the binomial. *Biometrika* 1934;26(4):404-413. https://doi.org/10.1093/biomet/26.4.404 (record checked at Crossref on 1 Jan 2027; the ranges in section 2 were computed by us with this method).
- P6. KleinHeerenbrink M, France LA, Brighton CH, Taylor GK. Optimization of avian perching manoeuvres. *Nature* 2022;607(7917):91-96. https://doi.org/10.1038/s41586-022-04861-4 (record checked at Crossref on 1 Jan 2027; only the abstract, p. 91, was read).
For P1 to P4 the abstracts were checked on 25 Dec 2026; the figures quoted from them in our records come from research agents' reading of the papers.
