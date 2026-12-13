# Modal SDXL + kohya LoRA agent handover (DD / AZ explicit keyframe route)

> Branch: `project/gay-porn-videos`. Updated 2026-12-13.
> **Scope:** Internal research / pipeline proof only. No hosted or rented provider is cleared for commercial explicit publication yet. No new render or training run is authorized by this document.
> **Biometrics & weights:** Face cards, centroids, source photos, and `.safetensors` weights are **never committed** (`faces/` and `media/*` are gitignored; `higgsfield/lora_weights/` is not tracked).

## 1. What is proven

- **Modal workspace / profile:** `azu-sozon` (`modal==1.7.0`, SDK installed in `/opt/venv`).
- **Volume:** `vast-ddaz-assets` (persistent Hugging Face cache `/vol/hf`, asset archives, LoRA outputs, verification renders).
- **Cached image:** `im-kwyiPNLRMvikp5qaGIb7v9` — Debian slim py3.11, Torch `2.8.0+cu128`, diffusers `0.35.1`, peft `0.17.1`, insightface `0.7.3`, onnxruntime `1.20.1`, kohya `sd-scripts` v0.8.6 with all runtime dependencies baked at build time.
- **Base model:** JuggernautXL v6 (`frankjoshua/juggernautXL_version6Rundiffusion`).
- **v3 weights (pulled home, SHA-256 verified):**
  - `higgsfield/lora_weights/sdxl_v3_jugg/dd_ohwx_v3.safetensors` — 800 steps, 26 clean unblended images, `e98c9e6eaa1a2a2ace4bf667fdcc45289671ecabb533029cdfbbf5c72e08bc29`.
  - `higgsfield/lora_weights/sdxl_v3_jugg/az_ohwx_v3.safetensors` — 800 steps, 28 clean unblended images, `013b61b9be9dd6b1db01ac48424af8df1a5d711d35ba0b9905a0f5469f7a6fda`.
- **Native verification run** (`ap-Xlt2ukhw7XS307tWhjKeca`, stopped 2026-12-13 07:06 CET):
  - 4 native unblended 1024×1024 renders (`v3_DD_front`, `v3_DD_three_quarter`, `v3_AZ_front`, `v3_AZ_three_quarter`) in ~60 s.
  - Native SFace: DD **0.6370** (three-quarter, pass ≥0.50), 0.4399 (front); AZ 0.4562 / 0.4457.
  - Vision gate: natural proportional heads (no bobbleheads), 0 neck/hairline seams, AZ clean-shaven bald with no beard/stubble.
- **Grounded evidence:** `JUGGERNAUT_V3_MODAL_PIPELINE_20261213.md` and `PROVISIONAL_GEN_KEYFRAMES_AND_V2_LORA_20261213.md`.

## 2. Credentials and account access

- Never commit `.modal.toml`, `VASTAI_API`, Hugging Face tokens, or SSH keys.
- Configure the owner-issued Modal token interactively:

```bash
/opt/venv/bin/modal token set --profile=azu-sozon --activate --verify
/opt/venv/bin/modal profile current
/opt/venv/bin/modal app list
```

- Check that no previous ephemeral app is still running (`Tasks` must be `0` before starting new work).

- **Modal free-allowance & no-card-charge guard (director, 2026-12-13):** After EVERY Modal render, report `modal billing summary` and `modal billing report --for today --show-resources` (free credits used, remaining free allowance, and `Billed Cost`). Never overstep the free allowance or cause credit-card charges: check free balance before each run, keep a hard timeout/cap inside the remaining free credits, halt immediately if `Billed Cost > $0.00` or free credits near exhaustion, and never add/change payment methods or enable paid overage.

## 2b. Wan 2.2 VACE 720p proof (house Modal workflow)

`tools/modal/modal_ddaz_vace_720p.py` + `modal_vace_jobs.json` run the verified Wan 2.2 Fun VACE 720p graph on Modal L40S (`/opt/venv/bin/modal run tools/modal/modal_ddaz_vace_720p.py`). It caches the 6 Wan weights once on `vast-ddaz-assets/comfy_models/`, symlinks them into ComfyUI, animates `media/ddaz_clips_720p/plate_v10_clean.png` with the native thin-limb driver (`tools/vast/run_ddaz_vace_720p.py`), and commits `outputs/vace_modal_01/vace_modal_01.mp4` + `run_meta.json`. Function timeout is 2400 s (~$1.92 max at L40S $1.99/h + 8 CPU + 64 GiB RAM = $2.8804/h); expected ~8–14 min on first run (~$0.40–$0.70). LTX-2.5 is never used for explicit shots (AUP ban).

## 3. Repository entry points

| Path | Purpose |
|---|---|
| `tools/modal/modal_ddaz_v3_verify.py` | **Self-contained** native v3 verification app (`vast-ddaz-v3-verify`); reads `modal_jobs.json` via `add_local_file`. |
| `projects/gay-porn-videos/modal_jobs.json` | Known-good 4-shot v3 verification configuration (seeds 301/302, scales 0.90 DD / 1.15 AZ, 1024×1024, 30 steps, CFG 5.5). |
| `tools/modal/modal_ddaz_jugg_v3.py` | 1:1 inner-face fix on unblended JuggernautXL plates → DDp/AZp card extraction → kohya `sdxl_train_network.py` v3 training. |
| `tools/modal/modal_ddaz_inner_face_fix.py` | 1:1 inner-face inpaint on 1024×1024 unblended plates (no head scaling; fixes oversized-head defect). |
| `tools/modal/modal_ddaz_jugg_nude_keyframes.py` | Native 1024×1024 JuggernautXL unblended nude keyframe rendering with OpenPoseXL2. |
| `tools/modal/modal_ddaz_unblended_keyframes.py` | Earlier unblended LUSTIFY/JuggernautXL keyframe probe. |
| `tools/modal/modal_gpu_probe.py` | Minimal Modal L40S CUDA / torch / HF reachability smoke test. |
| `tools/vast/render_gen_keyframes_solo.py` | Vast ComfyUI fallback renderer for solo-LoRA nude candidates. |
| `tools/vast/train_gen_v2_lora.py` | Vast kohya v2 LUSTIFY LoRA trainer (superseded by JuggernautXL v3 on Modal). |
| `tools/vast/verify_gen_v2.py` | Native v2 render + SFace verifier. |

## 4. Persistent models, assets, and output recovery

- Volume `vast-ddaz-assets` layout:
  - `/vol/hf/` — Hugging Face model cache (`JuggernautXL v6`, OpenPoseXL2, SFace/antelopev2).
  - `/vol/vast_modal_assets.tar.gz` — ONNX face models (`tools/models/face_detection_yunet_2023mar.onnx`, `face_recognition_sface_2021dec.onnx`), v1 LoRAs, and `faces/{dd,az}/centroid.npz`.
  - `/vol/vast_modal_assets_extra.tar.gz` — OpenPoseXL2 / extra preprocessors.
  - `/vol/out_jugg_v3_loras/` — trained v3 weights + `train_{dd,az}.log` + `summary.json`.
  - `/vol/out_jugg_v3_cards/` — 4 clean 512×512 `DDp` / `AZp` cards + `manifest.json`.
  - `/vol/out_jugg_v3_verify/` — 4 native v3 verification PNGs.
  - `/vol/out_jugg_fixed/` — 8 clean 1:1-head JuggernautXL plates.
- Do **not** delete volume files or rebuild `vast_modal_assets.tar.gz` without owner approval.
- Pull outputs home before closing a run:

```bash
/opt/venv/bin/modal volume ls vast-ddaz-assets /out_jugg_v3_verify
/opt/venv/bin/modal volume get vast-ddaz-assets /out_jugg_v3_verify/v3_DD_front.png ./v3_DD_front.png --force
```

- Run full arrival gates on arrival: SFace against the intended persona (`faces/{dd,az}/centroid.npz`, floor **0.50**), head proportion check, seam check, and full-resolution anatomy check.

## 5. Before any additional render or training run

1. **Owner approval:** explicit go-ahead for the specific job and output IDs.
2. **Scope:** internal research only unless written provider clearance exists.
3. **One writer per output path:** check `modal app list` and `/vol/out_*` before launching.
4. **Canonical guards:**
   - DD: short dark hair, light stubble, Mediterranean complexion; `dd_ohwx` scale `0.90` (v3 verify) / `0.90` (1:1 inner-face).
   - AZ: completely hairless smooth shaved head, clean-shaven face, no beard/moustache/stubble, fair skin; `az_ohwx` scale `1.15` (native verify) / `1.30` (1:1 inner-face).
   - Never load both LoRAs globally in one plate; render each subject **solo**.
   - Never upscale 640×640 head patches onto full-body plates — that produced the oversized-head defect.
5. **Real-photo swap:** final DD anatomy requires the director's real DD genital reference photos + the one-line consent extension before training v4.

## 6. Operational limits and troubleshooting

- **Sibling imports fail on Modal:** `modal run <script.py>` uploads **only** `<script.py>` into `/root/`. Every Modal entry script must be self-contained; pass config via `.add_local_file(...)`.
- **Kohya `ModuleNotFoundError`:** do not hand-install one package at a time at runtime. Keep the full dependency set in `.pip_install(...)` at image build time (already cached in `im-kwyiPNLRMvikp5qaGIb7v9`).
- **Stale Volume logs:** Volume files are flushed on container exit or `vol.commit()`. A `0`-byte `train_dd.log` mid-run is normal; read `/tmp/<run>.log` locally.
- **`HFValidationError: Repo id must be in the form ...`:** `load_lora_weights` received a wrong local path; the v3 weights live at `/vol/out_jugg_v3_loras/{dd,az}_ohwx_v3.safetensors`.
- **Buffered stdout:** redirect long `modal run` output to a local log (`> /tmp/run.log 2>&1`) and poll with `tr '\r\000' '\n ' < /tmp/run.log`.

## 7. Security and cleanup

- Confirm the ephemeral app stopped (`modal app list` → `Tasks: 0`, `stopped`).
- Pull all deliverables + logs + SHA-256 checksums home before reporting.
- Never commit `faces/`, `.modal.toml`, `.env`, `.ddaz_*_conn.json` connection files, or `*.safetensors`.
- If rented Vast boxes were used instead of Modal, follow the standing lifecycle rule: pull → validate all gates → **destroy on PASS**; keep warm on FAIL; stop + alert on prolonged finished idle.
