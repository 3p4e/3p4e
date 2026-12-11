# Wan 2.2 Animate-2 Two-Pass Proof — 2026-12-11 02:24 CET

## Result
First end-to-end **two-pass Wan 2.2 Animate-2 character swap** on an existing two-man motion base clip (`azdd_vace_v6_00001_.mp4`). Chained in one ComfyUI graph on RTX 6000Ada 48 GB (`65193359`, $0.5393/h, $0.60 cap). Both passes rendered in **145.1 s**; clips pulled home and box **destroyed** (`POST_DESTROY None`, credit **$11.3430**).

## Pipeline
1. Base clip: `azdd_vace_v6_00001_.mp4` (2 men, 832×480, 85f @16fps).
2. **Pass 1 (DD):** `WanAnimateToVideo` (`wan2.2_animate_14B_bf16` fp8 + LightX2V 4-step LoRA, shift 5.0, CLIP Vision H, umt5 fp8), `reference_image` = frontal DD card (yaw 1.2°), `pose_video` + `background_video` = base clip, `character_mask` = left-man soft rectangle (`x 340..535`).
3. **Pass 2 (AZ):** same graph, `reference_image` = frontal AZ card (yaw 1.5°), `background_video` = Pass 1 decoded frames, `pose_video` = base clip, `character_mask` = right-man soft rectangle (`x 485..832`).

## Gates (final clip `anim_azdd_pass2_00001_.mp4`)
| Metric | Result |
|---|---|
| Spec | h264 832×480, 16 fps, 85 frames, 5.312 s, no audio |
| Motion | diff mean **11.119** (min 1.675 / max 31.358), **0 frozen**, **0 black frames** |
| Luma | mean 114.06, std 10.21 |
| Visual (5-frame strip) | Frame 0 = untrimmed giant AZ portrait; frames 1–4 = **2 adult men** in medium shot on bed, no mask seams or merged bodies |
| Pass 1 f0 (untrimmed DD portrait) | SFace **DD 0.950** / AZ 0.135 |
| Pass 2 f0 (untrimmed AZ portrait) | SFace **AZ 0.853** / DD 0.195 |
| Pass 2 f2 (inherited Pass 1 portrait) | SFace **DD 0.889** / AZ 0.152 |
| Pass 2 f5 (two-men motion) | 2 faces: left DD 0.348, right AZ 0.487 |
| Pass 2 f10–f80 | 0 frontal faces detected (foreshortened/profile on bed) |

## Three verified blockers to fix
1. **Untrimmed reference portraits:** `WanAnimateToVideo` prepends the 1024² `reference_image` to the video (`trim_image`/`trim_latent` outputs exist for this). Fix: trim `trim_image` frames after Pass 1 before feeding `background_video` into Pass 2, and trim again on Pass 2 output.
2. **Hallucinated watermark (`LATINBOYZ.COM`):** Animate-2 leaked a training-data watermark into all four motion frames at 4-step CFG 1.0 despite `watermark, text` in the negative. Fix: full 20-step CFG 3.5 sampler without the LightX2V 4-step LoRA (or Wan 2.2 Animate-2 fp8 6-step distill with stronger watermark negative + `CleanWatermark`/mask), then re-gate.
3. **Framing/mask alignment:** medium-shot motion on a bed foreshortens faces after f5; keep the standing/camera-facing segment (0–5 s or 47.3 s wide) so faces stay frontal for SFace ≥0.50.
