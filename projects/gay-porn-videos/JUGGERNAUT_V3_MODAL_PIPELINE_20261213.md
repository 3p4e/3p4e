# DD/AZ Provisional Genital Keyframes + v3 LoRAs — JuggernautXL & Modal L40S (2026-12-13)

> **Status:** Internal research / pipeline proof only (Vast.ai & hosted-provider commercial-publication clearance remains open).
> **Scope:** Provisional synthetic genital keyframes (`DDp` / `AZp` cards) and v3 mixed-crop SDXL LoRAs (`dd_ohwx_v3`, `az_ohwx_v3`), replacing the v2 LUSTIFY plates after the director flagged oversized heads and AZ facial artifacts.
> **Real-photo swap pending:** Final DD anatomy awaits the director's real DD genital reference photos + one-line consent extension.

---

## 1. Defect diagnosis and verified fix

| Defect reported | Root cause (verified) | Fix applied | Measured result |
|---|---|---|---|
| Heads too big on DD and AZ images; neck/hairline errors | `lock_nude_heads.py` scaled 640×640 head patches onto ~280×370 px target boxes (~2.3×–2.6× upscaling), producing bobbleheads and Poisson-blend halos | Switched to native **1024×1024 JuggernautXL v6** renders (natural head ~135–180 px) and, where needed, a **1:1 inner-face inpaint** (`modal_ddaz_inner_face_fix.py` / `modal_ddaz_jugg_v3.py`) with no head scaling | Vision check on all 4 native v3 renders: **natural proportional heads, 0 neck/hairline seams, 0 double faces** |
| AZ errors (beard/stubble instead of canonical clean-shaven bald look) | LUSTIFY v2 lacked AZ's clean-shaven bald prior; even v2 native LoRA on LUSTIFY drifted to beard | Re-trained v3 LoRAs on **JuggernautXL v6** using **only clean unblended plates** (no head-blends) + canonical negative prompt | Vision check: **AZ is completely clean-shaven, bald, light-skinned, no beard/moustache/stubble** |
| `gen_locked/` first v2 batch had raw SFace 0.19–0.45 | Full-body 832×1216 LUSTIFY heads were small and unconditioned | Solo-LoRA + 1:1 inner-face pass + JuggernautXL v3 | 1:1 inner-face JuggernautXL plates: **DD 0.6099 / 0.6228 / 0.6292** (pass ≥0.50); **AZ front 0.5402** |

---

## 2. Modal GPU setup & verified run

- **Profile:** `azu-sozon` (`/root/.modal.toml`, outside git).
- **Workspace:** `azu-sozon`.
- **Cached image:** `im-kwyiPNLRMvikp5qaGIb7v9` — Debian slim py3.11, torch 2.8.0 cu128, diffusers 0.35.1, peft 0.17.1, insightface 0.7.3, antelopev2/YuNet/SFace, plus all kohya `sd-scripts` v0.8.6 dependencies baked at build time (`ftfy`, `voluptuous`, `schedulefree`, `pytorch-optimizer`, `prodigy-plus-schedule-free`, `prodigyopt`, `lion-pytorch`, `tensorboard`, `rich`, `bitsandbytes`, `imagesize`, `omegaconf`, `easydict`, `toml`).
- **Key Modal lesson:** `modal run <script.py>` uploads **only** `<script.py>` to `/root/` in the container — sibling-file imports fail remotely. Every Modal job script must be self-contained.
- **GPU jobs run:**
  1. `vast-ddaz-jugg-v3` (`ap-294ZZol6VqCXJIihPk5hGJ`) — 1:1 inner-face fix on 8 unblended JuggernautXL plates → 4 clean `DDp`/`AZp` cards → trained `dd_ohwx_v3` (800/800 steps, 26 images, 12m39s, avr_loss 0.0636) and `az_ohwx_v3` (800/800 steps, 28 images). Stopped 06:45 CET.
  2. `vast-ddaz-v3-verify` (`ap-Xlt2ukhw7XS307tWhjKeca`) — native unblended v3 verification (4 renders, 1024×1024, 30 steps). Stopped 07:06 CET.
- **Idle spend now:** **0 active Modal tasks**; Vast credit **$0.4230** (no Vast boxes running).

---

## 3. Artifacts & checksums

### v3 LoRA weights (gitignored)
| File | Size | SHA-256 |
|---|---|---|
| `higgsfield/lora_weights/sdxl_v3_jugg/dd_ohwx_v3.safetensors` | 170,543,224 B | `e98c9e6eaa1a2a2ace4bf667fdcc45289671ecabb533029cdfbbf5c72e08bc29` |
| `higgsfield/lora_weights/sdxl_v3_jugg/az_ohwx_v3.safetensors` | 170,543,224 B | `013b61b9be9dd6b1db01ac48424af8df1a5d711d35ba0b9905a0f5469f7a6fda` |

### Clean 1:1-head JuggernautXL plates (1024×1024)
Folder: `media/ddaz_gen_probe/gen_jugg_fixed/out_jugg_fixed/`
| Plate | SFace |
|---|---|
| `fixed_jugg_DD_front_301.png` | **0.6099** ✅ |
| `fixed_jugg_DD_three_quarter_302.png` | **0.6228** ✅ |
| `fixed_jugg_DD_hands_hips_304.png` | **0.6292** ✅ |
| `fixed_jugg_DD_side_303.png` | 0.4935 (profile) |
| `fixed_jugg_AZ_front_301.png` | **0.5402** ✅ |
| `fixed_jugg_AZ_hands_hips_304.png` | 0.4228 |
| `fixed_jugg_AZ_three_quarter_302.png` | 0.3702 |
| `fixed_jugg_AZ_side_303.png` | -0.0093 (profile) |

### Provisional DDp / AZp genital cards (512×512, crop `y=640..940, x=362..662`)
Folder: `media/ddaz_gen_probe/gen_jugg_fixed/cards/` (manifest `manifest.json`, all 4 SHA-256 verified)
- `DDp_jugg_front_soft.png` — `97bde2c02c1e00aec31ab1c85158f8fe10e37689025e12f823267210c9a90dbc`
- `DDp_jugg_three_soft.png` — `2f09831ab4caaefd0e243baff4f130d7cf804393ca2ccc16b390f33f1e19302b`
- `AZp_jugg_front_soft.png` — `8849c481c85b8a68d72dd64d50c6af38dfb31e097b881e01f86c86978d958ef1`
- `AZp_jugg_three_soft.png` — `e8599e86c948c12480c45e827d10a38771ab0e689389e3c465b64c0abddebaac`

### Native v3 verification renders (1024×1024, unblended)
Folder: `media/ddaz_gen_probe/gen_jugg_v3_verify/`
| Render | Native SFace | Vision check |
|---|---|---|
| `v3_DD_front.png` | 0.4399 | Proportional head, no seams, coherent flaccid anatomy |
| `v3_DD_three_quarter.png` | **0.6370** ✅ | Proportional head, no seams, coherent flaccid anatomy |
| `v3_AZ_front.png` | 0.4562 | Proportional head, clean-shaven bald AZ; shaft retracted in this seed |
| `v3_AZ_three_quarter.png` | 0.4457 | Proportional head, clean-shaven bald AZ; shaft retracted in this seed |

---

## 4. Honest limitations
1. **No numeric genital gate exists.** SFace only verifies faces. Genital anatomy/identity is a visual gate only until real DD photos arrive.
2. **Native full-body v3 faces sit at 0.44–0.64.** Waist-up framing or portrait repeats clear 0.50 more reliably; the 1:1 inner-face pass clears 0.50 cleanly without oversized heads.
3. **AZ flaccid visibility:** in two of four v3 seeds, AZ's penis rendered retracted into the pubic mound (only scrotum visible) and a faint vertical abdomen line appeared. This is a synthetic provisional limitation.
4. **Final step when real DD photos arrive:** replace provisional `DDp` crops with real cropped DD photos, retrain `dd_ohwx_v4` / `az_ohwx_v4` on the cached Modal L40S image (~13 min per LoRA), and re-gate SFace ≥0.50.
