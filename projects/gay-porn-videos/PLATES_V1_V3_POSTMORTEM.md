# DD/AZ plates v1–v3 postmortem (2026-12-10)

## Outcome: 0 passing plates across v1, v2, v3. Credit $5.99 -> $1.7112. All boxes destroyed.

| Pass | Route | Box | Result |
|---|---|---|---|
| v1 | LUSTIFY v2 (4-ch swap) + img2img @0.62 from single card | 65084791 (3090) | Painterly defect fixed (photoreal); composition failed (man+woman / single face) |
| v2 | LUSTIFY v2 txt2img + 2-face detection + rectangular face paste + img2img harmonize | 65101246 (A6000) | 2-face detection on 4/6; vision: man+woman or extra woman; rectangular wall/hair seams |
| v3 | LUSTIFY v7 + `mrcuddle/Gay-NSFW-SDXL` LoRA + inner-oval paste + small-crop img2img | 65112493 (L4) | 4/6 saved locked; `a_wide_s101` SFace PASS (2 faces, DD 0.570 / AZ 0.894) but vision FAIL (man+woman, corrupted face patches); `b_close_s101` 3 men + white oval cutouts |

Two US 3090 hosts (65107306, 65109652) stalled 20+ min in `loading` and were destroyed immediately per doc 64.

## Verified root causes
1. **Composition is not deterministic from text + LoRA alone.** Even with `Gay NSFW SDXL` (`rating:explicit, 2boys, male_focus`), LUSTIFY's prior still produces a woman in half the frames and a third man on the close-up. SFace passing two male centroids does NOT prove two men are in the frame (`a_wide_s101` passed SFace on a man+woman plate). Vision sex/count check is mandatory.
2. **Custom PIL face-patch + small-crop img2img is broken.** Running SDXL img2img on a small padded crop corrupts the face at full res (`a_wide_s101`); running it at strength 0.50 with a tight oval leaves unharmonized white cutouts (`b_close_s101`). Do not iterate on this hand-rolled patcher.
3. **Dependency missed:** `peft` is required for diffusers `load_lora_weights`.

## Next fix (one targeted pass, ~$0.30, before credit runs out)
- **Pose lock first:** ControlNet OpenPose/DWPose conditioning from a verified two-man pose (e.g. `media/gay_porn_test/hosted/kf03.png`) so the geometry is two men before sampling.
- **Native InstantID instead of PIL paste-back:** run **ComfyUI-InstantID** (cloned cleanly on v1) at native 1024² with InsightFace FaceID embeddings for DD and AZ — no rectangular/oval paste-back and no tiny-crop corruption.
