# Wan 2.2 Fun VACE proof — 2026-12-11 01:09 CET

## Result
First working Wan 2.2 VACE clip pulled home: `media/ddaz_clips_v4/vace_proof_a.mp4`.
- Box: 65183371 (RTX A6000 48GB, Delaware US, $0.4044/h) — **DESTROYED** after pull (`INSTANCE_LEFT None`).
- Spend: ~$0.19 against $0.60 hard cap (total credit $4.1451 after destroy).
- Render time: 125.1 s for 85 frames @ 16 fps (832x480).
- Weights on box: `Comfy-Org/Wan_2.2_ComfyUI_Repackaged` (`wan2.2_fun_vace_high/low_noise_14B_fp8_scaled.safetensors`, `umt5_xxl_fp8_e4m3fn_scaled.safetensors`, `wan_2.1_vae.safetensors`, `wan2.2_i2v_lightx2v_4steps_lora_v1_high/low_noise.safetensors`).
- Sampler: proven `run_wan_i2v.py` 4-step recipe — `ModelSamplingSD3 shift=5.0`, `euler/simple`, CFG 1.0, high noise steps 0→2, low noise 2→end.
- Inputs: `kf01_169.png` (clean two-man reference, 16:9 crop) as `reference_image`; `drive_a.mp4` (81 frames from reference video 0–2 s) as `control_video`.

## Gates (analyze_clip.py + 5-frame strip + vision)
- Stream: h264, 832x480, 16 fps, 85 frames, 5.312 s, no audio.
- Motion: mean 2.471, min 0.794, max 22.435, frozen 0 (0.0%).
- Luma: mean 157.31, std 4.26, min 139.86, max 159.52, black 0, detail_std_mean 36.46.
- Visual: 2 adult men in all 5 sampled frames (f0/21/42/63/84), both heads visible, stable faces, no third person, no scene change, no morphing.
- SFace on extracted f0: one detection (YuNet 0.90), DD **0.068**, AZ **0.132** — **IDENTITY FAIL** (gate >=0.50). Expected: the proof used Dec 6 `kf01_169.png` as `reference_image`, not an AZ/DD-locked plate.
- Overall: **MOTION/TWO-MAN PROOF PASS; AZ/DD IDENTITY FAIL; EXPLICIT BEAT NOT YET TESTED.**
- Known limits: (1) motion is subtle standing embrace (matches 0–2 s wide reference), (2) InstantID plate attempts cropped the second head at 832x480 or introduced texture artifacts, so identity remains the next gate, (3) silent output (no audio track in VACE), (4) local media are gitignored and were not force-added.
