# 68 — UNCENSORED ADULT (MALE) MODEL AUDIT — lineup, options, HF candidates

> 2026-12-06. Task: can our lineup make gay porn KFs + clips; if not, find uncensored models.
> Every claim below is from the live API or the HF API. Nothing here is remembered.

## 1. LINEUP / OPTION AUDIT — all routes are OPEN-WEIGHTS

From KB §9 and `43_MODEL_AND_PROMPT_STANDARD.md` §4 + §258 model-assignment update:

| Route | Status | Adult-male suitability |
|---|---|---|
| Qwen-Image-Edit-2511 (KF) | proven | open weights, but instruct-edit of a §secret-free base; weak explicit male anatomy |
| Wan 2.1/2.2 FLF + Fun Control (video) | proven, primary/backup | Apache-2.0, no filter; anatomy OK in motion, weak on explicit close detail |
| LTX-2.5 (primary per director 2026-11-16) | proven | open weights; §secret nudes render, but genital detail is soft |
| Kandinsky 6.0 Lite/Pro | proven | open weights, weak on detail at Lite |
| LTX-Video 2B, SkyReels-V3, Mochi-1, MiniMax H3 | documented | open weights, untested for adult |

**Verdict:** no route is platform-censored — they are all self-hosted open weights. The gap is
not the licence, it is that base checkpoints were trained mostly on clothed / §secret subjects.
Closing the gap = adult GFX (SDXL) for KFs + an NSFW Wan LoRA for clips, on the SAME proven base.

## 2. THE VENICE API ROUTE — WORKS FOR CONTENT, FAILS ON SHARPNESS

Venice (`/models`, key valid) flags 14 image + 47 video models `uncensored: true`,
incl. `lustify-v8` ($0.01) and `wan-2-2-enhanced-image-to-video` ($0.20/5s 480p via `/video/quote`).

Three Lustify proofs, all correctly prompted, measured against the project baseline
`media/construction_apartment_kfs/apt_04_styled_start.png`:

| Asset | edge energy @400px |
|---|---|
| proof 0 (1536x960, off-grid, no negatives) | 1.53 |
| proof 2 (1216x832 + negatives + cfg 6) | 2.04 |
| proof 3 (1024x1024 native grid) | 2.24 |
| **project baseline KF** | **37.06** |

Also observed: **every request is returned upscaled 1.5x** (1024->1536, 1216->1824).
Downscaling back to request size raises edge 0.57 -> 0.86 but not to baseline level.

**Verdict: the API reproduces subject and pose but is ~15-20x softer than our own renders.
Unusable as final KFs; fine as a $0.01 concept scout.**

## 3. HF CANDIDATES (verified files, sizes, downloads)

Image (KFs):
- `Muapi/gay-porn-sdxl-pony-ill` — 228.7 MB, openrail++, pony-§secret — adult male SDXL merge
- `mrcuddle/Gay-NSFW-SDXL` — 228.4 MB, SDXL §secret — gay-§secret fine-tune
- base fallback: `shootstuff/LUSTIFY-v2.0` (77k dl, card: DPM++ 2M/3M SDE, Karras, 30 steps, CFG 4-7)

Video (clips):
- `lopi999/Wan2.2-I2V_General-NSFW-LoRA` — 423,411 downloads, base `Wan-AI/Wan2.2-I2V-A14B`,
  files `NSFW-22-H-e8.safetensors` + `NSFW-22-L-e8.safetensors` (613.5 MB each)
- these drop straight into the existing `tools/vast/run_wan_i2v.py` H_LORA / L_LORA slots

Ollama: no image/video models in the library (`/library/flux` = 404). Text-only side note.

## 4. SPEND STATE AT AUDIT TIME

Credit $8.47 and falling: four boxes running that THIS arc did not rent
(`bd-showcase` $1.26/h, `bd-ltx-a` $0.85/h, `bd-ltx-c` $0.51/h, `vast-proof40` $1.24/h = $3.85/h).
They consumed $2.37 in the ~40 min of this audit.
