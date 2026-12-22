# Video pipeline review: previz, skills and tutorials (22 Dec 2026)

Owner request: revise and sanity-check the video workflows and directions tried since 21 Dec, and find the best way to integrate
them into our scope and purpose. This file is the decision record. The base rules stay in VIDEO_STANDARD_PRACTICE.md (LTX-2.5 for all
generations, positive prompts, owner approval at every gate, no Higgsfield, premium and non-slop).

## 1. Scope and purpose (what this is for)
We sell short, premium, music-only AI films (sector films, brand concept films, pitch pages). Most of the volume is calm product and
atmosphere shots (hundreds of 5 s clips) where a plain keyframe + text prompt is enough. A minority are camera-critical hero shots
(a glide, a tracking move, a reveal, a crossing) where the camera path IS the film and text prompts alone drift. Previz and guides only
earn their cost on that minority. Everything below follows from that.

## 2. Sanity check of each direction

| Direction | Verdict | Why (evidence) | Action |
|---|---|---|---|
| Tutorial 1: Claude video editing (rough cut, storyboard, hyperframes, sound) | Mostly not our job; 6 ideas adopted | It edits talking-head footage (dead air, filler words, lip sync). We have no raw footage and no speech. Per-beat clips, independent verifier, notes and templates match or improve what we do | Adopted items kept (PREVIZ_AND_REVIEW doc). Rough-cut, Earshot, captions-from-speech parked as options |
| Tutorial 2: 3D previz -> Seedance via Higgsfield | Principle sound, tool excluded | The idea is a rendered camera reference that the video model follows. Seedance/Higgsfield are paid and owner-excluded | Replace the model with LTX-2.5 (default) or Wan 2.2 (second model) |
| Previz as guide for LTX/Wan | Real feature, but NOT verified on our setup | Verified in docs: LTX IC-LoRA has Depth, Canny, Pose and a Union Control (camera move comes from the reference video, the prompt sets style). Wan 2.2 has Fun Control (canny/depth/pose/trajectory) and Fun Camera (pan/zoom presets). NOT verified: IC-LoRA built for our LTX-2.5 22B distilled int8 weights (several LoRAs are for LTX-2 or 2.3), VRAM headroom, ROCm on AMD, quality on product shots | One paid A/B test decides (section 5). Until then previz = text/camera plan + composition guide only |
| Our own earlier use: previz stills as keyframes | Wrong, dropped | Flat blocks, not premium; the standard says the keyframe carries identity and light | Previz stills are guides only; keyframes are photoreal and owner-approved |
| three.js previz (render/previz) | Keep as the STANDARD previz | Detailed models, shadows, exact depth (now exported, see 3). 1280x704, 24 fps matches LTX | Add depth render (done), use for hero shots |
| CineBox (tools/cinebox) | Keep, demoted to fast blocking | Fast shot-table blocking in minutes, but no depth output and simple geometry. I added it next to three.js, so the two overlap | Use only to block timing and lenses before the three.js build. Do not extend it |
| cartoon-3d-short | Not a previz tool | It makes vertical story shorts in Remotion with characters; heavy. I should not have listed it as previz | Keep only for teasers, as in CLAUDE.md |
| youtube-to-agent | Useful, blocked here | YouTube bot-check blocks the cloud server (tested). Works on the owner's machine or with pasted transcripts | Use pasted transcripts; never use browser cookies without approval |
| AMD credits route | Unproven for LTX | AMD documents ComfyUI + Wan 2.2 on MI300X; no source found for LTX-2.5 on ROCm. Credits not yet granted | Compatibility shot first; Wan 2.2 is the fallback |
| Paid Modal / Higgsfield | Closed | No funds; owner excluded Higgsfield | Nothing to do |

### Problems I found in my own recent work
1. **Geometry invention.** The First Stroke previz carries a generic rail and carriage. A depth guide made from it would push LTX toward that blocky
   shape, which breaks the Technogym rule (no invented machine geometry). For product shots the guide must carry camera motion only.
2. **Clip lengths.** The portal previz cut shots at 3 s. LTX frame counts must be 8n+1 (73 = 3 s, 97 = 4 s, 121 = 5 s); the job file must use them.
3. **Noise in guides.** Particles and dust are in the beauty render and would pollute a guide; the depth render must exclude them.
4. **Depth range.** A wide near/far range gives a flat grey guide. Range must be set per shot (done for fs04: 2.2 to 5.6).
5. **Over-tooling.** Three previz routes (CineBox, three.js, cartoon-3d-short) is one too many. Now one standard and one blocking aid.

## 3. What was added today (free, local)
Depth-map export from the three.js previz: `node render.mjs <shot> depth` writes `out/<shot>_depth/` frames and mp4 (near = bright, grey, black
background). Exact depth, so no Depth-Anything estimate and no noise. Per-shot range via `depth_near` / `depth_far` in `shots/<shot>.json`.
Tested on fs04 (121 frames, about 1 min on CPU, contrast checked). This follows the clay-guide recipe already in VIDEO_STANDARD_PRACTICE section 10.

## 4. The integrated workflow (v2): stages and gates
| # | Stage | Tool | Output | Gate |
|---|---|---|---|---|
| 0 | Concept, shot table | antialgorithm, video-shotcraft | shots (id, seconds, lens, one action each), frame counts as 8n+1 | owner approves brief |
| 1 | Previz decision | rule in section 6 | yes/no per shot | none |
| 2 | Block (optional) | CineBox | timing and lens sheet | none |
| 3 | Previz | three.js previz | beauty mp4 + depth mp4 + contact sheet | fresh reviewer agent, then owner OK |
| 4 | Keyframes | image model on GPU box (Qwen-Image-Edit on the clay frame, strength 0.5 per section 10) | photoreal start frames | owner approves each keyframe visually |
| 5 | A/B test (once per box) | LTX-2.5, text-only vs depth guide | decision recorded in this file | owner approves spend |
| 6 | Batch render | ltx_batch.py / modal / AMD scripts, one-shot first | clips, checksums | pull and checksum, app/VM stopped |
| 7 | Review and regen | slop protocol (standard practice sections 3-4) | pass or regen | frame-checked before the owner sees it |
| 8 | Edit and ship | ffmpeg skill, end card, AI label, music | film | owner approves; back up, then swap live, then Cloudflare purge |

## 5. The one test that settles the previz question (first GPU hour, owner approval needed)
Shot: First Stroke fs04, same keyframe and seed.
- A: text-only prompt. B: depth guide (strength 0.6 and 0.9, camera-only version). Optional C: Wan 2.2 Fun Camera / Control.
- Pass if B/C: carriage glides in one continuous move; camera follows the planned path (compare a frame at 25/50/75/100 % against the previz); no new
  machine shape appears; no slop defects. Fail or tie: previz stays a planning tool and prompt source (camera words in the prompt), no guides in production.
- Record numbers: setup minutes, seconds per clip, VRAM, credit used. Do not render all 5 shots until this passes.

## 6. Decision rule: when previz is worth it
Use previz when ALL are true: the camera move is the point of the shot; the subject is simple and rigid (vehicle, machine, architecture, product on a rail); no hands or faces
are involved; the move has failed or drifted in text-only tests. Skip it for calm product beauty shots, atmosphere, crowds, food, people (bulk sector films, car
beauty clips). Expected share: under 10 % of clips.

## 7. What is free to do now, and what waits
DONE 22 Dec (free, local):
- Camera-only guide for product shots: `node render.mjs fs04 camera` (out/fs04_depthcam). Product parts hidden, neutral columns give camera parallax, so the guide carries
  the camera move and no product shape. Per-shot range `depth_far_cam`. Tested: product gone, columns visible, 121 frames at 1280x704.
- A/B test script `render/ab_test.py`: `plan` (checks frame count 8n+1, size, keyframe, cost estimate), `build` (bundle with 4 variants: text-only, camera guide 0.6 and 0.9,
  diagnostic full-depth guide; same keyframe, seed and prompt), `discover` (run on the box: lists the real guide / IC-LoRA nodes and control-LoRA files in ComfyUI),
  `score` (contact sheet vs previz, ffprobe, checksums, rough camera-motion correlation, report template). Tested locally on real previz files and stand-in outputs:
  identical clip scores +1.00, reversed clip +0.09. The correlation is a coarse hint, the owner's eyes decide.
STILL OPEN (needs the box): wiring the guided ComfyUI graph. I deliberately did not guess node names; `discover` + the runbook in the bundle say how, and LoRA/base-model match must be checked.
More free work possible: depth guides for the portal example and the car crossing, Wan 2.2 Fun Camera variant of the bundle.
Waits for the GPU (AMD credits pending): the A/B test, restyled keyframes, any render. Nothing here spends money or sends anything.

Sources: LTX IC-LoRA and Union Control docs (docs.ltx.io, open-source-model), ComfyUI LTX-2 and Wan 2.2 Fun Control / Fun Camera tutorials (docs.comfy.org), AMD ROCm ComfyUI on Instinct guides.
