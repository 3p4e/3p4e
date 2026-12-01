# AZ energy-staff remake: workflow, methods tried, findings (1 Dec 2026)

Goal (owner): remake the reference choreography (a performer with a glowing double-bladed energy staff) with AZ's real face, red blades,
full-screen 16:9 and 9:16, commercial use. Every shot is reviewed by us before the owner sees it ("send only when it passes").
Rules: choreography only from the references, never the reference creator's likeness or a franchise character; no non-commercial tools;
no EU/UK/US/KR GPU boxes; AZ's frames never on a public server; every box asset pulled to the relay before the box is destroyed.

## 1. Inputs
- References: two phone screen recordings of a creator's short (upper half = performer, lower half = franchise film footage). Only the
  performer area is used: `crop=576:520:72:135`, cut into 27 shots (`clay/shots.json`, P1/P2 times). The full recording and the film
  footage are never uploaded anywhere.
- AZ: the owner's photos (photos 15 and 30 excluded), the Higgsfield Soul (approved "with hair or without"), LTX LoRA v8.

## 2. Pipelines tried, in order, and what they gave

| # | Pipeline | Face | Blades | Motion | Verdict |
|---|---|---|---|---|---|
| 1 | LTX-2.5 IC-LoRA layout-to-render (clay depth guide) + AZ LoRA, drafts 2–4 | not AZ (LoRA alone does not set the face) | erased from guide, added in post | follows reference | fail |
| 2 | Draft 5: same + **Seedream 5.5 face-edited first frames** (all 54) | **AZ, holds through motion** | light pass from the reference's detected blades: flat wedges, floating, flicker | spins melt (09, 10, 06_v) | fail on blades |
| 3 | Draft 6: same renders + `blade_fx/blade_draw.py` (blades drawn from the hilt tracked in the render) | AZ | attached and lit, but drawn over the body (no occlusion, no light on him) | spins melt | owner: "catastrophic failure on the blades, but the face holds" |
| 4 | **Kling 3.0 Motion Control (Higgsfield), pro** — first frame = AZ with lit blades (Seedream), motion = reference clip | AZ at start, drifts in close-ups | **real: from the hilt, glow, occlusion, motion blur** | **clean, spins and flips do not melt** | best so far; face drift in close-ups |
| 5 | Kling 4.0 video-edit with AZ photos as references (fix the close-up face) | barely changed | kept | kept | fail |
| 6 | Wan2.2-Animate-14B "replace" on the Kling clips (open weights, Apache 2.0) | see §5 | kept from Kling | kept from Kling | test running |
| 7 | Wan2.2-I2V-A14B first + last keyframe (open, Apache 2.0) | — | — | — | stopped for time on a 48 GB card (91 s/step at 1280×720×81 with CPU offload); rerun at a lighter setting |

## 3. Kling rules learned (Higgsfield `kling3_0_motion_control`)
- Reference video ≥ 3 s and **one continuous shot** (a cut inside → "Input was rejected"; nothing charged). Short shots: slow the
  reference to ≥ 3 s (`setpts=k*PTS`), render, speed the output back by the same k. A frozen tail (`tpad`) is rejected.
- A **tiny figure in a wide shot** is rejected (shot 07): crop the reference tighter around the performer.
- 16:9 output: pad the reference to 1280×720 with a blurred copy of itself (else the output follows the reference's near-square shape).
- **First frame matched to the reference framing** (Seedream: pose/framing/staff angle from the reference's first frame, face/outfit/park
  from AZ images) → both blades and the full move come through (shot 13). A first frame in a different framing → the motion is muted.
- Cost: std ≈ 7 credits / 3 s, pro 10 / 3 s (≈ 3.3 / s); Seedream frame 1.5. Failed/rejected jobs are free.
- Not working: Kling Omni Edit "add a second blade" (generic error); Kling 4.0 video-edit to correct a face (no visible change).

## 4. Face method (works)
Seedream 5.5 edit: image 1 = the frame, images 2–3 = AZ front + side photo; prompt "Give the man in image 1 the exact face and head of
the man in images 2 and 3: smooth bald head, light short stubble. Keep everything else in image 1 exactly the same: …". 1.5 credits,
output ≈ 2× → resize back. Holds through LTX motion transfer; Kling keeps it at the start but drifts in close-ups.

## 5. Open-weights route (research 1 Dec, licences checked in the repos)
- Kling has **no open weights** (Kuaishou open-sourced only the Kolors image model).
- Usable commercially: **Wan2.2-Animate-14B** (Apache 2.0; "Move" = animate a still with a reference motion, "Mix/replace" = put a
  person into a video, relighting LoRA), **SCAIL-2** (Apache/MIT, replacement + relighting LoRA, 704×1280), Wan2.1 VACE, MAGREF /
  Phantom / Stand-In (identity), Wan-Animate-2 (Aug 2026, no ComfyUI yet).
- Excluded: HunyuanCustom (no rights in EU/UK/KR), UniAnimate-DiT (research only), Viggle-Animate (licence limits), MimicMotion (SVD
  licence unclear).
- Test result (1 Dec, 2nd box): Wan2.2-Animate-14B **replace** via the documented diffusers `WanAnimatePipeline` (official Wan2.2
  preprocessing for pose/face/mask), full bf16, RTX PRO 6000 96 GB, 1280×704, 30 fps:
  - shot 24 (close-up), heaviest (50 steps, CFG 5, 5 overlap frames): 120 frames in **70 min** (43 s/step, 69 GB VRAM). Motion and
    the red blade kept. **Face not closer to AZ than Kling's** (same angular type); plus an artifact: a dark hilt-like object on his
    shoulder in every frame (the staff entered the mask). → no gain.
  - shot 13 (wide acrobatics), docs replace settings (20 steps, CFG 1, 1 overlap): 93 frames in **15.4 min** (21 s/step). Nearly
    identical to the Kling input (moves, both blades, no melting); face too small to judge.
  - Verdict: replace on top of Kling adds cost and an artifact, no likeness gain. The face problem is in the close-ups only.
  - Speed reference: LTX distilled (8 steps, CFG 1) ≈ 3.5 min per clip; Wan-Animate 50 steps + CFG 5 is ~100 model passes per
    segment. For any further Wan use: 20 steps CFG 1 (or the 4-step lightx2v LoRA in ComfyUI).

## 6. Box procedure (see VIDEO_STANDARD_PRACTICE §7 pre-rent checklist)
`box/rent.py search` → `IMAGE=vastai/pytorch:cuda-12.8.1-auto ONSTART=onstart_wan.sh python3 box/rent.py rent <id>` → attach the relay
key to the instance → wait for SSH → clean venv with torch pinned to the box toolkit (`venv_wan.sh` pattern) gated on `ENV_VERIFIED`
→ dry-run imports (`preprocess_data.py --help`, `generate.py --help`) → run (`wan_test.sh`, `gen_only.sh`) → relay puller
(`pullwan2.sh`) → review → destroy. Wan-Animate replace needs, beyond requirements.txt: decord, peft, onnxruntime, pandas,
matplotlib, loguru, sentencepiece, SAM-2 (`SAM2_BUILD_CUDA=0`), moviepy, hydra-core, omegaconf, einops, librosa/soundfile
(`wan` imports its speech module). Without flash-attn, patch `wan/modules/animate/clip.py` to the SDPA-fallback `attention()`
(`box/patch_wan_clip.sh`). On a 48 GB card 1280×720 replace runs out of memory (45 GB at the first chunk) even with
`--offload_model True --convert_model_dtype --t5_cpu`: use 960×540 there or a 96 GB card for 720p.

## 6b. Next Wan-Animate attempt: the documented ComfyUI route (owner 1 Dec: follow the documentation, no guessing)
Source: https://docs.comfy.org/tutorials/video/wan/wan2-2-animate (native ComfyUI support; template "Wan2.2 Animate, Character
Animation and Replacement", `video_wan2_2_14B_animate.json` in Comfy-Org/workflow_templates). Install exactly:
- ComfyUI, latest (the page: "make sure your ComfyUI is updated"; nightly if nodes are missing) + ComfyUI-Manager.
- Custom nodes named by the page: ComfyUI-KJNodes (Points Editor), comfyui_controlnet_aux (DWPose Estimator).
- `diffusion_models/Wan2_2-Animate-14B_fp8_e4m3fn_scaled_KJ.safetensors` (Kijai/WanVideo_comfy_fp8_scaled, Wan22Animate/) — or
  `wan2.2_animate_14B_bf16.safetensors` (Comfy-Org/Wan_2.2_ComfyUI_Repackaged)
- `text_encoders/umt5_xxl_fp8_e4m3fn_scaled.safetensors`, `clip_vision/clip_vision_h.safetensors` (Comfy-Org/Wan_2.1_ComfyUI_repackaged)
- `vae/wan_2.1_vae.safetensors` (Comfy-Org/Wan_2.2_ComfyUI_Repackaged)
- `loras/lightx2v_I2V_14B_480p_cfg_step_distill_rank64_bf16.safetensors` (Kijai/WanVideo_comfy, Lightx2v/) — 4-step LoRA
- Mix (replace) mode: reference image = AZ; input video = the Kling clip; DWPose makes pose/face; Points Editor marks the person on
  the first frame (load the first frame first); sizes multiples of 16; Video Extend adds 77 frames per group.
- Not stated by the page: VRAM, minimum version, relighting LoRA, SAM2. ComfyUI uses its own attention (no flash-attn requirement).
Procedure: run the template's own example inputs once unchanged (proves the install), then our shots; small size first.
Why the 1 Dec attempt failed: the official repo path was run on a different torch than it expects, without flash-attn, on a 48 GB card
(720p OOM); errors were patched one at a time and a self-written attention patch broke the model. Do not repeat; use the template.

## 7. Costs today (AZ)
Vast: draft 5/6 box (RTX PRO 6000, until 12:30), 3 short failed rentals (≈ cents), Wan test box (RTX PRO 5000, $0.70/h, ~1 h, no result). Vast credit left: $2.92.
Vast credit 12.90 → 11.78 for the working run (interruptible RTX PRO 6000 at $0.59/h, 1 h 40 min).
Higgsfield: 858.99 → 779.49 credits (Seedream frames, Kling tests, Kling 4 edit).
