# Wan 2.2 VACE AZ/DD Proof — 2026-12-11 01:58 CET

## Result
First end-to-end run with **AZ and DD keyframe → Wan 2.2 Fun VACE motion**. Clip pulled home, box 65186750 (RTX A6000, $0.4044/h) destroyed immediately after pull (`POST_DESTROY None`, credit $1.6907; ~$0.30 spent including an idle gap while fixing a Python typo).

## Methodology (the fix for merged faces)
1. **Deterministic two-man OpenPose skeleton** (`twomens_skeleton.png`, 1216×704) — no preprocessor guessing or cropping.
2. **Target landmark guide (`image_kps`)** — `InstantID.py:297` reuses reference-card landmarks when `image_kps` is omitted, which merged both faces at center. Pasting the **most frontal cards** (`DD_IMG_20260102_111609_1024.jpg` yaw 1.2°, `MVIMG_20261105_201635_1024.jpg` yaw 1.5°) into a target guide at the two skeleton head positions separated them cleanly with soft feathered masks (no hard seams).
3. **Wan 2.2 Fun VACE A14B** (`wan2.2_fun_vace_high/low_noise_14B_fp8_scaled` + LightX2V 4-step LoRAs, umt5 fp8, Wan 2.1 VAE) at 832×480, 81 frames, 4 steps, CFG 1.0, shift 5.0; driving clip = reference `0-02-05-a5f.mp4` 47.35s–52.35s converted via `GetVideoComponents`.

## Gates
| Metric | v6 AZ/DD clip | Prior generic proof |
|---|---|---|
| Spec | h264 832×480, 16 fps, 85 frames, 5.312 s, no audio | same |
| Render time | 123.2 s | 125.1 s |
| Motion diff mean / min / max | **7.797 / 2.215 / 26.169** | 2.471 / 0.794 / 22.435 |
| Frozen / black frames | 0 / 0 | 0 / 0 |
| Luma mean / std | 122.82 / 3.91 | 157.31 / 4.26 |
| Visual (5-frame strip) | 2 adult men, 2 heads in all 5 frames, strong natural embrace movement | 2 adult men, static embrace |
| SFace f0 | left DD **0.271** / AZ 0.015; right DD 0.179 / **AZ 0.580** | DD 0.068 / AZ 0.132 |
| SFace f40 | 2 faces, right AZ 0.189, left DD 0.130 | — |
| SFace f80 | 1 face detected (turn/profile) | — |

**Verdict:** VACE preserves two adult men and amplifies motion 3× over the static embrace, and the frontal-landmark guide fixed the face-merge defect. **Identity gate still fails** for DD (<0.50) and degrades on AZ across the turn (0.580 → 0.189) because Wan 2.2 VACE re-samples the reference at 832×480 rather than locking face embeddings.

## Next lever
Wan 2.2 Animate-2 (`character_image` + driving video, single-character replacement) on two separate passes (replace left man with DD, then right man with AZ) is the native face-locked alternative; VACE plate quality is good enough as a base plate once DD likeness is raised (higher InstantID weight/ControlNet CN strength, or Wan 2.2 Animate-2 swap).
