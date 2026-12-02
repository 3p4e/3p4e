# Showcase render review, 1 Dec 2026 (5-frame strips of every clip; picks for the edit)

| Film | Picks / trims | Rerendered | Dropped / notes |
|---|---|---|---|
| shipbottle | s1_h c1 or c2, s1_v, s4_v, s5_h, s5_v; rerender: s2_h c2, s3_h c1, s2_v, s3_v first 2 s | s2 + s3 (h, v): end keyframe rebuilt from the s1 keyframe (same three-masted ship) | first pass: ship morphed into a one-mast sloop; s4_h rigging swings hard (use 2.5 s) |
| smokva | s1_h c2, s2_h c2, s2_v, s3, s5 | s1_v (pass: one fig splits cleanly); s4_h/s4_v twice with distilled (umbrella flips into a tower both times) -> dev | dev s4 (3rd render) shows the same move: the camera dollies past a foreground umbrella -> use the first 2.4 s |
| quick | s1_h c2, everything else | — | all pass |
| riviera | s1_h c2, s3, s4, s5, all 9:16 | s2_h c1 (pass: yacht stays solid) | first pass: both s2_h melted the yacht into a white blob |
| dyness | s1_h c2, s3_h c2, s2, s4, s5, all 9:16 | — | s1_h c1 invents a blue screen + holes on the unit front |
| clonakilty | s1_h c2, s2_h c2, s3_h first 2.5 s, s4, s2_v, s3_v, s4_v; s1_v first 3 s | — | s5 h/v: the label turns into garbled letters on the push-in -> use the first 1.5 s, close on the official product photo (Galley Head) |
| eldrive | all | s1_h c1/c2 (failed 22:28, ComfyUI host-buffer error) | pick s1_h c2 (c1: one charger changes colour) |
| swissarabian | s1_h c2, s1_v first 1.5 s, s2_v, s3 h/v first 2.5 s, s4, s5 | all 12 (failed 22:28) | s1_h c1 / s1_v middle: the faceted gold cap turns into a plain cube; s3: smoke flowers become solid sunflowers after ~2.5 s; s2_h: c1 smoke turns into a solid yellow blob; c2 good until a second moon appears -> c2 first 3.4 s |

Timing (RTX PRO 6000 96 GB): LTX-2.5 distilled 8 steps ≈ 56 s per 5 s clip; LTX-2.5 dev 30 steps CFG 3.5 ≈ 256–280 s (≈ 4.4 min).
Lesson: after ~3 h of LTX renders ComfyUI's host buffer failed (`hostbuf_reserve_address_space: mmap reserve failed`, LoadImage
"cannot reshape array"), every later job failed in seconds and the queue looked "done". Restart ComfyUI between batches and count
outputs per film, not just RENDER_DONE lines.
