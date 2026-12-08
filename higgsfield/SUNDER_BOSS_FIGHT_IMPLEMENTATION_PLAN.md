# SUNDER BOSS FIGHT — COMPREHENSIVE IMPLEMENTATION & EXECUTION PLAN

**Project:** Hollow Bloom — Sunder (60s boss fight cut)
**Date:** 2026-11-21
**Status:** Phase-1 complete (8/18 shots), Phase-2 pending, LoRAs untrained
**Credit:** $9.22
**Canonical Prompts:** Created 2026-11-20 (121-frame, HOLD-form, verification gates)

---

## EXECUTIVE SUMMARY

| Phase | Description | Est. Cost | Est. Time | Prerequisites |
|---|---|---|---|---|
| **0** | Infrastructure & prep | $0 | 30 min | Vast.ai instance decision |
| **1** | LoRA training (DD + AZ) | ~$2.50 | 2-3h | 32GB+ GPU, Lightricks/LTX-2 trainer |
| **2** | Control videos (DWPose + Depth) | $0 (local) | 1-2h | Keyframe pairs, reference footage |
| **3** | Phase-2 rendering (10 shots + 2 CU) | ~$2.00 | 2-3h | LoRAs, control videos, canonical prompts |
| **4** | Verification gates + Assembly | $0 (local) | 1h | All 18 shots rendered |
| **5** | Final delivery & cleanup | $0 | 30 min | Master assembled, verified |
| **TOTAL** | | **~$4.50** | **6-9h wall** | |

**Budget Position:** $9.22 credit → $4.72 remaining after full execution.

---

## PHASE 0: INFRASTRUCTURE ASSESSMENT & PREPARATION

### Current Vast.ai State (as of 2026-11-21 00:21 CET)

| Instance | GPU | Status | Rate | Notes |
|---|---|---|---|---|
| **61532251** (abra-comfy-ltx25-v3) | A100 PCIE 80GB | **EXITED** | $0.4542/h | **Previous LTX-2.5 training box** — had ComfyUI, LTX-2.5 weights (distilled INT8), AZ preprocessing (244MB). Disk likely persists. |
| **61677130** (abra-ltx25-render) | RTX A6000 48GB | **RUNNING** | $0.5111/h | Other workstream (Abracadabra). Do not touch. |

### Decision Matrix for Next GPU

| Option | GPU | Rate | Suitability | Action |
|---|---|---|---|---|
| **Restart 61532251** | A100 80GB | $0.4542/h | ✅ Overkill for low-VRAM LoRA but works; weights + ComfyUI + AZ preprocessing already on disk | **RECOMMENDED** — restart, verify disk intact, run LoRA training |
| **New RTX 3090/4090** | 24-48GB | ~$0.25-0.50/h | ✅ Ideal for low-VRAM config (32GB target); cheaper | Rent if 61532251 disk corrupted |
| **New A100 40GB** | 40GB | ~$0.40-0.60/h | ✅ Good middle ground | Backup option |
| **Use 61677130** | A6000 48GB | $0.5111/h | ❌ Other workstream — do not interrupt | **NO** |

### Recommended Action: **Restart Instance 61532251**

```bash
# Via Vast.ai API or console:
# 1. Start instance 61532251
# 2. Wait for SSH (typically 2-5 min)
# 3. Verify disk contents:
ls -la /workspace/models/ltx25/
ls -la /workspace/az_lora_preprocessed/processed/
ls -la /workspace/ComfyUI/
```

**If disk intact:** Proceed directly to Phase 1 (saves ~90 min provisioning + 38GB model download).
**If disk corrupted:** Destroy, rent RTX 3090/4090, full provisioning (~90 min).

### Pre-Flight Checks (run on instance after SSH)

```bash
# 1. GPU & VRAM
nvidia-smi

# 2. PyTorch + CUDA
python -c "import torch; print(torch.__version__, torch.version.cuda, torch.cuda.is_available())"

# 3. Lightricks/LTX-2 trainer availability
git ls-remote https://github.com/Lightricks/LTX-2.git

# 4. Model weights present
ls -la /workspace/models/ltx25/diffusion_models/ltx-2.5-22b-distilled-transformer-comfy-int8-convrot.safetensors
ls -la /workspace/models/ltx25/text_encoders/gemma4-12b-with-proj-ltx-2.5-comfy-int8-convrot.safetensors
ls -la /workspace/models/ltx25/vae/ltx-2.5-video-vae-bf16.safetensors

# 5. AZ preprocessing present
ls -la /workspace/az_lora_preprocessed/processed/latents/
ls -la /workspace/az_lora_preprocessed/processed/conditions/

# 6. Dataset JSONs present
ls -la /workspace/lora_train/data/az_dataset.json
ls -la /workspace/lora_train/data/dd_dataset.json
```

---

## PHASE 1: LoRA TRAINING (DD + AZ)

### 1.1 Trainer Setup (one-time)

```bash
# Clone official Lightricks LTX-2 trainer (contains LoRA training)
cd /workspace
if [ ! -d LTX-2 ]; then
  git clone https://github.com/Lightricks/LTX-2.git
fi
cd LTX-2
uv sync  # or pip install -e .
cd packages/ltx-trainer
```

### 1.2 AZ LoRA Training

**Config:** `/workspace/lora_train/configs/az_run.yaml` (ready, validated)
- **Model:** Distilled INT8 ConvRot (21.5GB) + INT8 Gemma 4 (15.4GB) + VAE BF16 (1.5GB)
- **Training mode:** LoRA, rank 16, alpha 16, target_modules: to_k,q,v,out.0
- **Data:** 20 AZ cards @768×768×1 (still images), trigger: `az_demon_hunter`
- **Optimizer:** adamw8bit, lr 1e-4, 1500 steps, batch_size 1, gradient_checkpointing
- **Precision:** bf16 mixed, offload optimizer during validation
- **Output:** `/workspace/lora_train/outputs/sunder_az/checkpoints/step_XXXXX/weights.safetensors`

**Command:**
```bash
cd /workspace/LTX-2/packages/ltx-trainer
uv run python scripts/preprocess.py /workspace/lora_train/configs/az_run.yaml
uv run python scripts/train.py /workspace/lora_train/configs/az_run.yaml
```

**Estimated Time:** ~60-80 min (preprocess ~10 min, training ~50-70 min)
**VRAM Required:** ~32GB (low-VRAM config with INT8 models)

### 1.3 DD LoRA Training

**Config:** `/workspace/lora_train/configs/dd_run.yaml` (ready, validated)
- Identical to AZ except:
  - `preprocessed_data_root: /workspace/dd_dataset/processed`
  - `dataset_file: /workspace/lora_train/data/dd_dataset.json` (16 DD cards)
  - `lora_trigger: dd_demon_hunter`
  - `output_dir: /workspace/lora_train/outputs/sunder_dd`

**Prerequisite:** DD preprocessing must run first (not yet done):
```bash
uv run python scripts/preprocess.py /workspace/lora_train/configs/dd_run.yaml
# This creates /workspace/dd_dataset/processed/latents/ + conditions/
```

**Command:**
```bash
uv run python scripts/train.py /workspace/lora_train/configs/dd_run.yaml
```

**Estimated Time:** ~60-80 min (preprocess ~8 min, training ~50-70 min)

### 1.4 LoRA Validation (per doc 61)

After each training completes:
```bash
# 1. Locate weights
ls /workspace/lora_train/outputs/sunder_az/checkpoints/step_1500/weights.safetensors
ls /workspace/lora_train/outputs/sunder_dd/checkpoints/step_1500/weights.safetensors

# 2. Pull to local (mandatory per destroy rule)
scp root@host:/workspace/lora_train/outputs/sunder_az/checkpoints/step_1500/weights.safetensors ./media/perseus_assets/loras/az_demon_hunter_lora.safetensors
scp root@host:/workspace/lora_train/outputs/sunder_dd/checkpoints/step_1500/weights.safetensors ./media/perseus_assets/loras/dd_demon_hunter_lora.safetensors

# 3. Validate via SFace against enrolled centroid (doc 61)
# Run validation script (to be created) that:
# - Generates test clips with LoRA
# - Runs SFace vs enrolled face cards
# - Requires identity-sim ≥ 0.30
```

### 1.5 Phase 1 Deliverables

| Asset | Path (local) |
|---|---|
| AZ LoRA | `media/perseus_assets/loras/az_demon_hunter_lora.safetensors` |
| DD LoRA | `media/perseus_assets/loras/dd_demon_hunter_lora.safetensors` |
| Training logs | `logs/lora_training_az.log`, `logs/lora_training_dd.log` |
| Validation report | `media/perseus_assets/analysis/lora_validation_report.md` |

### 1.6 Destroy Training Box

**Per permanent destroy rule:** Only after both `weights.safetensors` are **pulled home and SHA-verified**.

```bash
# Verify local copies
sha256sum media/perseus_assets/loras/*.safetensors
# Destroy instance via Vast.ai API
```

---

## PHASE 2: CONTROL VIDEO GENERATION (LOCAL, FREE)

### 2.1 Required Control Videos

| Shot | Control Type | Reference Needed |
|---|---|---|
| s02 | Pose (DWPose) | DD crossbow draw motion |
| s03 | Pose (DWPose) | AZ greatsword raise motion |
| s06 | Pose + Depth | DD fire + AZ block (both-sides) |
| s07 | Pose (DWPose) | DD vault/flip motion |
| s08 | Pose (DWPose) | AZ greatsword sweep |
| s09 | Pose + Depth | DD back-flip + AZ advance |
| s10 | Pose (DWPose) | DD roll + rise |
| s11 | Depth (Video Depth Anything) | AZ heavy step forward |
| s12 | Pose + Depth | DD point-blank fire + AZ arc |
| s14 | Pose (DWPose) | AZ dialogue + sword arc |
| s15 | Pose + Depth | Combined impact + Bloom emergence |

### 2.2 Generation Pipeline (local)

```bash
# For each pose-controlled shot:
# 1. Source reference video (stock footage or acted)
# 2. Run DWPose estimator
# 3. Resize to 1280x720 ÷32, match 121 frames
# 4. Save as MP4 for IC-LoRA injection

# For depth-controlled shots:
# 1. Use Video Depth Anything LARGE (temporal-consistent)
# 2. Process keyframe pair (start→end) as reference
# 3. Resize to 1280x720, 121 frames
```

### 2.3 Control Video Specs

- **Resolution:** 1280×720 (÷32) or 426×240 (reference at 0.5× per doc 59)
- **Frames:** 121 (8n+1, 5.04s @ 24fps)
- **Format:** MP4, H.264
- **Naming:** `control_videos/s02_pose.mp4`, `control_videos/s06_pose_depth.mp4`

### 2.4 Phase 2 Deliverables

| Asset | Count |
|---|---|
| Pose control videos | 9 (s02, s03, s06, s07, s08, s09, s10, s12, s14) |
| Depth control videos | 5 (s06, s09, s11, s12, s15) |
| Combined (pose+depth) | 4 shots use both |

---

## PHASE 3: PHASE-2 RENDERING

### 3.1 Render Configuration (from canonical JSONL)

| Parameter | Value |
|---|---|
| Model | LTX-2.5 distilled INT8 ConvRot |
| Text Encoder | Gemma 4 12B + projection (INT8) |
| Video VAE | ltx-2.5-video-vae-bf16 |
| Audio VAE | ltx-2.5-audio-vae-bf16 (ENABLED) |
| Resolution | 1280×720 (stage 1) → 2560×1440 (stage 2, ×2 upscale) |
| Frames/shot | 121 (8n+1) = 5.04s @ 24fps |
| CU frames | 49 (8n+1) = 2.04s @ 24fps |
| Sampler | euler_ancestral |
| Steps | 8 (stage 1) + 3-4 (stage 2 refine) |
| CFG | 1.0 (distilled) |
| First-frame strength | 0.75-0.85 (stage 1), higher stage 2 |
| IC-LoRA strength | 1.0 (lower if fights first frame) |
| Character LoRA | DD 0.9-1.1, AZ 0.9-1.1 (total stack < 2.0) |
| Two-stage | Enabled |
| Spatial upscaler | ltx-2.5-latent-spatial-upscaler-x2 |
| Audio | Enabled (native sync) |

### 3.2 Shots to Render (Phase-2 = 10 main + 2 CU)

| Shot | Timecode | Control | Character LoRA | First-frame |
|---|---|---|---|---|
| s02 | 5.04–10.08s | pose | DD (1.0) | 0.82 |
| s03 | 10.08–15.12s | pose | AZ (1.0) | 0.82 |
| s06 | 19.20–24.24s | pose+depth | DD (0.9) + AZ (0.9) | 0.78 |
| s07 | 24.24–29.28s | pose | DD (1.0) | 0.75 |
| s08 | 29.28–34.32s | pose | AZ (1.0) | 0.75 |
| s09 | 34.32–39.36s | pose+depth | DD (0.9) + AZ (0.9) | 0.75 |
| s10 | 39.36–44.40s | pose | DD (1.0) | 0.78 |
| s11 | 44.40–49.44s | depth | AZ (1.0) | 0.80 |
| s12 | 49.44–54.48s | pose+depth | DD (0.95) + AZ (0.95) | 0.75 |
| s15 | 64.56–69.60s | pose+depth | DD (0.85) + AZ (0.85) | 0.75 |
| **CU1** | ~15.12s | none | DD (1.1) | 0.85 |
| **CU2** | ~17.16s | none | AZ (1.1) | 0.85 |

### 3.3 Render Jobfile Generation

```bash
# Use canonical JSONL to generate ComfyUI workflow JSON
# Each shot = one workflow with:
# - Start keyframe (from sunder_keyframes/)
# - Control video (if applicable)
# - Character LoRA(s) loaded via LoraLoaderModelOnly
# - IC-LoRA loaded via LTXICLoRALoaderModelOnly (for pose/depth shots)
# - HOLD-form prompt from B_LTX25_VIDEO_PROMPTS_CANONICAL.jsonl
# - Two-stage sampling with LTXVCropGuides + spatial upscaler
# - Audio VAE decode + VideoCombine → MP4 with synced audio
```

### 3.4 Batch Submission (via submit_sunder_batch.py pattern)

```bash
# Submit all 12 jobs with unique seeds (900001-900012)
# Monitor via ComfyUI API
# Pull clips as they complete (do not wait for full batch)
```

### 3.5 Per-Clip Verification (MANDATORY per standing rule)

**For EACH clip pulled:**
```bash
# Run analysis (tools/analyze_clip.py equivalent):
# 1. ffprobe — resolution, fps, frame count, audio presence
# 2. Frame-diff mean/max, frozen-frame count
# 3. Luma mean/std, black-frame sweep
# 4. Keyframe correlation (CLIP cosine) ≥ 0.90
# 5. YuNet face count = expected (exact match)
# 6. Palette HSV distance ≤ 12
# 7. Motion band 2-18 px/frame
# 8. Sharpness (Laplacian) ≥ 80
# 9. Save 5-frame contact strip to media/perseus_assets/analysis/
# 10. Compare against intended beat from canonical prompt
```

**Gate:** Clip must pass ALL gates. Motion pass alone is NOT approval.

### 3.6 Phase 3 Deliverables

| Asset | Count |
|---|---|
| Phase-2 main shots | 10 MP4s (121 frames each, 5.04s) |
| CU inserts | 2 MP4s (49 frames each, 2.04s) |
| Verification reports | 12 JSON + 12 contact strips |
| All clips SHA-verified | Yes |

---

## PHASE 4: VERIFICATION & ASSEMBLY (LOCAL)

### 4.1 Full Master Assembly

```bash
# Concat order: s01 → s02 → s03 → s04(CU1) → s05(CU2) → s06 → s07 → s08 → s09 → s10 → s11 → s12 → s13 → s14 → s15(CU3) → s16 → s17 → s18
# Total: 18 × 121 + 3 × 49 = 2178 + 147 = 2325 frames = 96.875s @ 24fps
# Note: CU inserts placed at their designated timecodes
```

**Assembly script:** `tools/assemble_sunder_master.py` (to be created, based on `assemble_23_k6_master.py`)

### 4.2 Master Verification

| Check | Target |
|---|---|
| Total duration | ~96.9s (1:36.9) |
| Frame count | 2325 |
| Hard cuts | 20 (17 main + 3 CU insertions) |
| Audio sync | MK/EN dialogue at D5/D6 (shots 13/14) |
| Color consistency | HSV drift ≤ 12 across all joins |
| No duplicate/missing frames | Verified at each cut |

### 4.3 Dual-Language Audio (per 48_BILINGUAL_DELIVERY_SPEC.md)

- **MK track:** ElevenLabs or MOSS-TTS (free)
- **EN track:** ElevenLabs
- **Container:** MKV with selectable audio tracks, per-stream language metadata
- **Default:** MK

---

## PHASE 5: FINAL DELIVERY & CLEANUP

### 5.1 Deliverables Package

```
SUNDER_BOSS_FIGHT_DELIVERY/
├── master/
│   ├── sunder_master_1280x720.mkv          # Dual-audio, selectable tracks
│   ├── sunder_master_2560x1440.mkv         # Upscaled version
│   └── sunder_master_contact_strip.png     # 21-frame contact strip
├── clips/
│   ├── s01.mp4 ... s18.mp4                 # All 18 main shots (verified)
│   ├── sCU1.mp4, sCU2.mp4, sCU3.mp4        # 3 CU inserts
│   └── verification/
│       ├── s01_gate.json ... sCU3_gate.json
│       └── contact_strips/
├── loras/
│   ├── az_demon_hunter_lora.safetensors
│   └── dd_demon_hunter_lora.safetensors
├── control_videos/
│   ├── s02_pose.mp4 ... s15_pose_depth.mp4
├── prompts/
│   ├── LTX25_SUNDER_60s_VIDEO_PROMPTS_CANONICAL.md
│   └── B_LTX25_VIDEO_PROMPTS_CANONICAL.jsonl
├── keyframes/
│   ├── kf_01_start.png ... kf_18_end.png
│   └── CU keyframes
└── docs/
    ├── SUNDER_BOSS_FIGHT_IMPLEMENTATION_PLAN.md
    ├── verification_summary.md
    └── production_log.md
```

### 5.2 Git Commit & Push

```bash
# Atomic commits per git-workflow-and-versioning
# feat(sunder): add canonical video prompts (121-frame, HOLD-form)
# feat(sunder): add LoRA training configs (AZ + DD, low-VRAM)
# feat(sunder): add Phase-2 render jobfiles with IC-LoRA + control videos
# feat(sunder): add Sunder boss fight master (96.9s, dual-audio)
# docs: add implementation plan and verification report
```

### 5.3 Destroy Render Box

**Per permanent destroy rule:** Only after ALL deliverables pulled home and verified.

---

## RISK REGISTER & MITIGATIONS

| Risk | Likelihood | Impact | Mitigation |
|---|---|---|---|
| Instance 61532251 disk corrupted | Medium | High (90 min reprovision) | Have backup rental script ready; budget $1 extra |
| LoRA training fails (OOM, nanobind) | Low | Medium | Use low-VRAM config; INT8 models; gradient checkpointing; adamw8bit |
| DD preprocessing fails | Low | Medium | Run preprocess first; validate dataset JSON before training |
| Control video DWPose extraction poor | Medium | Medium | Use high-quality reference footage; verify skeletons visually |
| Phase-2 clips fail verification gates | Medium | High (re-render) | Run proof clip first (s02); lock settings before batch |
| LTX-2.5 audio VAE not working | Medium | Medium | Have post-sync fallback (generate longer, cut in post) |
| Credit runs out mid-render | Low | Critical | Monitor credit per clip; stop before $1 reserve |
| Vast.ai SSH fails again | Medium | High | Use proxy SSH; test before committing batch |

---

## DECISION POINTS REQUIRING USER INPUT

| Decision Point | When | Options |
|---|---|---|
| **GPU choice** | Phase 0 | Restart 61532251 (A100) vs rent RTX 3090/4090 |
| **LoRA scope** | Phase 1 | AZ+DD both vs AZ-only first |
| **Proof clip** | Phase 3 | Render s02 as proof first vs full batch |
| **Audio path** | Phase 3 | Native LTX-2.5 audio VAE vs post-sync |
| **CU3 inclusion** | Phase 3 | Include Bloom maw CU3 in Phase-2 or defer |

---

## EXECUTION CHECKLIST

### Phase 0: Infrastructure
- [ ] User confirms Vast instance availability
- [ ] Restart 61532251 OR rent new 32GB+ GPU ≤$0.60/h
- [ ] SSH verified, disk contents verified
- [ ] Trainer repo cloned, uv sync complete

### Phase 1: LoRA Training
- [ ] AZ preprocess (verify existing latents reusable)
- [ ] AZ training 1500 steps → weights.safetensors
- [ ] DD preprocess (create latents from 16 cards)
- [ ] DD training 1500 steps → weights.safetensors
- [ ] Both LoRAs pulled local, SHA-verified
- [ ] SFace validation ≥ 0.30 vs enrolled centroids
- [ ] Training box destroyed (per rule)

### Phase 2: Control Videos
- [ ] 9 pose control videos generated (DWPose)
- [ ] 5 depth control videos generated (Video Depth Anything)
- [ ] All resized to 1280×720, 121 frames
- [ ] Uploaded to render box

### Phase 3: Phase-2 Rendering
- [ ] Jobfiles generated from canonical JSONL
- [ ] Proof clip (s02) rendered, gated, approved
- [ ] Full batch (11 remaining) submitted
- [ ] All 12 clips pulled, gated individually
- [ ] Failed clips re-rendered with adjusted params
- [ ] Render box destroyed (per rule)

### Phase 4: Assembly
- [ ] Master assembled (2325 frames, 96.9s)
- [ ] Dual-language audio muxed (MKV)
- [ ] Master verification passed

### Phase 5: Delivery
- [ ] Deliverables packaged
- [ ] Git commits pushed
- [ ] Final credit report

---

## BUDGET TRACKING

| Phase | Est. Hours | Est. Cost | Actual |
|---|---|---|---|
| Phase 0 (restart/provision) | 0.5h | $0.23 | TBD |
| Phase 1 (LoRA training) | 3.0h | $1.36 | TBD |
| Phase 2 (control videos) | 0h (local) | $0.00 | $0.00 |
| Phase 3 (Phase-2 render) | 3.0h | $1.36 | TBD |
| Phase 4-5 (local) | 0h | $0.00 | $0.00 |
| **TOTAL** | **6.5h** | **~$2.95** | **TBD** |

**Buffer:** $9.22 - $2.95 = **$6.27 remaining** (comfortable margin)

---

## NEXT IMMEDIATE ACTION

**Waiting for user confirmation on:**
1. Vast instance 61532251 availability (user said they'll tell me when freed)
2. GPU preference: restart 61532251 (A100, $0.45/h, disk intact) vs rent RTX 3090/4090 (~$0.35/h, fresh)
3. LoRA scope: AZ+DD both in one session vs AZ-only first

**Once confirmed, I will:**
1. Start/restart the chosen instance
2. Run pre-flight checks
3. Begin Phase 1 (LoRA training)
4. Report progress at each gate

---

*Plan version 1.0 — 2026-11-21 — Ready for execution upon user go-ahead.*