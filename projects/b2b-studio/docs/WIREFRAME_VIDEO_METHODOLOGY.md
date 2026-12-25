# Wireframe / previz-guided video methodology (single entry point, 24 Dec 2026)

Branch: `claude/wireframe-video-methodology`. Consolidates `PREVIZ_AND_REVIEW_WORKFLOW_2026-12-21.md` and `VIDEO_PIPELINE_REVIEW_2026-12-22.md`
(still the evidence and decision records) and adds the wireframe guide mode. Base rules: `VIDEO_STANDARD_PRACTICE.md` (LTX-2.5 for all films,
Wan 2.2 as second model, positive prompts, premium and non-slop, owner approval at every gate, no Higgsfield generation).

## 1. The idea in one paragraph
For the few shots where the camera move IS the film, we build a cheap 3D stand-in scene (free, local, CPU), render the planned camera path from it as
a **guide video** (depth, camera-only depth, or wireframe), and give that guide to the video model (LTX-2.5 IC-LoRA control, or Wan 2.2 Fun Control / Camera)
together with an approved photoreal keyframe. The guide carries motion; the keyframe carries identity and light; the prompt carries style.
Everything else (calm product, atmosphere, food, people) stays text + keyframe.

## 2. Guide modes (render/previz, `node render.mjs <shot> <mode>`)
| Mode | Output folder | What it is | Use |
|---|---|---|---|
| (none) | `out/<shot>` | beauty render, low-poly | review of timing, framing, contact sheet |
| `depth` | `out/<shot>_depth` | grey depth, near = bright, per-shot range | LTX depth control; diagnostic when it contains invented product blocks |
| `camera` | `out/<shot>_depthcam` | depth of neutral parallax columns only, product hidden | **delivery guide for client product shots** (no invented geometry) |
| `wire` | `out/<shot>_wire` | wireframe, white edges on black, full scene | edge/Canny-style control candidate; layout and framing checks; **new 24 Dec** |
| `wirecam` | `out/<shot>_wirecam` | wireframe of the parallax columns only (product hidden) | edge-style camera-only guide; **new 24 Dec** |
| `clay` | `out/<shot>_clay` | grey playblast, product lighter than a plain ribbed set | official Layout-To-Render guide at 1.0; `previz.html` shots only; **new 25 Dec** |
Free and local (about 20 s for 121 frames at 1280x704, 24 fps, CPU). Tested on fs04 (First Stroke glide): both wire modes render, edges are clean;
whether an edge guide beats the depth guide for LTX is NOT yet known (needs the A/B test, section 5).

## 3. Rules that make a guide safe
1. **Camera only for client products.** A guide from generic blocks pushes the model toward block shapes and breaks "no invented machine geometry". Use `camera`/`wirecam`.
2. Frame counts are 8n+1 (73 = 3 s, 97 = 4 s, 121 = 5 s). Match the guide to the clip length exactly.
3. Keep particles, dust and glow out of guides; set depth near/far per shot (`depth_near`, `depth_far`, `depth_far_cam`).
4. Previz stills are never keyframes. Keyframes are photoreal, from an image model, and visually approved by the owner.
5. H3 material never enters this pipeline (licence). Guides and previz contain no client private data.

## 4. Pipeline v2 with gates
0 concept and shot table (antialgorithm, video-shotcraft) -> owner OK | 1 previz decision (section 6) | 2 optional CineBox timing sheet |
3 three.js previz + guides (`depth`, `camera`, `wire`, `wirecam`) -> fresh reviewer agent, then owner OK | 4 photoreal keyframes -> owner approves each |
5 A/B test once per box (section 5) -> owner approves spend | 6 batch render, one-shot first, pull and checksum | 7 review: our frame sheets **plus Higgsfield
precision analysis per shot** (standard practice 4b; about 1 credit per shot; a CLEAN never clears a shot) -> owner decides | 8 edit, end card, AI label, music; back up,
swap, Cloudflare purge.

## 5. The test that settles it (needs a GPU hour and owner approval)
Shot fs04, same keyframe, same seed, same prompt: A text-only | B06 / B09 camera depth guide | **E06 / E09 wirecam guide (new)** | optional C Wan 2.2 Fun Camera/Control |
diagnostic D09 full depth (never for delivery). Score with `render/ab_test.py` (`plan`, `build`, `discover`, `score`). Pass: one continuous glide, camera follows the previz
path at 25/50/75/100 %, no new machine shape, no slop. Record setup minutes, seconds per clip, VRAM, credits. Fail or tie: previz stays a planning tool and prompt source.
**Added 25 Dec:** E06 / E09 (`--wire-guide`) and L10 (`--layout-guide`, the official Layout-To-Render method at 1.0). L10 is diagnostic only unless `--layout-accurate` states that
the proxy geometry comes from official photos or CAD. Score with `--motion-ref` = the camera-only depth guide: the beauty previz shows no movement mid-glide.

## 6. When to use it
ALL true: the camera move is the point; subject simple and rigid (vehicle, machine, architecture, product on a rail); no hands or faces; the move failed or drifted in text-only
tests. Skip for beauty shots, atmosphere, crowds, food, people. Expected share under 10 % of clips.

## 7. Status on 24 Dec 2026
| Item | State |
|---|---|
| three.js previz, depth, camera-only guide, wire, wirecam | done, tested on fs04 (free) |
| CineBox blocking, cinebox-previz skill | done (aid only) |
| ab_test.py plan/build/score | done; wire and layout variants added 25 Dec, tested locally (no GPU render yet) |
| Photoreal keyframes for First Stroke | not made; need image-model GPU time and owner approval |
| A/B test on a GPU | NOT run (no GPU credit: Modal closed, AMD credits pending) |
| Higgsfield analysis as QA | piloted, adopted (about 1 credit per shot) |
| Guides on LTX-2.5 22B distilled **bf16** | Works: AZ project, 30 Nov-1 Dec, Layout-To-Render IC-LoRA at 1.0; motion followed, fast spins melted (corrected 25 Dec) |
| Guides on our **int8** ComfyUI path, on product shots, and any gain over text-only | UNVERIFIED |
