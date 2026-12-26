# Six more AI film tutorials against our standard practice (25 Dec 2026)

Part 2 of `LTX25_VFX_TUTORIALS_LEARNINGS_2026-12-25.md` (S1-S3); part 3 is `AI_FILM_TUTORIALS_LEARNINGS_PART3_2026-12-26.md` (S11-S16). The owner's Drive folder holds ten documents: the four already covered (two are the same video) and these six new ones.
All six were read in full as transcripts. **The videos were not watched**, so every quality claim is "said", not "seen". Tags are `[source minute:second]`. Method in our own words.

## 1. Sources and how far to trust them
| Key | Video | Interest of the speaker | Weight |
|---|---|---|---|
| S4 | "3 FREE AND UNLIMITED Higgsfield Alternatives" (12 min) | sends viewers to its Discord; calls every tool great | low: one prompt per tool, no failures compared |
| S5 | "Ultra-Realistic AI Short Film With HappyWan" (17 min) | Higgsfield link, own master class | **best of the five for directing**; shows one failed first take, no count of the others |
| S6 | "One-Shot 45-Second Movie Scenes with HappyWan" (16 min) | **sponsored by Higgsfield** [S6 2:20-2:27] | low for the ranking (one take per model); useful for the defects it admits |
| S7 | "Viral 3D Shorts with Antigravity" (12 min, Hindi) | gives away own skills; edits in Filmora | useful for the working order; income claims ignored |
| S8 | "Best & Fastest Local AI Video Model? 24x Faster" (14 min) | Patreon | good: same image, prompt, size and frame count for every version; the card used for the main timing is not named |
| S9 | "Muse Video 2 Makes Absolute Cinema" (19 min) | promotes Higgsfield and a free-use offer | **best of the six for method**; gives its real hit rate and shows its failures |

## 2. The three lessons worth most
1. **Direct the scene, then write the prompt** (S5). Our prompts describe camera and action well, but rarely give **size** and **weight**, two things that make AI look fake.
2. **Pay for approval early, for rendering late** (S7, S8). Storyboard strip, then a cheap moving preview, then the final. We have the parts (keyframe sheet, previz) but not one fixed order.
3. **Use real 3D where AI video is weak** (S7). LTX struggles with mechanical assembly (S3). A Blender render from a client's own CAD keeps the true shape every time and needs no AI video model.

## 3. Adopt, try, reject
| Decision | Practice | Source | Fit with our rules |
|---|---|---|---|
| **Adopt** | Anchor size to something visible in the frame ("its head reaches the 15th floor") | [S5 12:01-12:08] | first take without this made a seagull-sized animal as big as a small plane [S5 8:44] |
| **Adopt** | Show weight through what bends and what stays still | [S5 11:29-11:45] | in positive words: "the plank stays bent, her end stays high" |
| **Adopt** | Empty locations first, with free space where the action happens, all in **one shared light** for the film | [S5 5:13-5:45] | extends "keyframe first"; helps cuts match |
| **Adopt** | One place seen from inside and outside: make both stills before any video | [S5 4:45-4:57, 12:22-12:31] | same idea as our matched end keyframes |
| **Adopt** | Each reference picture has one job: place, person or product | [S5 8:22-8:33] | clear rule for Qwen edits |
| **Adopt** | A camera move must reveal something new | [S5 10:57-11:06] | add to shot planning |
| **Adopt** | Correct a take by naming the fault, then restating size, path and end state | [S5 8:53-9:15] | instead of rewriting the whole prompt |
| **Adopt** | Three gates: storyboard strip, moving preview, final | [S7 4:54-5:46] | previz is our gate 2; no final before both are passed |
| **Adopt** | Real logos and names are added in the edit | [S7 10:00-10:16] | confirms our rule |
| **Try** | Show the effect before the product (a shadow, shaking water), then reveal | [S5 14:16-15:07] | cheap way around shots that LTX draws badly |
| **Try** | "One ordinary moment, one impossible thing" as a concept formula | [S5 7:01, 16:13-16:27] | must stay premium; the owner rejected childish looks |
| **Try** | Human camera operator (a little late, small corrections) | [S5 9:28-9:44] | only for documentary-style films; our product films need a calm camera, and fast whips are where shapes melt |
| **Try** | Blender for one mechanical or cutaway shot from client CAD | S7 method, our idea | section 5 |
| **Only if the owner reopens H3** | pi-H3, 4-step version | S8 | section 4 |
| **Reject** | Removing watermarks from free tools | [S4 11:24-12:01] | section 4 |
| **Reject** | A white picture as first frame | [S4 6:53-7:07] | gives up the control that our approved keyframe provides |
| **Reject** | Copying another channel "one to one", celebrity models, a film character's outfit | [S7 3:59-4:05, 5:53-6:20], [S5 3:13-3:32] | our reference-film and likeness rules |
| **Reject** | Letting an AI agent find and install any code it wants | [S7 3:28-3:35] | our skills are reviewed and pinned first |

## 4. Tools: what I checked beyond the videos
**HappyWan** (S5, S6). Closed Alibaba model, released 7-8 Dec 2026, no weights published, up to 45 s per clip *(web sources 6, 7)*. We cannot install it on our own box. Using it means a paid hosted service, which our rules allow only when the owner asks.
A 45 s single take is also harder to repair: S6's war scene shows the fall into the trench twice and the fix was to cut the shot out [S6 6:28-6:43]. With 5 s clips we re-render 5 s.
S6 found HappyWan better than Seedance 2.5 in every test, but with one shown take each and a sponsor that sells access to HappyWan. That is not a ranking.

**pi-H3** (S8). A real speed-up for MiniMax H3, from Stanford and Luma AI authors *(model card)*. Times for a clip of about 5 s at 768p [S8 2:24-2:47]:

| Version | Time | Against normal H3 | Against the 4-step Turbo LoRA |
|---|---|---|---|
| H3, 20 steps | 12:52 | 1x | |
| Turbo LoRA, 4 steps | 2:37 | 4.9x | 1x |
| pi-H3, 4 steps | 0:55 | 14x | 2.9x |
| pi-H3, 2 steps | 0:32 | **24x** | 4.9x |

- The headline "24x" is the 2-step version against slow H3. That version lost sharpness [S8 5:47], glowed around the eyes [S8 7:05-7:14] and forced itself to the last frame [S8 8:49-8:56]. The presenter prefers 4 steps, so **14x** is the honest number.
- It does not change our decision. The adapter carries the same H3 licence, which excludes the EU, UK, South Korea and USA *(licence text)*, so our films still could not be shown openly online.
- It does not speed up LTX. Our LTX already runs in 8 steps.
- It does not support several reference pictures [S8 11:34-11:52].
- If the owner reopens H3, test the 4-step version first: our measured H3 speed was about 7.5 min per clip on two large cards.

**Free websites** (S4). Not for studio work:
- ZSky puts a watermark on its results and the video's answer is a watermark remover. For client work that hides where the clip came from and may break the site's terms (terms not read). A watermark can also be part of the AI marking that EU rules now expect *(source 8)*.
- "Lurotion" offers MiniMax H3 at 480p. A free website does not make the H3 territory limits go away. It also offers LTX-2.5, which we already run at higher size.
- BytePlus gives 2 million free tokens per model, about 8 clips of 5 s at 1080p by the presenter's count [S4 6:06-6:25]. "Unlimited" is not true there. The owner has excluded Seedance.
- Client pictures never go to sites whose terms we have not read. The free upscaler is said to run on the user's own computer [S4 10:55-11:03]; it sharpens 480p, while we already deliver 720p.

## 5. Trial: Blender for one mechanical shot (done 25 Dec; scripts in `render/blender/`)
- **Why:** AI video invents parts. S7 found the same with AI-built models: built from nothing they look like plastic or a cartoon; a ready-made model fixed it [S7 1:05-1:21, 5:53-6:20].
- **How:** a client's CAD file or an own model, one 5 s exploded view or cutaway, our three gates, Blender's EEVEE renderer. Compare with LTX on the same shot, scored blind (A/B).
- **Limits:** needs a CAD file or a properly licensed model; free download sites have a different licence per model. Realistic materials and light take skill, so it may look worse than LTX at first.
- **Pass:** every part keeps its shape and count, and the owner finds it premium.
- **Result:** first half passed: Blender keeps every part; LTX, given the same first and last frame, added a fourth planet gear and melted teeth (one clip, distilled model, not scored blind). The owner has not judged the look yet. Times: `render/studio_box/README.md`.

## 6. Additions to the defect list
The same action happens twice [S6 6:28]; an invented logo appears on clothing [S6 9:16-9:32]; an object folds into itself [S6 11:52]; a foot slides off its support [S6 7:38-7:47]; place and direction stop making sense [S6 10:08-10:22];
wrong size [S5 8:44]; glow around the eyes at a blink [S8 7:05]; a jump towards the last frame [S8 8:49].

## 7. S9 in detail: how a four-minute trailer was kept consistent
**The number to remember:** 355 generations, 46 used in the final edit, about 1 in 8 [S9 15:30]. Even this showcase threw most of its clips away. Quality came from selection and hard trimming: a 15 s scene gave 4 s to the trailer [S9 14:24].

| Decision | Practice | Source |
|---|---|---|
| **Adopt** | **Look block:** four short headings (light, colour, lens and camera, film) at the top of every prompt. Lens and film stay the same; light and colour change with the place. A 500-rule style file failed, because the chat picked different rules each time | [S9 7:05-8:09] |
| **Adopt** | Write rules that can be carried out ("light only from the lamps in the room"), not impressions ("moody", "cinematic") | [S9 1:45-1:57] |
| **Adopt** | Settle the story before generating. A one-sentence change made finished clips useless | [S9 9:32-9:56] |
| **Adopt** | Smallest test: when one thing is wrong, test only that in 5 s, then put the fix back | [S9 6:14-6:38, 18:53] |
| **Adopt** | Turn every accepted fix into a standing rule for the film | [S9 5:08, 5:29-5:32] |
| **Adopt** | Track a prop: where it is in each shot and when it moves | [S9 10:16, 10:44-10:58] |
| **Adopt** | For a push-in write: one fixed lens, the operator walks closer, near things grow, far things keep their size. Otherwise it looks like a cheap zoom | [S9 12:06-12:22] |
| **Adopt** | Use a frame from the approved take as the place reference for the next take | [S9 12:52-12:58] |
| **Try** | Film faces from the shadow side: camera on the dark side, light from behind and across | [S9 10:07-10:38] |
| **Try** | Acting block: why the person feels it, how they hide it, when control slips | [S9 8:32-9:04] |
| **Try** | A few neutral city or detail shots as air between scenes | [S9 13:01-13:08, 15:24] |
| **Reject** | Lists of what to avoid ("no pretty tears") | our positive-wording rule; S9 uses them [S9 8:58] |
| **Not now** | Muse Video 2 through Higgsfield | hosted and closed to us; needs the owner's request. Free use is a limited offer, then 1 credit per second [S9 18:25-18:49] |

- **What does not carry over:** Muse makes a 15 s scene with seven cuts and sound in one go. LTX gives us one 5 s shot, so we cut in the edit. The tricks above are said for Muse and are **untested on LTX**.
- **What it means for our budget (our estimate):** at our measured 88 s and $0.57/h, 355 LTX clips of 5 s would take about 8.7 hours and $5. Rendering is cheap; **reviewing 355 clips is the real cost**. Plan several takes for hero shots only, and review them blind.
- S9 and S5 agree on two points: cast and empty places come before video, and corrections are given as "what I see, what I want to see".

## 8. S10: animation made only with code
S10 shows 40 animations written as code by an AI model, no video model and no images [S10 0:22-0:45]. Read from the owner's transcript, video not watched. Weak evidence: the maker chose the best results and sells a course [S10 0:45, 5:36-5:54].

| Verdict | What | Source |
|---|---|---|
| **Adopt** | Look at the film in motion before calling it done. The model there judged only still pictures and "never saw a single one of them move" | [S10 14:53-15:12] |
| **Adopt** | Check in numbers that solid parts do not pass through each other: a wing went through an arm, a sleeve through a face | [S10 13:39, 14:45] |
| **Adopt** | Motion must have a cause: the page pulls the paper up, so nothing just appears | [S10 7:36-7:43] |
| **Try** | Code animation for maps, diagrams, technical and line-drawn films: one continuous camera move, sharp lines | [S10 8:34-8:42, 12:18-12:35] |
| **Reject** | Code-made people for premium films: skin "a bit like plastic", a child "more like a doll" | [S10 15:34-15:40] |

Cost named there: about $680 at pay-per-use prices for 40 films, so about $17 each, one attempt per film [S10 0:38, 15:21].

## References
1. S4: "China Just Changed AI Video FOREVER! 3 FREE AND UNLIMITED Higgsfield Alternatives". https://www.youtube.com/watch?v=1iZdW7L1J68 (owner's transcript; video not watched; the same applies to 2-5)
2. S5: "How to Make Ultra-Realistic AI Short Film With HappyWan (Full Breakdown)". https://www.youtube.com/watch?v=XRfKURAs0nw
3. S6: "How to One-Shot 45-Second Movie Scenes with HappyWan". https://www.youtube.com/watch?v=C9veftj8RaI
4. S7: "How I Make Viral 3D Shorts with Antigravity for Free". https://www.youtube.com/watch?v=rxb1zHyatzU (Hindi; read in the original)
5. S8: "The Best & Fastest Local AI Video Model? 24x Faster on Your PC! (8GB VRAM)". https://www.youtube.com/watch?v=Ttuw-LbBi4Q
6. HappyWan entry, LLM Reference (proprietary, weights not released). https://www.llmreference.com/model/happy-wan
7. "Alibaba AI video model HappyWan creates 45-second clips with sound", YourStory. https://yourstory.com/ai-story/alibaba-ai-video-model-happywan-45-second-clips
8. European Commission, Code of Practice on AI-generated content. https://digital-strategy.ec.europa.eu/en/policies/code-practice-ai-generated-content
9. pi-H3 model card and licence. https://huggingface.co/Lakonik/pi-H3 ; method paper: https://doi.org/10.48550/arXiv.2611.22287 (not read, listed by the card)
10. S9: "Muse Video 2 Makes Absolute Cinema (Full Breakdown)". https://www.youtube.com/watch?v=s2-LIwEI2cQ (owner's transcript; video not watched)
11. Our own H3 licence notes: `MINIMAX_H3_LICENCE_AND_PLAN.md`
12. S10: "I Pushed Claude Opus 5.6 to Its Limit: 40 Animations in One Night". https://www.youtube.com/watch?v=jbFwfwpiu3I (owner's transcript; video not watched)
