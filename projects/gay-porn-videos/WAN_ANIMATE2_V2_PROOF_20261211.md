# Wan 2.2 Animate-2 v6 (Trimmed 20-Step CFG 3.5) Proof — 2026-12-11 03:21 CET

## Result
Second two-pass Wan 2.2 Animate-2 run on RTX A6000 48 GB (`65196575`, Quebec, $0.5089/h; cold Danish host `65195094` discarded after 14 min in `loading` per doc 64). Targeted the three v5 blockers: portrait-prefix trimming, watermark hallucination (20 steps CFG 3.5, no LightX2V, hard watermark negative), and standing base motion (`vace_proof_a.mp4`).

**Spend & teardown:** credit **$11.2774 → $10.2629** (~$1.01 across both hosts including the ~20 min idle gap after `timeout 800` killed the SSH poller while ComfyUI kept rendering). Box `65196575` **destroyed** (`POST_DESTROY None`); zero arc instances running.

## Mandatory arrival analysis (`media/ddaz_clips_v6/v2_azdd_final_00001_.mp4`)
| Metric | Result |
|---|---|
| Stream spec | h264 832×480, 16 fps, **81 frames** (5.0625 s), no audio |
| Motion | diff mean **5.813** (min 1.564 / max 21.869), **0 frozen frames** |
| Luma stability | mean **152.59**, std 7.06, **0 black frames** |
| 5-frame strip | `/a0/usr/projects/vast/media/perseus_assets/analysis/v2_azdd_final_strip.png` |
| Visual count / anatomy | **2 adult men, 2 heads** in all 4 motion panels, natural intertwined contact, **no digital mask seams or merged bodies** |
| Framing | **Standing framing NOT held** — Animate-2 reimagined the motion onto a bed/couch |
| Watermark | **STILL PRESENT** — vertical **`JAROVZONE`** text along the right edge + bottom-right figure logo in all 4 motion panels (no longer `LATINBOYZ.COM`) |
| Portrait prefix | Frames **0 and 2** are still giant reference portraits (`ImageFromBatch` used `trim_image=1`, which stripped only 1 of the ~3–5 portrait-prefix frames) |
| SFace (reference portraits) | Frame 2 DD **0.879**; Frame 0 AZ **0.841** |
| SFace (two-men motion, f5) | Left DD **0.134**, Right AZ **0.169** — **FAIL** (<0.50) |

## Conclusion / decision point
Animate-2 transfers strong reference *portraits* but does not lock identity inside the reimagined motion frames, reinterprets the scene onto a bed regardless of a standing base clip, and leaks adult-site watermarks (`LATINBOYZ.COM` → `JAROVZONE`) even at 20-step CFG 3.5 — indicating a baked-in training-data prior in the Animate-2 weights, not a 4-step LoRA artifact.

**Recommendation:** stop spending on Animate-2 for this beat. Return to **Wan 2.2 Fun VACE** (watermark-free on the same host, deterministic pose via `control_video`, kept 2 men across all 85 frames) and lift identity on the *still plate* before VACE — either (a) train a dedicated **DD/AZ SDXL LoRA** (~20 min on a 48 GB box, ~$0.20) so faces come from a learned concept rather than single-image InstantID, or (b) crop/inpaint the watermark + trim+4 if Animate-2 is retained solely as a post-pass.
