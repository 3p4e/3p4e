# Solo-LoRA Unified-Plate → Wan 2.2 Fun VACE — Grounded Progress Report (2026-12-12)

> Branch: `project/gay-porn-videos` · Warm box: `65485957` (Delaware RTX A6000 48 GB, `ssh2.vast.ai:16554`, **$0.489/h all-in**)
> Standing rule applied: keep the warm box only while actively working; pull → verify → analyze before any destroy/stop.

## Why the previous route failed (measured, not guessed)

1. **Post-hoc `inswapper_128` on full-body 720p (`vace_720p_v5_hq_swapped.mp4`) failed identity:**
   - Faces in full-body 720p are only **69×89 px** (below SFace’s 112 px reliable floor).
   - True SFace cosine vs enrolled centroids (floor 0.50): **DD 0.138, AZ 0.072** (real DD card scores **0.959**).
   - Full-card ensemble + 2× upscale still produced generic blurry faces (single-frontal test: 0.156–0.209).
2. **Full-frame dual-LoRA generation (`lora_midplate.png`, 18 s) locked DD but blended AZ:**
   - Waist-up faces are **151–159 px wide**, and left face scored **DD 0.573** (>0.50).
   - Right face scored **DD 0.522 / AZ 0.381** because both LoRAs were loaded globally in one prompt.
3. **Naive inpaint and naive composite both failed:**
   - Full-frame upscale + large head/neck mask at 0.70 denoise melted the head into a neck patch.
   - `VAEEncodeForInpaint` + `LoadImageMask` on grayscale PNG produced a solid gray rectangle.
   - Global img2img wall-fusion (`denoise 0.22–0.30`) degraded identity (**DD 0.424–0.501, AZ 0.334**) and was rejected.
   - Cropping a thick 16 px synthetic stick-figure video (`v8`) bled **red torso/hip annotation lines** onto the men’s skin, and loose GrabCut masks left a center wall seam.

## Working plate recipe: Solo-LoRA renders → tight person-only matting → one shared wall

1. Render **DD solo** with `dd_ohwx.safetensors` (JuggernautXL + OpenPoseXL2, 1280×720, 10 s):
   - Prompt prefix: `photorealistic waist-up photograph of one adult man, ohwx_dd man, standing on the left side of an empty plain warm beige studio wall, shirtless...`
   - Seed `20261212`, LoRA strength `0.90`, steps `30`, CFG `5.5`, `dpmpp_2m_sde` / `karras`.
   - Face 145×203 px: **CENT_DD = 0.587, CENT_AZ = 0.128**.
2. Render **AZ solo** with `az_ohwx.safetensors` (12 s):
   - Same template on the right side, `ohwx_az man`, seed `20261213`, LoRA strength `0.95`.
   - Face 157×213 px: **CENT_AZ = 0.512, CENT_DD = 0.168**.
3. **Tight per-person GrabCut matting** (DD cropped to x∈[150,600], AZ to x∈[680,1180]; 15 px sure-background border, sure-foreground head+torso cores, 6 iterations, largest connected component) onto **one uniform warm-beige studio wall**:
   - Result `plate_v9_clean.png`: **DD 0.591 / AZ 0.125** (left), **AZ 0.508 / DD 0.169** (right), zero split-screen wall seam, faces pixel-identical to the passing solo renders.
4. **Thin-limb native 1280×720 driving clip (`drive_thin_v9.mp4`):**
   - 4–5 px limbs (no thick 16 px hip bars), head circle radius ≈ 0.44 × face width, aligned to the plate’s exact InsightFace head centers `(390, 174)` and `(903, 174)`, 81 frames at 16 fps, subtle breathing/sway.

## VACE v8 arrival gate (first proof of the solo-LoRA composite plate)

- File: `media/ddaz_clips_720p/vace_720p_v8.mp4` (SHA-256 `7a97418e9ddefc8fca2c946b563023b3c400b0225f9a893162b52703cd86e015`), Stage 2 render **410.2 s**.
- Stream: h264 **1280×720**, **16 fps**, **85 frames** (5.312 s), no audio.
- Motion: diff mean **0.967** (min 0.086, max 16.384), **0 frozen frames (0%)**.
- Luma: mean **149.26**, std **3.14** (min 135.02, max 150.79), **0 black frames**, detail_std_mean **48.21**.
- Per-frame SFace across **all 85 frames (170/170 faces detected)**:
  - Left (**DD**): **CENT_DD mean 0.599 / max 0.636** (min 0.574) vs CENT_AZ mean 0.179 — **PASSES ≥0.50 in 85/85 frames**.
  - Right (**AZ**): **CENT_AZ mean 0.451 / max 0.500** (up from 0.072 in v5) vs CENT_DD mean 0.130 — cleanly separated, borderline vs 0.50 after VACE shrank his face from 158 px to 111 px.
- Visual check: sharp, intact faces on both men; flagged **red torso/hip lines** from the thick stick-figure driver and a slight center wall seam — both addressed in v9.

## VACE v9 arrival gate (clean wall + thin-limb driver)

- File: `media/ddaz_clips_720p/vace_720p_v9.mp4` (SHA-256 `63f9b7c86091a0d9262f061efa77e367999d68758fda92aa66f9530c603163b1`), Stage 2 render **410.2 s**.
- Stream: h264 **1280×720**, **16 fps**, **85 frames** (5.312 s), no audio.
- Motion: diff mean **0.864** (min 0.134, max 12.635), **0 frozen frames (0%)**.
- Luma: mean **154.58**, std **3.74** (min 137.98, max 156.19), **0 black frames**, detail_std_mean **40.87**.
- Per-frame SFace across **all 85 frames (170/170 faces detected)**:
  - Left (**DD**, 132.7×187.2 px mean): **CENT_DD mean 0.580 / min 0.542 / max 0.601** vs CENT_AZ mean 0.184 — **PASSES ≥0.50 in 85/85 frames**.
  - Right (**AZ**, 142.5×203.4 px mean): **CENT_AZ mean 0.469 / min 0.443 / max 0.495** vs CENT_DD mean 0.173 — stable identity, no swaps, borderline just under 0.50 because VACE softens the 0.508 plate score by ~0.04.
- Visual gate: **all red/green skeleton lines gone**, **center vertical seam gone** (single unified beige wall), both men consistent across frames with no warping or morphing.

## AZ strength sweep → VACE v10

- Sweeping `az_ohwx` strength at seed `20261213` (6 renders, ~66 s total) found:
  - `0.95` → CENT_AZ 0.508 (VACE v9 softened to 0.469 mean)
  - `1.10` → CENT_AZ 0.565 (MAX_AZ 0.508)
  - `1.20` → CENT_AZ 0.587 (MAX_AZ 0.528)
  - **`1.30` → CENT_AZ 0.607 (MAX_AZ 0.542)** — visually the most natural skin/stubble texture of the sweep.
- `plate_v10_clean.png` (DD solo seed `20261212` @ 0.90 + AZ solo seed `20261213` @ 1.30, tight person-only matting on one uniform wall):
  - Left: **CENT_DD 0.592 / CENT_AZ 0.122**
  - Right: **CENT_AZ 0.614 / CENT_DD 0.188**
- Reusable scripts committed at `tools/vast/build_ddaz_unified_plate.py` (default `--az-strength 1.30`) and `tools/vast/run_ddaz_vace_720p.py`.

## VACE v10 arrival gate — **PASS (both identities locked across all 85 frames)**

- File: `media/ddaz_clips_720p/vace_720p_v10.mp4` (431 KB, SHA-256 `15bae414e023f2679fee0ecbbb0d7925b35e9e407dec1ffe784e2a9c34013a74`), Stage 2 render **410.2 s**.
- Source plates archived locally: `media/ddaz_clips_720p/sources/dd_solo_20261212_s090.png` and `media/ddaz_clips_720p/sources/az_solo_20261213_s130.png`; unified plate `media/ddaz_clips_720p/plate_v10_clean.png`.
- Contact strip + metrics: `media/ddaz_clips_720p/analysis/vace_720p_v10_strip.png` (mirrored to `media/perseus_assets/analysis/ddaz_vace_720p_v10_strip.png`), `vace_720p_v10_metrics.json`, `vace_720p_v10_sface.json`.

| Gate | Measured result |
|---|---|
| Stream | h264 **1280×720**, **16 fps**, **85 frames** (5.312 s), no audio |
| Motion | diff mean **0.904** (min 0.125, max 12.743), **0 frozen frames (0%)** |
| Luma | mean **160.57**, std **3.90** (min 142.59, max 162.02), **0 black frames**, detail_std_mean **43.56** |
| **DD (left, 134.5×190.3 px)** | **CENT_DD mean 0.586 / min 0.557 / max 0.630** (vs CENT_AZ 0.181) — **85/85 frames ≥0.50 PASS** |
| **AZ (right, 143.0×205.3 px)** | **CENT_AZ mean 0.579 / min 0.560 / max 0.604** (vs CENT_DD 0.169) — **85/85 frames ≥0.50 PASS** |
| Visual | **0 red/green skeleton lines**, **0 center wall seam**, natural skin/pores/body hair, undistorted eyes/mouth, no morphing or warping across frames |

## Box close-out (standing rule: destroy after pull + full validation)

- ComfyUI queue checked empty (`{"queue_running": [], "queue_pending": []}`) before teardown.
- Box `65485957` (RTX A6000 48 GB, `ssh2.vast.ai:16554`, $0.4889/h all-in) destroyed via Vast API: `DELETE_HTTP 200 {"success": true}`; verified absent from `/instances/` (`POST_DESTROY_STILL_PRESENT []`).
- Final Vast credit: **$1.8755**.
