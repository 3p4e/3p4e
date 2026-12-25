# Wireframe / previz-guided video methodology (single entry point, 24 Dec 2026)

Branch: `claude/wireframe-video-methodology`. Consolidates `PREVIZ_AND_REVIEW_WORKFLOW_2026-12-21.md` and `VIDEO_PIPELINE_REVIEW_2026-12-22.md`
(still the evidence and decision records) and adds the wireframe guide mode. Base rules: `VIDEO_STANDARD_PRACTICE.md` (LTX-2.5 for all films,
Wan 2.2 as second model, positive prompts, premium and non-slop, owner approval at every gate, no Higgsfield generation).

**Exact objects (gears, molecules, CAD), model choice and licences:** `EXACT_3D_TO_AI_VIDEO_2026-12-25.md` (25 Dec). This document covers low-poly guides for everything else.

## 1. The idea in one paragraph
For the few shots where the camera move IS the film, we build a cheap 3D stand-in scene (free, local, CPU), render the planned camera path from it as
a **guide video** (depth, camera-only depth, or wireframe), and give that guide to the video model (LTX-2.5 IC-LoRA control, or Wan 2.2 Fun Control / Camera)
together with an approved photoreal keyframe. The guide carries motion; the keyframe carries identity and light; the prompt carries style.
Everything else (calm product, atmosphere, food, people) stays text + keyframe.

## 2. Guide modes (render/previz, `node render.mjs <shot> <mode>`)
| Mode | Output folder | What it is | Use |
|---|---|---|---|
| (none) | `out/<shot>` | beauty render, low-poly | review of timing, framing, contact sheet |
| `clay` | `out/<shot>_clay` | grey playblast, product and room columns, soft light | **first choice**: input for LTX-2.5 Layout-To-Render (section 5a) |
| `depth` | `out/<shot>_depth` | grey depth, near = bright, per-shot range | LTX depth control; diagnostic when it contains invented product blocks |
| `camera` | `out/<shot>_depthcam` | depth of neutral parallax columns only, product hidden | stage 2 candidate. Risk: the guide shows columns and no product, so the model may print columns or lose the product |
| `wire` | `out/<shot>_wire` | visible object edges, white on black, full scene (no triangle diagonals, no see-through back edges since the fix of 24 Dec) | edge/Canny-style control candidate; layout and framing checks; **new 24 Dec** |
| `wirecam` | `out/<shot>_wirecam` | edges of the parallax columns only (product hidden) | edge-style camera-only guide; **new 24 Dec** |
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

## 5. The test that settles it (needs GPU time and owner approval)
### 5a. Stage 1: Layout-To-Render (new first choice, found 24 Dec)
Lightricks publishes an adapter trained on LTX-2.5 for exactly this job: `LTX-2.5-22b-IC-LoRA-Layout-To-Render`. Input: a clay viewport or "a blocky playblast of
simple shapes" plus a first frame that sets the look; it keeps the camera path and object placement. We already ran it at 1280x704 in `projects/az/clay/run_mt.py`;
the log there says "follows reference" (`WORKFLOW_AZ.md` pipeline 1; it failed on the face and the fast spins melted). That is evidence for motion transfer, not yet for a product glide.
- Clips: ab_A_text, A2 (below) and ab_F10_clay, 3 seeds each = 9 clips, about $1.20 of render time at $2/h (estimate at 240 s per clip, setup extra).
- Keyframe: painted over the clay's frame 0 (`kf/clay_first_frame.png` in the bundle), owner-approved. The grey frame itself is never the keyframe.
- The blocks DO appear as objects. Fine for our generic First Stroke; for a real client product the blocks must match the approved product shape, or do not use it.
- **Fix before renting: A and F run in different pipelines** (one stage int8, two stage bf16), so a win for F could come from the pipeline. Add a control A2: text-only through Lightricks' two-stage
  `ltx_pipelines.distilled`, same bf16 weights, size, seeds and keyframe. F against A2 decides; A stays as the "what we do today" reference. Not yet in `ab_test.py`.
  Small remaining difference: `distilled` checks that pictures lie inside the clip, so A2 takes the keyframe at frame 0, while F takes it at -1.
- `--image <file> -1 1.0` is right: -1 means just before the first frame, not the last frame (official card and code). The first output frame can therefore differ slightly from the keyframe.
- Size: the card's recipe is 1920x1088 (stage 1 at 960x544). Our 1280x704 runs stage 1 at 640x352. It worked in AZ; if small parts melt, repeat at 1920x1088 before failing the method.
- If the look drifts, add a middle and a last keyframe (`--image <file> <frame> 1.0`), as the card advises. Run this as its own variant.
### 5b. Stage 2: only if stage 1 fails
B06/B09 camera depth, E06/E09 camera edges, D09 full depth (diagnostic, never delivery), optional Wan 2.2 Fun. There is no depth or edge adapter trained on LTX-2.5: the
official LTX-2.5 workflow loads the LTX-2.3 Union Control adapter, and the docs say an LTX-2.3 card is not by itself a guarantee of LTX-2.5 compatibility.
### Pass rule
The LOWEST guided seed beats the text-only MEDIAN on the camera score, and the owner says yes to: one continuous glide, no new machine shape, no guide columns or lines
printed into the room, product still matches the keyframe, no slop. Record setup minutes, seconds per clip, VRAM, credits. Fail or tie: previz stays a planning tool.
### Scorer (replaced 24 Dec)
The old score compared pixels with the previz beauty render, whose background is almost empty: a clip with the identical camera path scored +0.17. The new one compares the
background motion with the real camera path (`camera.json`, written by `render.mjs`): the same clip now scores +1.00. `ab_test.py selftest` checks five known cases. It only
measures sideways moves. `ltx_batch.py` now refuses jobs with a guide; before, it ignored the guide and rendered text-only clips under a guided name.

### Tutorial example (portal2), the first real test (25 Dec)
High-detail low-poly rebuild of the tutorial scene: chiselled rocks, hewn and carved portal blocks, leaf-by-leaf trees, equipped vehicle (`scene.js`, `detail.js`, `car_detail.js`),
2x supersampled with contact shadow. Per shot, 73 frames, 1280x704: `node render.mjs portal2 clay 3` (also `wire`, `beauty`). Guides leave out light, dust and glow; the keyframe and prompt carry those.
Requested detail level: "ultra high detailed low poly" (owner, 25 Dec). The card says simple blocks are enough, so detail is a style choice here, not a proven gain.
Jobs and keyframe prompts: `render/previz/portal2_ltx_jobs.json`. Test shot: p04 (portal reveal); then p03 (side tracking).
The motion score works on p04 (same camera +0.98, reversed -0.97, still +0.17). It does NOT work on p03 (same camera scores -0.25): the camera turns with the car, and the roof load and dust sit in the
measured band. Judge p03 by eye against the clay clip.
Check frame 0 of every shot first: shot 9 used to open inside a portal pillar.

**Run on 25 Dec 2026** (`render/studio_box/exact_test/portal.py`, L40S 48 GB). How to turn a low-poly frame into a photo without moving anything, Qwen-Image-Edit-2511 fp8:
| Tried | Result |
|---|---|
| 8-step Lightning version | layout exact, but hard edges and loud colours: looks like a game |
| 30 steps from pure noise | photoreal, but car, rocks and camera drift |
| 30 steps, started from the layout picture, strength 0.72 / 0.85 / 0.92 | layout exact; plastic, model-like, nearly real |
| **same, strength 0.95, CFG 4, text written from the 3D frame** | **layout exact, sand, stone and most trees real: our setting** |
| strength 0.97 | the car moves; no gain |
| text that describes another view ("three-quarter rear view" on a side view) | the picture follows the text and leaves the layout |
| second pass over the first result; blurred start; photo as style reference | harder and noisier; soft and toy-like; copies the reference picture |
| **one plain instruction on the finished picture** ("replace the paper-like leaves with real foliage, keep everything else") | leaves become real, vehicle stays: use it for what is still polygonal |

So: **describe what the 3D frame really shows** (left, right, front, back), and name materials. Name only objects that are there: "teal-bulb plants" and "between two obelisks" each put an extra object into shot 4.

## 6. When to use it
If every part must be exact (gears, molecules, client CAD), skip the video model and render the final in Blender (standard practice, section 14).
Otherwise ALL true: the camera move is the point; subject simple and rigid (vehicle, machine, architecture, product on a rail); no hands or faces; the move failed or drifted in text-only
tests. Skip for beauty shots, atmosphere, crowds, food, people. Expected share under 10 % of clips.

## 7. Status on 25 Dec 2026
| Item | State |
|---|---|
| three.js previz, clay, depth, camera-only guide, wire, wirecam | done, tested on fs04 (free) |
| CineBox blocking, cinebox-previz skill | done (aid only) |
| ab_test.py plan/build/score/selftest | done, incl. clay (F) and edge (E) variants; not run on a GPU |
| Tutorial example (portal2) | scene, clay and wire guides, prompts and test bundle done; keyframes and GPU test NOT run (the adapter needs a valid Hugging Face token with its licence accepted; keyframes and spend need the owner) |
| Photoreal keyframes for First Stroke | not made; need image-model GPU time and owner approval |
| A/B test on a GPU | NOT run. Vast works (25 Dec, `render/studio_box`), but that setup has int8 LTX, HiDream and Blender only: still to add are the bf16 weights, the adapter, the LTX-2 code and Qwen-Image-Edit-2511 |
| Same-pipeline control (A2) | NOT built; needed before the test |
| LTX with exact first and last frames, no guide | tried 25 Dec on the gearbox: ends right, parts invented in between |
| Higgsfield analysis as QA | piloted, adopted (about 1 credit per shot) |
| Layout-To-Render on LTX-2.5 bf16 | motion transfer worked in projects/az; product glide UNVERIFIED |
| Depth / edge guides on LTX-2.5 | UNVERIFIED (adapter is trained on LTX-2.3) |

## 8. Sources
- Layout-To-Render card: https://huggingface.co/Lightricks/LTX-2.5-22b-IC-LoRA-Layout-To-Render (gated, LTX-2.x Community License)
- Official pipeline code: https://github.com/Lightricks/LTX-2/tree/main/packages/ltx-pipelines (read 25 Dec 2026)
- Union Control card: https://huggingface.co/Lightricks/LTX-2.3-22b-IC-LoRA-Union-Control
- Adapter list and compatibility note: https://docs.ltx.io/open-source-model/integration-tools/ic-lo-ra-adapters
