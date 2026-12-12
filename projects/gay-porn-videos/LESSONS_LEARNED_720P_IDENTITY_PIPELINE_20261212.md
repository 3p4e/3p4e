# Lessons learned — DD/AZ 720p two-identity video pipeline

> **Period covered:** 2026-12-08 through 2026-12-12  
> **Branch:** `project/gay-porn-videos`  
> **Evidence standard:** every result below is taken from saved logs, metric JSON files, ffprobe/frame analysis, SFace measurements, visual inspection, or Vast.ai API responses. Where a route was not completed or a term remains unconfirmed, it is listed as open rather than inferred.

## 1. Executive summary

The arc solved one specific hard problem: **preserving two distinct real-person identities in a clean 1280×720 two-man video without post-hoc face swapping, watermarks, skeleton artifacts, or scene recomposition.**

The passing route is:

1. Render each man **solo** at waist-up 1280×720 with JuggernautXL + OpenPoseXL2 + his own SDXL LoRA.
2. Matte each solo render tightly and composite both onto **one uniform studio wall** without img2img fusion over the faces.
3. Build a **native 720p thin-limb driving clip** aligned to the plate's actual InsightFace head centers.
4. Animate with **Wan 2.2 Fun VACE high+low fp8 + LightX2V 4-step LoRA** on a 48 GB GPU.
5. Pull home, run ffprobe/motion/luma/contact-strip/visual/SFace gates, and destroy the rented box only after validation passes.

The verified deliverable is [`vace_720p_v10.mp4`](../../media/ddaz_clips_720p/vace_720p_v10.mp4). Both identities pass **85/85 frames at SFace ≥0.50**, with zero frozen frames, zero black frames, zero skeleton lines, and zero center wall seam.

This is a **technical identity-and-composition proof**, not yet proof of the full motion/narrative sequence. The current clip is a 5.312-second standing/sway proof with no audio. Driving an actual two-man motion beat is the next step.

## 2. Verified final result

| Gate | Measured result |
|---|---|
| File | `media/ddaz_clips_720p/vace_720p_v10.mp4` |
| SHA-256 | `15bae414e023f2679fee0ecbbb0d7925b35e9e407dec1ffe784e2a9c34013a74` |
| Stream | h264, 1280×720, 16 fps, 85 frames, 5.312 s, no audio |
| Motion | frame-diff mean 0.904, min 0.125, max 12.743; **0 frozen frames** |
| Luma | mean 160.57, std 3.90, min 142.59, max 162.02; **0 black frames** |
| Detail | `detail_std_mean` 43.56 |
| DD, left | detected 85/85; own-centroid mean 0.586, min 0.557, max 0.630; cross-identity AZ mean 0.181 |
| AZ, right | detected 85/85; own-centroid mean 0.579, min 0.560, max 0.604; cross-identity DD mean 0.169 |
| Visual | two consistent adult men, intact eyes/mouth, natural skin texture, no morphing, no red/green skeleton lines, no wall seam |
| Stage 2 render | 410.2 s on Vast box `65485957`, Delaware RTX A6000 48 GB |
| Box close-out | queue verified empty → API destroy HTTP 200 → verified absent from `/instances/` |
| Final Vast credit | **$1.8755** |

Raw gate artifacts are saved in `media/ddaz_clips_720p/analysis/`:

- `vace_720p_v10_metrics.json`
- `vace_720p_v10_sface.json`
- `vace_720p_v10_strip.png`
- `v10_f40_full.jpg`

The standing-rule contact strip was also mirrored to `media/perseus_assets/analysis/ddaz_vace_720p_v10_strip.png`.

## 3. What failed, and what each failure actually proved

| Approach | Observed result | Grounded diagnosis |
|---|---|---|
| Early self-hosted SDXL keyframes | ~7.3 s/frame; painterly look, extra subject, mangled hand | Composition/anatomy defects must be fixed in the plate; prompt clauses alone do not repair plate geometry. |
| LUSTIFY SDXL v1–v3 keyframes | Only one wide plate passed SFace in v1; later two-man and M/M-LoRA plates still failed visual composition | SFace alone is not a plate gate. Subject count, pose, anatomy, and framing require full-resolution visual review. |
| Wan 2.2 Animate-2 chained swaps | Longer 20-step CFG 3.5 pass still leaked a `JAROVZONE` watermark, reimagined standing framing as a bed scene, and failed in-motion identity | Animate-2 did not preserve the required geometry or exact identity in this setup; reference trimming alone did not fix watermark leakage. |
| VACE + InstantID / plate-first attempts | Motion and composition promising, but plate face gates often detected zero usable faces or failed identity | A VACE clip cannot recover identities that were never locked in its source plate. |
| 1024×576/832×480 full-body + post-hoc `inswapper_128` | Small or occluded faces; embrace hid faces in part of the reference | Position-based left/right assignment is unsafe; small faces below the detector's reliable crop range are not a viable identity target. |
| Full-body 720p + post-hoc swap (`v5_hq`) | Clean standing video, but true SFace **DD 0.138 / AZ 0.072** vs 0.50 floor | Faces were only 69×89 px. InsightFace's 128 px swapper produced generic faces; 2× upscale and multi-card ensembles did not rescue identity. |
| Global dual-LoRA render (`lora_midplate.png`) | Left DD passed at 0.573; right face leaned DD 0.522 / AZ 0.381 | Loading both LoRAs globally contaminates identity conditioning. Each identity needs its own solo render. |
| Full-frame upscale/inpaint | Head melted into a neck patch at 0.70 denoise; `VAEEncodeForInpaint` + `LoadImageMask` produced a gray rectangle | Inpaint graph/mask wiring and denoise must be proven on a crop before trusting a full plate. |
| Global img2img wall fusion | DD dropped to 0.424–0.501 and AZ to 0.334 | Even mild global fusion (0.22–0.30) degrades a previously locked identity. Do not run img2img over passing faces just to hide a seam. |
| Tight GrabCut on split backgrounds | Removed the visible wall seam without touching face pixels | Pixel-preserving person-only matting is preferable to global generative fusion when both solo plates already pass. |
| Cropped thick 16 px stick figure (`v8`) | Identity passed for DD, but red hip/spine annotation bars bled onto skin | Do not crop a full-body OpenPose-style drawing into a waist-up driver. Draw native waist-up controls at final resolution. |
| Thin-limb v9 | All lines/seam gone; DD 0.580 mean, but AZ 0.469 mean after VACE softened the 0.508 plate score | Passing the plate by a hair is not enough; budget for VACE softening and raise the weaker plate identity before rendering. |
| **Solo-LoRA + tight matte + thin-limb driver + VACE (`v10`)** | **DD 0.586 and AZ 0.579 means; 85/85 frames ≥0.50 for both** | **Working recipe.** Stronger AZ LoRA weight on the solo plate supplied the margin needed after VACE. |

## 4. The identity lessons that matter most

### 4.1 Face size is a hard constraint, not a cosmetic preference

- The local InsightFace/SFace gate uses a **0.50 cosine floor** against enrolled 128-d centroids.
- Full-body 720p faces of **69×89 px** failed both detection reliability and post-hoc swap quality.
- Waist-up plates produced faces around **145–159 px wide**, and the final video retained mean detected faces of **134.5×190.3 px (DD)** and **143.0×205.3 px (AZ)**.
- Upscaling a small crop before `inswapper_128` does not add real facial detail. Do not treat super-resolution or an embedding ensemble as a substitute for starting with a larger, clearer face.

### 4.2 Lock identity in the still plate before spending video compute

A plate must pass **both** numeric and visual checks before Stage 2:

1. Intended subject count and left/right positions.
2. SFace against the intended centroid **and** against the other person's centroid.
3. Face size comfortably above the 112 px floor.
4. Full-resolution inspection of eyes, mouth, hair, neck, hands, and anatomy.

Video generation can soften identity by roughly 0.04 SFace points in the observed setup. A plate at 0.508 is therefore not a safe production lock; AZ at 1.30 LoRA weight reached **0.614 on the plate**, which left enough margin to stay at **0.579 mean in video**.

### 4.3 Never load two person LoRAs globally for a shared two-man plate

Global loading caused cross-contamination even when the prompt described separate people. The verified alternative is deliberately unglamorous:

- one solo render per person;
- one LoRA active per render;
- tight person-only GrabCut matting;
- one shared background;
- no generative fusion over the passing faces.

Exact passing settings:

| Person | LoRA | Seed | Weight | Plate result |
|---|---|---|---|---|
| DD | `dd_ohwx.safetensors` | `20261212` | `0.90` | DD 0.592 / AZ 0.122 on final plate |
| AZ | `az_ohwx.safetensors` | `20261213` | **`1.30`** | AZ 0.614 / DD 0.188 on final plate |

Shared sampler settings for the solo plates: JuggernautXL v6 + OpenPoseXL2, 1280×720, 30 steps, CFG 5.5, `dpmpp_2m_sde`, `karras`. Individual render time was about 10–12 s; the six-render AZ strength sweep took about 66 s total.

### 4.4 Driving controls must match the final crop and the actual plate

- Native 1280×720 controls avoid scaling thick annotation strokes into visible skin artifacts.
- Use **4–5 px limbs**, no 16 px full-body hip/spine bars.
- Head circle radius ≈ `0.44 × face width`.
- Align controls to the plate's measured InsightFace head centers: `(390, 174)` and `(903, 174)`.
- Subtle breathing/sway is enough for an identity proof; larger motion must be introduced as a separate gated test, not assumed to inherit the standing proof's stability.

## 5. Reproducible scripts and artifacts

| Purpose | Path |
|---|---|
| Solo-LoRA plate builder + tight matting | `tools/vast/build_ddaz_unified_plate.py` |
| Native thin-limb driver + Wan 2.2 Fun VACE renderer | `tools/vast/run_ddaz_vace_720p.py` |
| Detailed pipeline report | `projects/gay-porn-videos/LORA_UNIFIED_PLATE_PIPELINE_20261212.md` |
| DD source plate | `media/ddaz_clips_720p/sources/dd_solo_20261212_s090.png` |
| AZ source plate | `media/ddaz_clips_720p/sources/az_solo_20261213_s130.png` |
| Final unified plate | `media/ddaz_clips_720p/plate_v10_clean.png` |
| Verified clip | `media/ddaz_clips_720p/vace_720p_v10.mp4` |
| SFace gate | `tools/gate_proof.py` |
| Stream/motion/luma/strip analysis | `tools/analyze_clip.py` |

Model files expected by the scripts are documented in their docstrings. Standard ComfyUI folders are required; weights in unscanned nested folders produce empty loader combo boxes.

## 6. Vast.ai infrastructure lessons

These are operational lessons from repeated failures and from `higgsfield/64_DEPLOYMENT_LESSONS_AND_GUARDS.md`:

1. **Read credit before renting.** At `$0`, Vast contract creation can return `success: true` yet never provision a box.
2. **Use the assigned proxy SSH endpoint** (`sshX.vast.ai:ssh_port`) from `/instances/{id}`; never guess a hostname or port. Poll instance readiness and use bounded SSH retries.
3. **Inject keys with minimal `onstart`.** `template_hash_id` is silently ignored. Write keys atomically, start `sshd` only if absent, and never flap/restart `sshd` mid-handshake.
4. **Never guess an image tag.** Use the offer's own `image`/`image_uuid`, or omit `image` to use the offer default.
5. **Measure real host bandwidth before downloading ~49 GB.** One California RTX 3090 host delivered only ~1.58 MB/s, which implied ~8.7 hours for ~49 GB and would exhaust credit. Stop that bootstrap and switch to a verified fast host; the working Delaware A6000 host had multi-Gbps downlink.
6. **Size VRAM for the actual graph.** 1280×720 Wan 2.2 14B VACE needs a 48 GB-class box in the tested workflow. Do not treat a slow or memory-insufficient 24 GB box as a model-quality verdict.
7. **Avoid fragile interactive heredocs.** Write scripts locally, upload atomically, launch detached with `nohup`, and persist logs/markers on the box. Poll the log and output file rather than trusting a disconnected SSH session.
8. **`scp` uses uppercase `-P` for port.** Lowercase `-p` means preserve times.
9. **Verify output by content, not existence.** A file can exist while incomplete, corrupted, concurrently written, or below identity gates.
10. **Persist newly discovered infrastructure values immediately** in the appropriate project state/secrets/doc file, and read them back before use. Never commit credentials or biometric reference data.

## 7. Mandatory arrival analysis and lifecycle rule

Every pulled clip must be analyzed before it is called successful:

1. `ffprobe` stream spec: codec, resolution, fps, frame count, duration, audio.
2. Per-frame motion: frame-diff mean/min/max and frozen-frame count.
3. Luma stability: mean/std/min/max and black-frame sweep.
4. Five-frame contact strip + full-resolution beginning/middle/end visual inspection.
5. Beat check: does the action intended by the prompt/driver actually appear?
6. Identity/SFace gate where applicable: every detected face attributed to the correct centroid, not just the best of five frames.

Lifecycle rules:

- Pull deliverables and logs home to project storage first; never to a public web root.
- **Pass all gates → destroy the rented box.** Verify queue empty before teardown and verify absence through the provider API afterward.
- **Fail a gate → keep the proven warm box only while actively diagnosing/rendering.** Never destroy on a failed gate merely to close out.
- Watch for >15 minutes of inactivity or a mid-job idle stall; inspect and unstick.
- If work is finished and the box is idle for a prolonged period, **stop rather than destroy** and alert the user. Stopped boxes still bill disk storage.
- Between sessions on a verified fast host, destroy rather than paying to cache weights; re-pulling ~49 GB at multi-Gbps is far cheaper than prolonged disk storage.
- Credit exhaustion is data loss; preserve pulled outputs and exact box/rate/time records.

## 8. Model, consent, and provider boundaries

- Director consent/likeness records for DD and AZ are documented in `CONSENT_AND_LIKENESS_RECORD.md`. Biometric card images and `.env` secrets remain out of Git.
- **LTX-2.x is disqualified for explicit content** under its Community License/AUP, including self-hosted use. Self-hosting does not waive that restriction.
- Wan 2.2 weights are Apache-2.0, but model license is separate from hosting/provider terms. No commercial hosted explicit-generation route has been established as cleared in this repository.
- Kandinsky 6.0 Lite was researched and selected at one point, but the passing arc did not depend on K6; do not cite K6 as validated for this identity-locked result.
- Earlier Wan 2.2 Animate-2 watermark leakage is an observed output defect, not evidence about every possible Animate-2 configuration.
- All depicted people must be unambiguously adults, and consent/provenance must remain attached to any future scene work.

## 9. Current state and what remains unproven

**Proven:**

- Two-person 720p identity lock across all 85 frames.
- Clean composition with no post-swap artifacts, watermarks, skeleton lines, or scene recomposition.
- A repeatable solo-LoRA → matte → thin-limb → VACE workflow on an RTX A6000 48 GB box.
- Correct pull → analyze → destroy close-out.

**Not yet proven:**

- Larger two-man interaction motion while preserving the same per-frame identity margins.
- Occlusion handling when the men lean together.
- Longer multi-shot continuity, audio, or final edit assembly.
- Total all-in cost per accepted production shot, including bring-up, weight download, failed takes, retrieval, and storage.
- Commercial explicit hosting clearance; no claim of written provider permission is made here.

## 10. Next actions

1. **Build the next driving clip locally first.** Use existing reference/driving media and pose data to design one waist-up two-man interaction beat whose head/torso trajectory matches `plate_v10_clean.png`; reject any frame that hides a face or moves a head outside the locked plate geometry.
2. **Preflight the next paid box before weights:** credit check, assigned proxy SSH readiness, real HF download probe, and ≥48 GB VRAM verification.
3. **Run one capped motion proof** with the unchanged v10 plate recipe and LoRA weights; pull and run all six arrival gates before any destroy.
4. **Report per-clip economics** from actual box rate, provision time, download time, render time, retrieval time, and retry count rather than quoting Stage 2 render time alone.
5. **Keep documentation synchronized** when motion, occlusion, or a new model changes any measured threshold.

## 11. Bottom line

The important shift was architectural: **stop trying to repair identity after video generation.** Identity is now locked once in pixel-preserving solo-LoRA plates, protected through compositing, supplied with matching final-resolution pose controls, and only then animated. That change turned a sequence of visually plausible but identity-failing clips into a measured 85/85-frame two-identity pass.
