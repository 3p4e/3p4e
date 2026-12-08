# Gay porn videos — project branch

> Branch `project/gay-porn-videos`. Opened 2026-12-08 on director instruction.
> Everything here is grounded in `.a0proj/memory/autodream/memories/uncensored_model_routes.md`
> and the existing probe assets; nothing is claimed as working that was not measured.

## Purpose

Adult male/male video production on the VAST stack: explicit keyframes first, then
image-to-video. Separate branch because the register, the model set (uncensored) and
the gates differ from the B2B/film work on `main`.

## Evidence base as inherited (2026-12-06)

| Item | State |
|---|---|
| Venice hosted catalogue (Lustify SDXL img; Wan 2.2 / MiniMax H3 vid) | identified, **video never run** |
| API smoke test (~$0.01) | returned **blurry**; proved reachability only |
| Self-hosted SDXL + LoRA keyframes | 3 frames, ~7.3 s each; **painterly**, one **extra man**, one **mangled hand** → **conditional pass** |
| Edge sharpness | self-hosted 9–18 vs API 1.5–2.2 vs studio baseline ~37 |
| Assets | `media/gay_porn_test/` (3 proofs + `hosted/kf01..03.png`), now un-ignored on this branch |

## The standing blockers

1. **The look is wrong.** Painterly, not photoreal. Decide: prompt wording vs LoRA bias vs
   model choice — diagnose before re-rendering (the memory's own instruction).
2. **Subject defects.** An extra man appeared; count must be anchored on weak-conditioning
   models (prompt law: count anchor + "no other people in frame"), and the frame visually checked.
3. **Hands.** Mangled hand = plate defect, not a prompt-clause problem (anti-slop rule 14).
4. **No video pass exists.** Wan i2v is the proposed next step, gated on 1–3.
5. **Venue terms unconfirmed** for publication (adult content, age verification, likeness).

## Identity rules that apply here

- Real photographs for identity references — **the DD card is real-photo derived** (`faces/dd_cards_final/`, SFace-verified, threshold 0.50 via `tools/gate_proof.py`).
- The **partner is deliberately AI-generated** (director call, 2026-12-08): acceptable because he is a *new* character with no real-person claim, not a substituted real identity. State this in the provenance whenever his frames ship.
- **DD is the feminised persona** — beard must be excluded in the negative; SFace is run against the DD centroid, not the raw face.

## Route under test

`DD card (image1) + generated male (image2) → explicit keyframe → Wan/LTX i2v`.
LTX-2.5 distilled needs `optional_cond_indices: "0"` and is identity-weak at 0.7 (count anchor
required); Wan-FLF 14B is strong-conditioning but `length` is pinned to 81. Pick per the clip
once keyframes pass.

## Gates before any video

- Face ≥200 px in the keyframe, SFace ≥0.50 vs the DD centroid
- Exactly two men (count anchor + visual count on the strip)
- Hands checked at full resolution, not thumbnail
- Register: photoreal, not painterly — compare against the ~37 studio baseline, not against the
  1.5–2.2 API proofs

## Canonical paths

- `media/gay_porn_test/` — probes, un-ignored on this branch
- `media/gay_porn_test/hosted/` — hosted-route keyframes
- `tools/gate_proof.py` — SFace identity gate
- `tools/analyze_clip.py` — spec/motion/luma/strip once video exists
