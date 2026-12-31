# MAGI-2: can we use it on Vast? (31 Dec 2026)
Source: owner's pasted transcript of "MAGI-2 Is Out in ComfyUI!" (Stuubzzz Creative Studios, YouTube cWXka1ETJN0) [V], checked against the maker's pages. The pictures of the video were not seen (YouTube refuses this machine). Nothing here was run by us.

## Answer
| | MAGI-2 (full) | MAGI-2 preview |
|---|---|---|
| Released, size | 28 Dec 2026, 482B | Aug 2026, 114B |
| Runs on our 96 GB card | yes, in community 1/2/4-bit packs [3][4] | yes, community 4-bit pack [6] |
| Licence | **non-commercial** [1] | **Apache 2.0** (licence file read in the maker's code repository) [5] |
| Our decision | **not used, not even tested**, until written permission | candidate for one test |

**Why the full model is off:** the licence counts as commercial any use by a for-profit organisation, "including internal technology selection", testing, demonstrations and promotion, paid or not. The films it makes are covered too [1]. Our dragon film promotes the studio. Permission: opensource@sand.ai.

## How good
Blind votes, picture to video, Artificial Analysis, read 29 Dec [2]: MAGI-2 1156, seventh, best open model; HappyWan 1184; LTX-2.5 Pro 914. That is the full hosted model. The compressed packs and **the preview are not in those numbers**: the preview's quality is unknown to us.

## Speed, full model
- 896x512, 25 fps, 5 s, RTX PRO 6000 with 264 GB RAM: 15.8 s a step, 16 steps [4]. 1280x720: about 43 s a step.
- V (RTX 5090, slow SSD): 6 s at 896x512 in 6.5 to 8 min; at 720p about 17 min [11:31 to 11:58]. The same card took 2:11 with a fast SSD and 6:56 with a slow one [13:03]. Look at SSD speed and RAM when renting, not only at the card.
- Needs about 200 to 340 GB of disk [4:38].

## Preview: facts for a test
- 72 GB model + 13.5 GB finisher for 1080p + 52 GB text reader + 2.8 GB VAE; about 64 GB free RAM; no partial offload [6].
- **Always 10 s.** One picture, used as a reference and fitted with bars, not as an exact first frame in this pack [6]. No last picture.
- 540p 50 steps 15.8 min; 1080p 50+5 steps 33.3 min on one RTX PRO 6000 [7]. LTX-2.5 makes our 3 s at 1088p in 190 to 203 s.
- The sound decoder is Stable Audio Open, under its own licence. We throw the sound away.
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
| 12.5 fps is choppy for realism | 16:41 | shown | 24 or 25 fps only |
| The 6-step shortcut loses objects and waves | 17:41, 18:34 | shown | full steps for anything we keep |
| **Fast body turns went wrong in half of the author's 12 tests**; fast jumps smear | 21:59, 22:22 | said | our banked turn is exactly this: MAGI-2 is no sure cure |
| "Seedance 2.5 quality" | 18:02 | said | opinion, one day after release |

## Draft request to Sand AI (NOT sent; owner approves the exact text)
Subject: Commercial licence for MAGI-2, small film studio
> Hello, we are a small AI film studio in North Macedonia. We would like to test MAGI-2 on a rented single-GPU server and, if it suits us, use it for short films for our own promotion and for clients. No hosted service and no model training. Could you tell us the terms and the price of a written commercial licence, and whether you can permit an evaluation first? Thank you.

## Sources
1. Sand AI, MAGI Model Community License v1.0, sections I.6, III.1, V.3. https://huggingface.co/sand-ai/MAGI-2/blob/main/LICENSE
2. Artificial Analysis, image to video. https://artificialanalysis.ai/video/leaderboard/image-to-video
3. mamad8c, ComfyUI-MAGI2-Mamad. https://github.com/mamad8c/ComfyUI-MAGI2-Mamad
4. Hearmeman, Magi2-ComfyUI-HmAI. https://huggingface.co/Hearmeman/Magi2-ComfyUI-HmAI
5. Sand AI, MAGI-2 preview. https://huggingface.co/sand-ai/MAGI-2-preview ; https://github.com/SandAI-org/MAGI-2-preview/blob/main/LICENSE
6. colinb83, MAGI-2-preview-NVFP4, and node pack. https://huggingface.co/colinb83/MAGI-2-preview-NVFP4 ; https://github.com/Colnb83/comfyui-magi2-native
7. magi2free-labs, benchmarks (sells hosted MAGI-2). https://github.com/magi2free-labs/magi2-benchmarks
