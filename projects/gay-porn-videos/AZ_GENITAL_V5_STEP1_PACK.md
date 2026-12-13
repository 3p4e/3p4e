# AZ Real Genital Reference Pack v5 — Step 1 Record (Zero-GPU)

**Date:** 2026-12-13 · **GPU spend:** $0.00 · **Modal tasks running:** 0 · **Billed Cost:** $0.00

## 1. Deliverables (gitignored under `media/*`)

- **Cards + captions + manifest:** `media/ddaz_gen_probe/az_real_cards_v5/`
  - `az_gen_00_154055.png` … `az_gen_05_165434.png` (6 PNG cards, 658×1024 px)
  - Matching `.txt` kohya captions per card (`az_gen man` token)
  - `manifest.json` (v3): per-card source SHA-256, crop coords, output SHA-256, attributes
- **Reproducible builder:** `tools/vast/build_az_genital_pack.py`
- **Privacy check:** `git check-ignore` confirms `media/*` ignores the entire pack; no explicit images or biometrics are tracked.

## 2. Verified root causes of the v4 rejection ("AZ genitals are slop")

| Defect | Evidence (code + visual audit) | Fix in v5 |
|---|---|---|
| **2.22× aspect squash** | 1836×4080 originals force-resized to 512×512 in `modal_az_v4_train.py:146` | Native aspect preserved: 1836×2856 crop → 658×1024, `INTER_AREA`, no stretch/pad |
| **Wrong state caption** | All 6 erect circumcised reference photos captioned `"soft hanging flaccid penis"` (`modal_az_v4_train.py:150`) | Accurate captions: `erect circumcised penis, thick substantial girth shaft, large bulbous exposed glans, bright red cock ring around the shaft, sparse short light brown pubic hair` |
| **Clipped framing** | Initial ring-anchored crops clipped glans tip or scrotum | Full-width groin crop `x=0..1, y=0.18..0.88` encloses all 6 measured groin boxes with margin; glans tip, full shaft, red ring, pubic hair in frame |
| **Weak SDXL anatomy prior** | JuggernautXL v6 generated a smooth indistinct nub/slit + vertical abdominal hair strip | Step 2 must use an explicit-anatomy checkpoint + 1:1 inner-genital inpaint (image lock), not a face LoRA alone |
| **No genitals in 720p plate** | `plate_v10_clean.png` (used by `vace_modal_01`–`04`) is cropped at the waist/hips | Step 3 requires a groin-visible plate; the waist-up plate cannot show genitals |

## 3. Reference pack attributes

- **Measured state:** erect / engorged, circumcised (exposed bulbous glans), thick shaft with slight upward curve, bright red cock ring around the shaft, sparse light-brown pubic hair, light skin tone.
- **Angles:** front (`154055`), front ¾ (`154102`), front with hand gripping shaft (`163423`), low angle upward (`165421`, `165429`), high angle downward (`165434`).
- **Measurement provenance:** 5 boxes + all 6 red-ring centers measured via HSV/vision; `165429` vision-blocked → corroborated by local skin histogram (0.945 correlation with `165421`).

## 4. Step 2 plan — awaiting explicit owner approval (NOT launched)

1. **Genital-only LoRA (`az_genital_v1`):** train only the 6 v5 cards + 2–4 matched torso transitions (not diluted into 25 face cards), on an explicit-anatomy SDXL checkpoint (e.g. LUSTIFY v2), separate token `az_gen man`.
2. **1:1 inner-genital inpaint on a groin-visible plate:** waist-to-thigh AZ plate → inpaint groin oval 1:1 with `az_genital_v1` + reference conditioning, gated visually against `az_real_cards_v5` before any video spend.
3. **Only after visual pass:** wire the groin-locked plate into a groin-visible 720p Wan VACE proof on cached Modal L40S (1500 s cap, free-credit balance reported before/after).
