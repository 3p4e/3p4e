# Three more tutorials against our standard practice (26 Dec 2026)

Part 3, after `LTX25_VFX_TUTORIALS_LEARNINGS_2026-12-25.md` (S1-S3) and `AI_FILM_TUTORIALS_LEARNINGS_PART2_2026-12-25.md` (S4-S10). With these, all 15 documents in the owner's folder are read.
Read in full as transcripts; S11 and S12 in the original Korean. **The videos were not watched**, so results are "said", not "seen". Tags are `[source minute:second]`. Method in our own words.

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
- **Cheap test:** one portal shot, same first picture, same three seeds, detailed clay against plain boxes. If boxes hold, building a scene takes much less time. If the car turns boxy, the question is closed.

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

## 9. What to test, in this order (nothing is rented; needs the owner's yes)
1. **Boxes against detailed clay** on one portal shot (section 5). Six clips; at the 150 to 245 s per guided clip measured on 25 Dec, 15 to 25 minutes of render time plus setup. Decides how much modelling every future guided film needs.
2. **Picture first**: one shot with a wrong position, repaired once by text and once by a new picture, three seeds each. Confirms lesson 1 on LTX.
3. **Expression with thoughts, longer shot**: only when a film needs a face.
Tests 1 and 2 fit into one rental, and next to the test "brief with size and weight" that is already planned.

## References
Videos and web pages have no page numbers; minutes are given in the text.
1. S11: Deno. "Realistic AI Video Tutorial (Muse Video 2 + Opus 5.6)" (Korean title; the document carries the English one). https://www.youtube.com/watch?v=6eOvZnWAmPc (owner's transcript; video not watched)
2. S12: Deno. "Making a Video from a GPT6.3 Astra C++ Previz - Seedance 2.6" (Korean). https://www.youtube.com/watch?v=SlE8oO2WQDU (same)
3. S13: Dan - Smart Tutorials. "VoxCPM 2 Review + Tutorial - 2026". https://www.youtube.com/watch?v=vewPHw0kBwI (same)
4. Lightricks. *LTX-2*, README, section on writing prompts ("Keep within 200 words"). https://github.com/Lightricks/LTX-2 (read 26 Dec 2026)
5. Layout-To-Render card. https://huggingface.co/Lightricks/LTX-2.5-22b-IC-LoRA-Layout-To-Render (read 25 Dec 2026)
6. TechNode, "ByteDance launches Seedance 2.6 with improved video editing and extension", 16 Dec 2026. https://technode.com/2026/12/16/bytedance-launches-seedance-2-6-with-improved-video-editing-and-extension/ (search summary only; no open weights mentioned)
7. Our own tests: `EXACT_3D_TO_AI_VIDEO_2026-12-25.md` section 7, `WIREFRAME_VIDEO_METHODOLOGY.md` section 5, `SYNTHETIC_VOICES_VOXCPM_2026-12-25.md`
