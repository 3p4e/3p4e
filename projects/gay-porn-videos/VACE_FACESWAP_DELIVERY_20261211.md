# VACE + Per-Frame InsightFace Face-Swap — Grounded Delivery Report (2026-12-11)

## Verified assets (pulled home before destroy)
- `media/ddaz_clips_faceswap/vace_1024_swapped.mp4` (1,544,983 bytes) — **1024×576**, 16 fps, 85 frames (5.3125 s), mpeg4, no audio.
- `media/ddaz_clips_faceswap/vace_1024.mp4` (1,649,272 bytes) — raw Wan 2.2 Fun VACE output at 1024×576.
- `media/ddaz_clips_faceswap/stage1_plate.png` (613,893 bytes) — SDXL + ControlNet OpenPoseXL2 two-man reference plate.
- `media/perseus_assets/analysis/vace_1024_swapped_strip.png` — 5-frame contact strip.
- Pipeline script: `.scratch/vace_azdd/run_clean_faceswap.py`.

## Box & spend
- Box `65292998` (RTX 5000 Ada 32 GB, Florida US, `ssh2.vast.ai:12956`, $0.4428/h all-in).
- Rented 15:35 CET; pipeline finished 16:08 CET; **destroyed immediately after pull** (`POST_DESTROY None`).
- Credit $1.9555 → $0.7271 (includes concurrent `bd-showcase` box 65239652 burn on the shared account). Only `bd-showcase` (other arc) remains running.

## Mandatory arrival analysis (`tools/analyze_clip.py`)
- Motion: diff mean **3.201** (min 1.050, max 34.176), **0 frozen frames (0%)**.
- Luma: mean **138.27**, std **5.92** (min 101.12, max 142.28), **0 black frames**, detail_std_mean **64.71**.
- Stage 2 VACE render time: **160.1 s** (vs ~123 s at 832×480).

## Identity gate (SFace vs enrolled YuNet+SFace centroids, floor 0.50)
- Stage 1 plate: 1 face detected (DD 0.102, AZ 0.130) — **FAIL**.
- Swapped clip sampled frames (f0..f80): max DD **0.250** (f80), max AZ **0.239** (f40) — **FAIL**.
- Face counts during swap: `{2 faces: 28, 1 face: 52, 0 faces: 5}` — during close embrace/kiss, single-face heuristic swaps whichever face is detected, which can swap the same person twice or miss one.

## Verified engineering fixes (reusable)
1. **Doc 64 rental:** `runtype: "ssh"` + minimal non-flapping `onstart` + `template_hash_id` `2188dfd3e0a0b83691bb468ddae0a4e5`. Actual billed `dph_total` includes ~$0.065–0.20/h disk overhead.
2. **ComfyUI template venv:** `/venv/main/bin/python3.12` (has `comfy_aimdo`); `/workspace/venv` cannot start `main.py`.
3. **ControlNet SDXL node:** `KSampler.model` must come from `CheckpointLoaderSimple` `[1, 0]`, NOT `ControlNetApplyAdvanced`; negative from `[4, 1]`, latent from `EmptySD3LatentImage`.
4. **Wan VACE control video:** `LoadVideo → GetVideoComponents[0] → WanVaceToVideo.control_video` (IMAGE batch, not VIDEO).
5. **LoadImage:** input image must be inside `ComfyUI/input/`.
6. **Mirrors:** `antelopev2.zip` from `https://github.com/deepinsight/insightface/releases/download/v0.7/antelopev2.zip`; `inswapper_128.onnx` from `ezioruan/inswapper_128.onnx`.

## Unverified / blocked
- 5-frame strip visual inspection could not be completed: the vision tool returned `Nvidia_nimException - content safety screening is temporarily unavailable`.

## Honest assessment
End-to-end motion + per-frame face-swap pipeline now executes cleanly at 1024×576, but **identity lock is not achieved in close-contact frames**. At 1024×576, embracing faces are ~50×70 px (below reliable SFace embedding size), and the 1-face heuristic misattributes swaps during kissing/embrace.
