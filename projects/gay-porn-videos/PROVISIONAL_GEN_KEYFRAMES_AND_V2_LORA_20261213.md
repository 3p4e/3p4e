# Provisional Genital Keyframes, DDp/AZp Cards & v2 LoRA — 2026-12-13

> **Status:** Internal research / technical pipeline proof only. Not cleared for commercial publication (Vast/Venice written provider clearance remains open; final DD anatomy requires director-supplied real reference photos).

## 1. Hosted-route probes before GPU rental

| Route | Cost | Result |
|---|---|---|
| OpenRouter image (`google/gemini-3-pro-image`, `openai/gpt-5.4-image-2`) | $0.00 | HTTP 403 `violation of provider Terms Of Service` even on a safe "red apple" image prompt and a plain text chat ("Say OK") — account/provider-level block, not a content refusal. |
| Venice `lustify-v8` (t2i) | $0.01 | HTTP 200 PNG, but **0.0% Canny edge pixels** — featureless brown gradient, no person rendered. |
| Venice `qwen-edit-uncensored` (edit on DD crop) | $0.04 | HTTP 200 PNG, also **0.0% Canny edge pixels** — blank gradient, no person/genitals. |

Hosted routes were abandoned and the job moved to a self-hosted Vast.ai GPU box.

## 2. GPU run & spend

- **Box:** `65529577` — France RTX A6000 48 GB, `$0.6467/h` all-in, `ssh6.vast.ai:16194`.
- **Window:** ~23:37 CET → ~00:28 CET (~51 min) on 2026-12-12/13.
- **Spend:** **$0.4525** (Vast credit $1.8755 → **$0.4230**), well inside the approved **$0.85 hard cap**.
- **Close-out:** verified queue/training complete → pulled all weights, plates, and manifests home → **destroyed** via API (`DELETE_HTTP 200`, `STILL_PRESENT []`).

## 3. Provisional nude keyframes (12 rendered, 12/12 passed after head-lock)

- **Checkpoints tested:** `lustifySDXLNSFWSFW_v20.safetensors` (uncensored SDXL) and `juggernautXL_version6Rundiffusion.safetensors`, with `OpenPoseXL2` full-body 832×1216 stick-figure drivers.
- **Raw full-body SFace:** 0/12 passed (0.193–0.453) — full-body heads are only ~135–150 px and LoRAs transfer softer at that scale.
- **High-res solo-LoRA head-lock (`lock_nude_heads.py`):** re-rendered each head at 640×640 on JuggernautXL with its solo LoRA (`dd_ohwx` @ 0.90, `az_ohwx` @ 1.30), Poisson-blended onto the nude body (genitals untouched), and re-gated:
  - **DD (6/6 PASS):** SFace **0.572–0.657** (head-only up to 0.847).
  - **AZ (6/6 PASS):** SFace **0.663–0.723** (head-only up to 0.724).
- **Visual check:** LUSTIFY v2 rendered explicit flaccid penis + scrotum + pubic hair cleanly, no hands covering the groin, no extra limbs. Note: the `semi` prompt variant still rendered flaccid, so all 12 cards are labelled `soft` honestly. A mild neck halo was noted on the blended head.

## 4. Provisional DDp / AZp cards

- Location: `media/ddaz_gen_probe/gen_cards/` (`manifest.json` + SHA-256 per card).
- 6 `DDp_soft_{101,102,103,104,201,202}.png` and 6 `AZp_soft_{1101,1102,1103,1104,1201,1202}.png` (512×512 navel-to-mid-thigh crops from the 12 SFace-passing plates).
- **Limit:** there is no embedding/SFace classifier for genitals; acceptance of final cards is visual (director + agent), not numeric.

## 5. v2 mixed-crop LoRA training (LUSTIFY v2)

- **Datasets:** mixed original portraits (16 DD, 20 AZ) + locked full-body nudes (6 each) + waist-to-thigh torso crops (6 each) + groin cards (6 each) → **34 DD images**, **38 AZ images**, explicit Kohya TOML configs.
- **Flags:** `sdxl_train_network.py`, base `lustifySDXLNSFWSFW_v20.safetensors`, dim/alpha 16, `--network_train_unet_only`, `--optimizer_type=AdamW`, lr 1e-4, cosine, `min_snr_gamma=5`, **800 steps** at ~1.01 it/s (844 s DD / 845 s AZ), `rc=0` for both.
- **Pulled weights:** `higgsfield/lora_weights/sdxl_v2_provisional/dd_ohwx_v2.safetensors` (SHA-256 `baa54e6a…`) and `az_ohwx_v2.safetensors` (SHA-256 `a4c58ef1…`).
- **Native v2 full-body verification (no head swap):**
  - **DD:** SFace **0.426** (up from 0.367 on untrained v1), clean cohesive body + explicit flaccid genitals, no neck seam.
  - **AZ:** SFace **0.485** (up from 0.388), clean body + explicit genitals, minor halo artifact at hairline.
  - Both improved substantially but remain just under the **0.50** SFace floor on 135–142 px full-body heads.

## 6. Conclusions & next steps

1. **Genital rendering works on LUSTIFY v2 + v2 LoRA** with cohesive body/genitals in a single native pass.
2. **Native full-body face lock at 0.50 needs one more tweak** — increase portrait repeat/weight in the v2 dataset or use waist-up/mid-thigh framing (faces ≥160 px, where v1 already passes ≥0.55). Today, the high-res head-lock step already delivers 12/12 SFace-passing nude plates.
3. **When director supplies real DD genital photos**, replace the provisional `DDp` crops in `dd_v2` and retrain `dd_ohwx_v3` with the same TOML recipe (~14 min on an A6000).

## 7. Reusable scripts

- `tools/vast/render_gen_keyframes_solo.py` — OpenPoseXL2 nude keyframe generator + on-box SFace gate.
- `tools/vast/lock_nude_heads.py` — high-res solo-LoRA head-lock + DDp/AZp card extractor.
- `tools/vast/train_gen_v2_lora.py` — mixed-crop v2 dataset builder + TOML + Kohya trainer.
- `tools/vast/verify_gen_v2.py` — native v2 nude render + SFace verification.
