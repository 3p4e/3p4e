# AZ Genital Step 2 — `az_genital_v1` LoRA + 1:1 Inner-Genital Inpaint (2026-12-13)

## Verdict
**Visual gate FAILED — do not advance to video spend.**

The genital-only LoRA on `supertavo/LUSTIFY-v2.0` locked the **bright red ring at the base** (1,195 saturated-red pixels), but the 1:1 text-conditioned groin inpaint still produced a **vague, smooth, flaccid nub without a defined bulbous glans or shaft structure** (`media/ddaz_gen_probe/az_genital_v1_step2/compare_ref_vs_inpaint.png`).

## Root cause (grounded in logs + KB §1)
1. **Text description is NOT a lock (KB §1 One Law).** The inpaint prompt described the anatomy in words without an image-conditioned reference (IP-Adapter / ControlNet). The LoRA learned the high-contrast local prop (red ring) but LUSTIFY v2's smooth idealized anatomy prior overrode the shaft/glans shape.
2. **CLIP 77-token truncation:** Modal log explicitly reported `Token indices sequence length is longer than the specified maximum sequence length for this model (102 > 77)`, truncating the tail of the prompt (`sparse short light brown pubic hair around the base, light skin texture...`).
3. **Plate resolution:** `fixed_jugg_AZ_front_301.png` has a small groin (~130 px wide); even upscaled 1024×1024 waist-to-thigh, the inpaint lacked structural guidance.

## Verified facts
- **Modal app:** `ap-1KFz0o9Y9e0IAQOnZ0Kg0V` (`vast-ddaz-az-genital-v1`), stopped, 0 tasks.
- **Runtime:** 701.2 s total (533.2 s training, 800 steps, loss converged).
- **LoRA:** `/vol/out_az_genital_v1/az_genital_v1.safetensors` (162.6 MiB)
  - SHA-256: `d2220a02350fb785c304fa9273b1bd06c5887f9a6aeeb2ffc09f4ba0c230d860`
  - Local copy: `higgsfield/lora_weights/sdxl_genital_v1/az_genital_v1.safetensors` (gitignored)
- **Dataset:** 6 real aspect-preserved v5 cards (`az_gen man`) + 2 SFace-gated waist-to-thigh torso crops (`fixed_jugg_AZ_front_301.png`, `hands_hips_304`).
- **Inpaint:** `inpaint_az_groin_00.png` (1024×1024, LUSTIFY v2 + `az_ohwx_v4` @ 1.10 + `az_genital_v1` @ 1.20, 28 steps, CFG 6.5, strength 0.85).
- **Modal billing after Step 2:** Metered $7.19, Credits -$6.76 (~$0.58 for Step 2), **Billed Cost $0.00** (~$23.24 free credit remaining).

## Next route (requires owner approval — no GPU launched)
**Image-locked genital inpaint (IP-Adapter / ControlNet reference + inpaint):** attach one of the v5 real reference cards directly to the inpaint pass via IP-Adapter (`h94/IP-Adapter` SDXL) on LUSTIFY v2, with a concise (<60 token) prompt and a groin mask derived from the actual groin box rather than a fixed ellipse. Gate visually against `az_real_cards_v5/` before any Wan VACE video render.
