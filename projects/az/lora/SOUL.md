# AZ Soul (Higgsfield), owner-approved 1 Dec for AZ reference images only
- Soul V2 (type soul_2), name "AZ", trained on 20 of the owner-approved retouched photos:
  02 03 04 05 06 07 08 14 16 17 19 20 21 22 24 25 27 29 31 32 (15 and 30 left out by the owner; 10 11 12 have no face).
- Cost: 25 credits. Usable with the Higgsfield models soul_2 and soul_cinematic.
- Use: (1) AZ character card, (2) 30-40 reference images at normal lens distances, outdoors, full body and medium shots
  for LTX LoRA v8, (3) first frames with AZ's exact face. All video renders stay on LTX-2.5 on the rented box.
- Gate: 8 test portraits first; the owner confirms the likeness before anything else is generated.

## Test result (1 Dec)
20 test portraits + 4 re-runs (`soul_test_prompts.json`). Owner: "excellent, with hair or without hair".
- With "bald, smooth closely shaved head, light stubble" in the prompt: strongest likeness of any method (close-ups and medium shots).
- Without it, the Soul adds hair. Wide/night shots drift; the tattoo is not learned (generic star) — use the real photos for it.
- Dataset for LTX LoRA v8: 36 generated (`soul_dataset_v8_prompts.json`), 33 kept (dropped 12 overexposed, 27 phone in hand,
  28 shirtless) + v6 real photos/crops minus 15 and 30 → `dataset_v8.json` (99 items), `az_lora_v8.yaml`.

## v8 result (1 Dec 05:10)
v8 trained (TRAIN8_DONE 04:44; LoRAs on the relay, sha256-verified). Same seed/settings as draft 2 (AZ_STR 1.3, KF_ST 0.5) on
shots 01_v, 26_v, 18_v, 24_h: faces are near-identical to v6. In the IC-LoRA motion-transfer pipeline the face is fixed by the first
frame and the guide, not by the identity LoRA. Next: put AZ's face into the first frames (Qwen edit with the approved Soul close-ups
as identity reference, `kf_face.py`), then hold the first frame more firmly.
