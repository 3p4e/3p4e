# Route pick — director decision 2026-12-10

> Director, verbatim: **"SDXL/Lustify (uncensored, proven), K6 Lite"**.
> Chosen from `MODEL_OPTIONS_EXPLICIT_CONTENT_MATRIX.md`, where both are licence-clean
> (SDXL OpenRAIL++-M / Apache-2.0 base; K6 Lite Apache-2.0) and both are already proven here.

## The pick

| Stage | Model | Why this one |
|---|---|---|
| Keyframe plates | **SDXL + Lustify LoRA** | uncensored, adult-purpose-built, already produced 3 explicit proofs at 7.3 s each |
| Video | **Kandinsky 6.0 Lite distilled** | Apache-2.0, **native AAC 44.1 kHz audio**, proven `render_k6_batch.py` runner |
| Held in reserve | Wan 2.2 VACE / Fun Control | Apache-2.0, for anything K6's anatomy collapse ruins |

**Rejected:** LTX-2.5 (AUP bans explicit), Wan-only (loses native audio).

## Blocked — credit is $0

`GET /users/current` → **credit 0**, `can_pay true`. Per KB §10, contracts return success at
$0 but never provision. Two boxes from this arc exist (`ddaz-k6-dev` 3090 $0.271/h,
`ddaz-o1-keyframe` A100 $0.404/h) but both are `exited`/`created` and SSH times out — likely
no disk retained.

### Sized top-up (from real rates, not a guess)

| Item | Rate | Time | Cost |
|---|---|---|---|
| SDXL/Lustify, 3 plates | A30X $0.322/h | ~15 min incl. bring-up | $0.08 |
| K6 Lite, 3 clips @ 2.5 min | A6000 48 GB $0.511/h | ~8 min | $0.07 |
| Provisioning + weight download + slack | — | — | ~$0.35 |
| **Minimum viable** | | | **≈ $0.50** |
| **Sensible (one retry ladder)** | | | **≈ $1.50** |

## Standing constraints at pick time

- **Weights land on the box, not here.** `k6_autorun.sh` sets `HF_HOME=/workspace/hf` on the
  rented instance and prefetches 26.6 GB (K6 Lite + VSR) there; only `/workspace/out` results
  come home. Local disk needs room for the three plates and the pulled clips only — it does
  not gate the render.
- Vast.ai's "obscene" clause still unclarified in writing; keyframes are safe, publishing is not.
- Consent on file (`CONSENT_AND_LIKENESS_RECORD.md`) — plates may be made now.
