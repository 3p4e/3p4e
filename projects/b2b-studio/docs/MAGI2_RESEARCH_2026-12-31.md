# MAGI-2: can we use it on Vast? (31 Dec 2026)
Source: owner's pasted transcript of "MAGI-2 Is Out in ComfyUI!" (Stuubzzz Creative Studios, YouTube cWXka1ETJN0) [V], checked against the maker's pages. The pictures of the video were not seen (YouTube refuses this machine). The research part was written before our own test; **our test of the preview has its own section below.**

## Answer
| | MAGI-2 (full) | MAGI-2 preview |
|---|---|---|
| Released, size | 28 Dec 2026, 482B | Aug 2026, 114B |
| Runs on our 96 GB card | yes, in community 1/2/4-bit packs [3][4] | yes, community 4-bit pack [6] |
| Licence | **non-commercial** [1] | **Apache 2.0** (licence file read in the maker's code repository) [5] |
| Our decision | **not used, not even tested**, until written permission | **tested 31 Dec; the agent recommends it for creature flight and landing shots.** One film with a person, fire and written numbers was accepted by the owner on 1 Jan 2027. Every use needs the owner's yes; standing use is his open decision (standard, section 1) |

**Why the full model is off:** the licence counts as commercial any use by a for-profit organisation, "including internal technology selection", testing, demonstrations and promotion, paid or not. The films it makes are covered too [1]. Our dragon film promotes the studio. Permission: opensource@sand.ai.

## Our test of the preview (31 Dec 2026, RTX PRO 6000 96 GB, Vast, Japan)
Setup: ComfyUI 77a66bf, pack comfyui-magi2-native dc3b745, NVFP4 weights, 896x512, 12.5 pictures a second, 50 steps, 10 s. Scripts: `render/studio_box/magi_test/`. All clips judged by one reviewer from stills taken 8 times a second; two takes of the turn and three of the landing, each with its own text and seed, so this is a strong hint, not proof. All are tests, none passed the QA gate.

| Clip | Seed | Good | Faults |
|---|---|---|---|
| Turn 1 | 1201 | real flight, body intact, better than our LTX turn | wings pale, dust smear, camera follows, leaves to the left |
| Turn 2 (prompt: full circle, return to the right) | 1202 | whole circle: he flies left, turns, comes back to the right from about 4 to 7.5 s, then turns into the camera; body holds 10 s | 3.5 to 6.5 s wrong flat city and orange light, second flag tower, pale wings 2.5 to 6 s, few wing beats. Use 0 to 3 s and from 7.5 s |
| Landing 1 | 1301 | better than LTX, stays one dragon | touches down twice, neck grows, last 3 s still |
| Landing 2 (prompt: one single impact) | 1302 | one hit, stones with it, camera fixed, neck right | round boulders from nowhere, wall undamaged, still ending. Use 0.4 to 6.5 s |
| Landing 3 (prompt: crater and cracks that stay, looks up at the end) | 1303 | damage stays, many small stones, slow look up into the sky | stones about 0.5 s after touchdown, neck too long from about 2.5 s |

| New Year take | Seed | Result and faults |
|---|---|---|
| New Year test A (`nye_test/magi_nye.py`, text only, invented woman, 16:9) | 2701 | in one uncut shot: "2026" readable, blast cracks and removes all four numbers, "2027" readable in fire; she keeps walking, fire lights the wet ground. Faults: 2027 is written digit by digit from the left, not drawn out of the fireball; it gets a plinth; fire already at the numbers at 0 s; round mushroom cloud; she covers part of the middle digits |
| New Year test B, take 1 (text only, invented woman, 9:16) | 2711 | whole story in one uncut shot: throw, trail, blast, shrapnel, readable "2027", pull-back. Faults: she spins and shows her back, trail burns before the throw, weak throw, ends about 1/10 of the picture height, "2027" fades in digit by digit |
| New Year test B, take 2 (same, prompt corrected) | 2712 | all four corrected faults fixed: high throw over the shoulder, trail lights where the lighter lands, front view throughout, ends about 1/4 of the height. Left: "2027" fades in like a sign, smoke puff in the air at the lighter, a few red glints on the trail at the start, feet at the picture edge at the end |
| New Year, two takes from a start picture of the person (9:16, private), same story text | 2712, 2711 | face held well from a close start picture, soft once small; one throw and real debris. **"2027" still had to form from the text and came as a sign in both:** a thin outline that lights up; in the second about half a second of burst, then the same clean sign. Owner: the number "catastrophically bad", the throw wrong. Box about $1.80 for these two, the next clip and two restarts |
| New Year, clip from a picture of the number already exploding (private) | 2713 | burst from the first frame, digits calm down after about 2 s. Second half of the accepted film |
| New Year, two throw takes from a new start picture with the small closed lighter in the hand (private; a third take was stopped unfinished; rental $1.67; session log, 1 Jan) | 2714, 2715 | 2714: the lid never opens, the flame is far too tall; owner rejected the throw (the hand went forward, the lighter flew back). 2715, throw written step by step by direction: accepted by the owner; first half of the film. Faults: the lid pops open almost at once, a large wind-up, the flame goes out at the release and relights. The fire trail is missing in both takes |

**Which prompt text made these takes (added 1 Jan 2027).** The takes made with the scripts in this repository (turns 1 and 2, landings 1 to 3, test A) used the prompt text as first written on 31 Dec 2026; it stood on main up to commit `9a4988b`. The other New Year takes used private prompt files built the same way. This text broke wording rules of our own standard: "on a tripod" (turn 1 and all three landings), "drops" (all three landings), "with his full weight" (landings 2 and 3), the word "explode" in one form or another (test A and every private New Year prompt that was rendered) and negatives, which the owner ruled out on 1 Dec: "no cut" (every take, public and private), "without turning" and "without looking back" (test A and two private prompts). No tripod, no brick-like landing and no weak blast was noted in these takes, so we do not know whether rules learned on LTX matter on MAGI-2. A second agent found the faults on 1 Jan 2027 and reworded the three scripts in the repository the same day (merged into main as `e66dcea`; three more phrases of `magi_nye.py` followed on 2 Jan); the private prompt files were not reworded. **No take has been made with the new text, and the results above do not carry over to it.** To repeat a take of this table, take all the scripts from the old commit into an empty folder. They import text from each other, so one old file beside today's files gives a mixed text that was never rendered. From the repository root: `git archive 9a4988b projects/b2b-studio/render/studio_box/magi_test projects/b2b-studio/render/studio_box/nye_test | tar x -C <empty folder>`. The start pictures are not in the repository: `k/bank.jpg` (both turns) and `k/f_flare2.jpg` (all landings) have to be sent along, and `setup.sh` stops when `k/` is empty. Turn 1 and landing 1 are made by the old `q.sh`. Landing 2 is made by the old `magi_l2.py`; landing 3, turn 2 and test A (names L3, T2 and N) by the old `magi_more.py`, test A only with `magi_nye.py` copied beside it. For these four do not start the old `q.sh` as it is: it first makes turn 1, landing 1 and the 1080p finish of turn 1, the other scripts wait for that finish, and the box's 84 minutes are then too short. For landing 3 there is a job file, `magi_test/q_repeat.sh` (tried with stand-ins, not on a rented box); it also shows how the old scripts are started on a fresh box.

- **Written numbers can be read, but a new one comes in like a sign:** both years were readable on the first try from text alone; in all five takes in which the new number had to form from the text it was written or faded in, and the owner rejected it. By the owner's handover of 31 Dec, LTX-2.5 could not do this change in one shot; we hold no record of that run and have not tested it.
- **Time and cost:** 981 to 1032 s per small clip in nine takes (about 17 min, $0.39 at $1.39 an hour); its own 1080p finish 1098 s more (18 min, clip then about $0.82). Loading a new box about 17 min, $0.60.
- **Its 1080p finish is not usable:** scales, stones and city get a knitted texture, and a white strip appears on the right edge.
  **Solved for the New Year film on 1 Jan 2027 with SeedVR2 7B** (`render/studio_box/sharpen/seedvr2.sh`; one film with a person, not yet tried on scales, stones or a city): 512x896 to 1088x1904, face, prop and movement kept. The idea noted here first, LTX-2.5 over the small clip, was tested and failed: the detail pass gave almost nothing and the x2 enlarger changed the person (standard practice, section 16.9).
- **Prompt lessons:** three written changes worked at the first try, one clip each: "one single impact", "the cracks stay in the wall" and the return to the right in turn 2 (from about 4 to 7.5 s, then he turns into the camera). The wing colour written for turn 2 held only in part. Give the last seconds a clear movement, and still plan to cut them: landings 1 and 2 were told to stand for the last 4 to 5.5 s, raise the head and turn the gaze, and ended still; the slow look up into the sky worked in landing 3 (one take). "Fixed camera" was obeyed in the three landings, not in the long flight of turn 1; turn 2 cannot be counted, its text asked for a fixed and a turning camera at once. "His neck keeps its length" worked once and failed once.
- **Rough edit 3** (`magi_test/rough_edit_3.sh`, 9.3 s): turn 2, landing 3, then a close shot from LTX (E_2), because landing 3 shows the long neck up close. ffmpeg in-between pictures (12.5 to 25 a second) are fine in the turn but tear the wings and double the flag in the landing beat: check every picture of fast movement before using them.
- **Always 10 s:** plan for cutting out 3 to 6 good seconds.

## How good
Blind votes, picture to video, Artificial Analysis, read 29 Dec [2]: MAGI-2 1156, seventh, best open model; HappyWan 1184; LTX-2.5 Pro 914. That is the full hosted model. The compressed packs and **the preview are not in those numbers**: the preview is not ranked there; our own test is above.

## Speed, full model
- 896x512, 25 fps, 5 s, RTX PRO 6000 with 264 GB RAM: 15.8 s a step, 16 steps [4]. 1280x720: about 43 s a step.
- V (RTX 5090, slow SSD): 6 s at 896x512 in 6.5 to 8 min; at 720p about 17 min [11:31 to 11:58]. The same card took 2:11 with a fast SSD and 6:56 with a slow one [13:03]. Look at SSD speed and RAM when renting, not only at the card.
- Needs about 200 to 340 GB of disk [4:38].

## Preview: facts for a test
- 72 GB model + 13.5 GB finisher for 1080p + 56 GB text reader + 2.8 GB VAE; about 64 GB free RAM in the pack's default mode, about 10 GB with our setting `gpu (low RAM)`; no partial offload [6].
- **Always 10 s.** One picture, used as a reference and fitted with bars, not as an exact first frame in this pack [6]. No last picture.
- 540p 50 steps 15.8 min; 1080p 50+5 steps 33.3 min on one RTX PRO 6000 [7]. LTX-2.5 makes our 3 s at 1088p in 190 to 203 s.
- The sound decoder is Stable Audio Open, under its own licence. We neither download nor run it; our clips carry no sound.
- The node pack is third-party code: read it before running, on a box without keys.

## Lessons from the video, useful for LTX today
| Lesson | Time | Grade | For us |
|---|---|---|---|
| **Name the anatomy.** "Dragon with torn wings" gave flat sheets with holes; "two large leathery bat-like wings" (and a new seed) gave wings that flap | 20:39 | shown | adopt; two things were changed at once, so the words are not proven alone |
| **An effect needs a target.** Fire stopped in the air until the prompt said it hits the stone castle wall | 21:02 | shown | adopt for spell and portal |
| Physics you do not write does not happen | 21:35 | shown | adopt: dust, stones, bending knees |
| Give the background its own motion, or rain and fog freeze | 22:30 | shown | adopt: clouds drift, flag flutters, grass moves |
| Order: what happens, one thing after another; then camera; then sound | 19:05 | said (pack author) | same as our rule |
| Say the shot size, or the body is cut off | 21:46 | shown | adopt |
| Try several seeds before rewriting | 23:04 | said | same as our two-seed rule |
| 12.5 fps is choppy for realism | 16:41 | shown | 24 or 25 fps only. **Not met (1 Jan 2027):** the preview pack gives 12.5 in its first pass, its 25 fps finisher was unusable at 1920x1088 and was not tried at 1280x720, and ffmpeg in-between pictures tore fast motion. The New Year film was accepted with this fault; a clean way to 25 is an open test |
| The 6-step shortcut loses objects and waves | 17:41, 18:34 | shown | no shortcut for anything we keep. Our preview takes ran 50 steps; the maker's setting for the preview is 100 |
| **Fast body turns went wrong in half of the author's 12 tests**; fast jumps smear | 21:59, 22:22 | said | our banked turn is exactly this: MAGI-2 is no sure cure |
| "Seedance 2.5 quality" | 18:02 | said | opinion, one day after release |

## Draft request to Sand AI (NOT sent; owner approves the exact text)
Subject: Commercial licence for MAGI-2, small film studio
> Hello, we are a small AI film studio in North Macedonia. We would like to test MAGI-2 on a rented single-GPU server and, if it suits us, use it for short films for our own promotion and for clients. No hosted service and no model training. Could you tell us the terms and the price of a written commercial licence, and whether you can permit an evaluation first? Thank you.

## Still open on 1 Jan 2027
Repeat of a take with the same seed; 30 or 40 steps against 50; clean 25 pictures a second; a product or a label instead of a creature. Also: the reworded prompts of 1 Jan against the text the takes were made with, same seed. All faults with their workarounds, the prompt form and the numbers: `KNOWLEDGE_CONSOLIDATION_2027-01-01.md`, section 3.1.

## Sources
1. Sand AI, MAGI Model Community License v1.0, sections I.6, III.1, V.3. https://huggingface.co/sand-ai/MAGI-2/blob/main/LICENSE
2. Artificial Analysis, image to video. https://artificialanalysis.ai/video/leaderboard/image-to-video
3. mamad8c, ComfyUI-MAGI2-Mamad. https://github.com/mamad8c/ComfyUI-MAGI2-Mamad
4. Hearmeman, Magi2-ComfyUI-HmAI. https://huggingface.co/Hearmeman/Magi2-ComfyUI-HmAI
5. Sand AI, MAGI-2 preview. https://huggingface.co/sand-ai/MAGI-2-preview ; https://github.com/SandAI-org/MAGI-2-preview/blob/main/LICENSE
6. colinb83, MAGI-2-preview-NVFP4, and node pack. https://huggingface.co/colinb83/MAGI-2-preview-NVFP4 ; https://github.com/Colnb83/comfyui-magi2-native
7. magi2free-labs, benchmarks (sells hosted MAGI-2). https://github.com/magi2free-labs/magi2-benchmarks
