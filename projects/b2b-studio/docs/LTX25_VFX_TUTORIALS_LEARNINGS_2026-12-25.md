# LTX-2.5 tutorials against our standard practice (25 Dec 2026)

Part 2 (five more videos): `AI_FILM_TUTORIALS_LEARNINGS_PART2_2026-12-25.md`.

Three YouTube tutorials, read in full from the owner's transcripts and compared with `VIDEO_STANDARD_PRACTICE.md`, the previz docs, the AZ work and
`higgsfield/59-60`. Method in our own words, short quotes only. Tags are `[source minute:second]`.

## 1. Evidence limits (read first)
| Key | Source | Point of view | Weight |
|---|---|---|---|
| S1 | "LTX-2.5 in a Real VFX Pipeline with Doug Hogan" (about 28 min) | promotes LTX | good for settings; its quality claims are the maker's side |
| S2 | "LTX 2.5 Alpha Gen is Amazing!" (about 25 min) | paid partner, says so [S2 0:09, 24:21] | useful because it lists many failures |
| S3 | "Wan 2.2 vs LTX-2.5 vs MiniMax H3" (about 25 min) | independent; one judge, one 16 GB card, two seeds per test | a hint, not a ranking |

**The videos were NOT watched.** YouTube blocks this cloud container (rate limit on the fetch, then Google's "unusual traffic" check in a normal browser). It was not
bypassed and no cookies were used. Only the public thumbnail and three small automatic stills per video were seen:
- S1: the presenter's camera in all three stills. No demonstration is visible.
- S2: a four-way check (source, matte, on black, on green) of a backlit woman, and a woman with clear goggles on green. This confirms the checking
  method; the stills are too small to judge edges.
- S3: the woman's face and a space station over a planet, with model tags. Stills cannot show motion.

So everything below is **said by the presenter** unless it is marked *official card* or *our own test*. Section 6 lists the moments still to be looked at.

## 2. Where our own docs were wrong or stale
1. **Guided LTX-2.5 was marked UNVERIFIED, but we had already run it.** The AZ project (30 Nov-1 Dec) used the official Layout-To-Render IC-LoRA at 1.0 on
   distilled bf16 (`projects/az/clay/run_mt2.py`). Motion followed the reference; fast spins melted. Still unproven: our int8 ComfyUI path, product shots,
   and whether a guide beats text-only.
2. **The planned A/B test leaves out the official method.** `render/ab_test.py` tests depth guides at 0.6 and 0.9. The Layout-To-Render card asks for a grey, blocky
   playblast at **1.0**, with a finished-look first frame made from the first layout frame *(official card)*. S1 also runs it at 1.0 [S1 9:14]. If the
   depth variants fail, we would wrongly conclude "guides do not help". Fixed 25 Dec (section 7).
3. **Frame size.** The card asks for width and height divisible by **64** for the two-stage layout workflow *(official card)*; S1 says the same [S1 9:44-10:05]. Our docs say 32, the one-stage rule.

   | Size | One-stage (32) | Two-stage / layout (64) |
   |---|---|---|
   | 1280x704, 704x1280, 1920x1088, 768x1024, 1216x704, 640x640 | yes | yes |
   | **1536x864** (production default in `METHOD_model_judging`) | yes | **no** (864 / 64 = 13.5); use 1536x896 or 1280x704 |
   | 1280x736 (`higgsfield/59`) | yes | **no** |
   | **1280x720** (`higgsfield/59`) | **no** | **no** |
4. **LoRA captions contradict.** `higgsfield/60` says to put the character's distinctive features first in captions. S1 says "caption the scene, never the character" [S1 3:07-4:53],
   so that the trigger word absorbs the look. One source is not proof: test both on the same dataset before the next long training.
5. **"48 GB comfortable" for training is doubtful.** S1 measured a 62 GB peak at rank 32, 960x540, 97 frames [S1 23:23]. Plan for 80 GB or the low-VRAM config.
6. **We do not have version locking.** `setup_full.sh` clones ComfyUI and ComfyUI-LTXVideo at their newest commit and takes weights from a third-party mirror. The same
   job file can give another film next month. S1 got identical output twice, but other workflows in between shifted the frames until models were unloaded [S1 26:14-26:52].

## 3. What to adopt, try and reject
| Decision | Practice | Why |
|---|---|---|
| **Adopt** | Two-stage and guided jobs: both sides divisible by 64; frames 8n+1 | official card + S1 |
| **Adopt** | Record per job: model file sha256, ComfyUI and node commits, workflow, seed. Unload models before a run that must be repeatable | S1; our gap 2.6 |
| **Adopt** | With a guide, prompt the finished look and not the geometry [S1 9:25]; never write "clay" or "3D" *(official card)* | the guide already carries geometry |
| **Adopt** | QA: compare product and wardrobe colour in the first and last frame | all three models changed the suit colour while running [S3 20:57, 22:33] |
| **Adopt** | One approved portrait; every other keyframe is an edit of that same portrait [S3 2:56-3:46] | matches our "edit the approved keyframe" rule |
| **Try** | Layout guide at 1.0 in the A/B test, with accurate proxy geometry | gap 2.2 |
| **Try** | Wan 2.2 for one explosion/physics shot and one mechanical-assembly shot, against LTX with the same keyframe | S3 scored Wan 9 to LTX 6 and 9 to 7; LTX's fin "melted" and its robot had rubber legs |
| **Try** | Character LoRA only inside a grown, feathered mask when more than one person is in shot [S1 23:48-25:51] | the LoRA leaks onto everyone |
| **Try** | Alpha Gen on one shot: official product photo or end-card text placed behind a moving subject | keeps labels real instead of generated |
| **Try** | Official Water-Simulation IC-LoRA on one failed pouring shot | relevant to our pour defects; card not readable yet, no evidence |
| **Reject for now** | EXR / HDR pipeline, SDR-to-HDR | we deliver one 720p SDR MP4. In S1's test, pure white areas are invented by the model [S1 21:17]; it does not repair slop |
| **Reject** | Switching the default engine because of S3 | see section 4 |
| **Reject** | S3's "Not humanoid" style of prompt | our positive-wording rule; negatives drew swords in AZ |

**The one real conflict.** S1 says the layout method is literal: it renders the shapes it is given [S1 25:00]. Our previz uses generic blocks, and our rule is "no invented geometry".
Both hold only if client products get either a camera-only guide or proxy geometry built from official photos or CAD. Generic blocks at 1.0 would give a block-shaped machine.

## 4. Stress test: does S3 break "LTX-2.5 for all generations"?
| Test (max 18) | Wan 2.2 | LTX-2.5 | H3 |
|---|---|---|---|
| Face | 6 | **9** | 6 |
| Hands on a small object | 6 | 4 | **8** |
| Flying camera | 6 | **8** (tie, won on speed) | 8 |
| Explosion | **9** | 6 | 8 |
| Robot assembly, first + last frame | **9** | 7 | 7 |
| Running person | 6 | 7 | **8** |
| Total | 42 | 41 | 45 |
| Time per 5 s clip | 10:36 | **1:23** | 3:15 |

- No. A gap of 4 points with one judge and two seeds is noise. The useful part is *where* LTX fails: small hand actions, explosions, assembly. That matches our avoid list (standard practice, sections 2 and 3).
- LTX was about 7.7 times faster than Wan. One good take from several LTX seeds can cost less than one Wan clip, and S3 found the seed matters more than quantisation [S3 16:20-16:50].
- H3's lead with people does not change our licence rule (section 6 of the standard).
- The comparison used fast low-step versions of Wan and H3, so it says little about their full quality.

**Second reading (a fourth document from the owner, 25 Dec, is a cleaner transcript of this same video, not a new source). What it adds:**
- **Defects that a single frame hides.** A different person in the frame (a man with a beard) [8:05]; a crack that heals after the flash [14:05]; a figure walking out of smoke [14:14]; an extra arm or leg for a moment
  [18:55-19:05]; the light on the whole set turning teal [20:41]. In the robot test every clip reached the given last picture, yet two lost their large arms on the way [18:47-18:55]: a correct last frame does not prove a correct clip.
- **How it checks:** first and last frame side by side, count the fixed parts [11:50]; slow motion on the one critical second [13:16]; clips judged as A, B, C before the names are shown [2:12].
- **Three questions, 0 to 3 points each:** same thing from start to end, natural motion, did what was asked [1:49-1:57]. Short enough for our A/B sheet.
- **One job per clip:** "remove the old part, insert the new one, light comes on" within 5 s was finished by one model of three [8:15-8:32]. This supports our one-action rule.

## 5. Alpha Gen in one box (only if we run the trial)
Empty prompt; negative = one space; remap -0.4 to 1.03; save 16-bit; review on checkerboard and as a black/white matte [S1 13:00-13:41]. Official limit about 145 frames and 1088 px; longer clips ran with some change in behaviour
[S2 1:26-3:29, 9:11]. You cannot choose the subject [S2 20:11]; isolate it first with a mask and Clean Plate [S1 15:17-16:19]. Look for: shadow at the bottom, halo, holes in open mouths,
shiny badges, glints in eyes. Fixes: new seed, more pixels with fewer frames, crop. The result is a matte; edge colour still needs correction [S2 11:11].

## 6. What to look at when the videos can be opened
**Owner decision, 25 Dec 2026: frame check skipped.** Claims stay graded "said"; our own A/B test decides what we adopt. The list is kept for reference.

- S1: 7:19 ID pass; 9:14 workflow; 11:12 rough comp against final; 13:24-14:45 mattes; 18:34 HDR; 24:24 LoRA leak; 26:25 difference test.
- S2: 4:16 ghost; 7:25 halo; 12:06 mouth holes; 17:24 badge; 22:06 glass.
- S3: 5:44 face; 8:05 hands; 11:50 flight; 14:05 explosion; 18:28 robot; 20:49 run.

The run on the owner's own computer (`yt2agent fetch` then `yt2agent frames`), or the MP4 files in Drive, would let us turn "said" into "shown" or strike it out.

## 7. Next steps, in order
1. DONE 25 Dec: layout and `wirecam` variants in `ab_test.py`, `clay` mode in `render/previz`. Lesson: a plain background hides the camera move (mid-glide the first clay guide
   was a still image), so a layout guide needs set detail. The model copies that detail, so the keyframe must show the same set.
2. WRITTEN 25 Dec, owner tests on a GPU: `render/clean_box/` installs fixed versions with checksums, writes a build record and compares two renders frame by frame.
3. Owner accepts the Hugging Face terms for Alpha-Gen, Clean-Plate and Water-Simulation, so their cards can be read.
4. One GPU session for the A/B test and the Wan trial, after owner approval of the spend.
5. Legal point: the LTX licence summary says transfer of fine-tunes may need a paid licence. Check before a LoRA is ever handed to a client.

## References
1. S1: "LTX-2.5 in a Real VFX Pipeline with Doug Hogan". https://www.youtube.com/watch?v=a-nID13pasg (transcript supplied by the owner; video not watched)
2. S2: "LTX 2.5 Alpha Gen is Amazing!". https://www.youtube.com/watch?v=dKbT0x9Se-s (same)
3. S3: "Wan 2.2 vs LTX-2.5 vs MiniMax H3", Made On One, episode 1. https://www.youtube.com/watch?v=oZeskD6tke4 (same)
4. *Official card*: Lightricks, LTX-2.5-22b-IC-LoRA-Layout-To-Render. https://huggingface.co/Lightricks/LTX-2.5-22b-IC-LoRA-Layout-To-Render
5. Lightricks, LTX-2.5 model card. https://huggingface.co/Lightricks/LTX-2.5
6. Lightricks, ComfyUI-LTXVideo, example workflows for 2.5. https://github.com/Lightricks/ComfyUI-LTXVideo
7. LTX-2.x Community Licence. https://github.com/Lightricks/LTX-2/blob/main/LICENSE-2_x
8. LTX-2 paper, arXiv:2601.03233. https://doi.org/10.48550/arXiv.2601.03233 (background only)
9. Our own: `VIDEO_STANDARD_PRACTICE.md` sections 1-3, 6, 9, 10; `docs/WIREFRAME_VIDEO_METHODOLOGY.md`; `docs/METHOD_model_judging_2026-12-05.md`; `render/ab_test.py`; `projects/az/clay/run_mt2.py`
