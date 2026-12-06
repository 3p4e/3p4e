# #40 The Enchanted Eagle — STYLE PROOF (Ligne Claire) — O1 keyframes + LTX-2.5 dev bf16

> Zero-cost authoring pack. Render only on explicit director GO with the cap below.
> Standards applied: VIDEO_STANDARD_PRACTICE.md (LTX-2.5 30 steps 1536x864, positive-only, keyframe-first),
> METHOD_model_judging_2026-12-05.md (NIM panel gate), tools/bake/kf_hm.py + kf_o1ref.py (O1 driver pattern).

## Scene
Act 2 "Полетот" (the flight), shots S30–S34: eagle lifts prince (crane-up) → flight over fields (track) →
lake appears (pan-left) → golden-fruit tree (crane-down) → gentle landing (crane-down settle).
Style: **Ligne Claire European Cartoon** (grid winner: child 5/5, LTX 5/5) — clear uniform ink lines, flat colors.

## Files
| file | purpose |
|---|---|
| `o1_kf_spec.json` | 5 HiDream-O1 keyframes, 2048x1152, seeds 4030-4034, positive-only Ligne Claire prompts |
| `ltx_jobs.json` | 5 LTX-2.5 clips: dev-bf16, 30 steps, 1536x864, 121f@24, cfg 1.0, strength 0.5 (WIDE action per C1), artifact-only negatives |

## Box run order (1× 96 GB RTX PRO 6000 / A100; not China; inet_down ≥1.5 Gbps; reliability ≥0.97)
1. `tools/bake/setup.sh` (LTX weights + HiDream; skip Ming unless alt pass wanted) → wait `ALL_DONE` in setup.log
2. `tools/bake/venv_img.sh` → wait `VENV_IMG 0`
3. Keyframes: adapt `kf_o1ref.py` with `o1_kf_spec.json` → `kf/*.png` (2048x1152 → center-crop 1536x864 for LTX)
4. **NIM judge gate** on the 5 keyframes (METHOD §2.1: blind×2, hard gate, weighted score) — a failed kf is re-rolled with a new seed BEFORE video
5. `render/ltx_batch.py ltx_jobs.json` (top-level negative/steps/cfg/fps/strength already present per box lessons)
6. **NIM judge gate** on the 5 clips (METHOD §2.2: defect gate + motion adherence + first-last SSIM)
7. Pull everything home (kf, clips, judge JSONs), verify byte counts
8. **Destroy the box** (standing rule) — report credit before/after

## Ming variant (included per director 2026-12-06)
`ming_kf_spec.json`: same 5 prompts via `inclusionAI/Ming-Image-0.2-Design` (MIT), 2560x1440, 12 steps,
seeds 4130-4134 (O1 seeds +100) — run with tools/bake/kf_hm.py pattern (infer.py --task text-to-image --local-files-only).
NIM judges O1 vs Ming side-by-side per shot; winner feeds LTX.

## Fresh market shortlist (vastai CLI, 2026-12-06 18:53 CET)
| $/h | GPU | VRAM | disk | Mbps | rel | geo | id | note |
|---|---|---|---|---|---|---|---|---|
| 0.935 | A100 PCIE | 80G | 283G | 2802 | 0.971 | Bulgaria | 64277115 | cheapest proven |
| 0.964 | A100 SXM4 | 80G | 678G | 8148 | 0.992 | Oregon US | 61618929 | **recommended** |
| 1.271 | RTX PRO 6000 Max-Q | 95G | 944G | 1576 | 0.997 | Croatia | 64422528 | exact bake-off GPU class |
| 0.335+ | GB10 | 119G | 356-2756G | 2-8.7k | 0.98+ | SG/FR/CA/US | various | ARM+Blackwell: stack compat UNPROVEN — do not pick without a test |
48GB tier (A6000/A40 ~$0.51-0.55/h) fits LTX+O1 only; Ming 2560x1440 at 12 steps risks OOM there — use 80GB+ for the 3-model proof.
(Q RTX 8000 listings excluded per proven-bad list.)

## Cost estimate (cap request)
| item | est. |
|---|---|
| setup (weights ~80 GB + venvs) | 45–60 min |
| 5 O1 keyframes (50 steps) | ~10 min |
| 5 LTX clips (30 steps, 1536x864, ~3.6 min each per METHOD setting C) | ~18 min |
| judging + overhead | ~15 min |
| **box total** | **≈ 1.5–2.0 h @ ~$1.0–1.4/h ≈ $1.5–3.0** |
| Ming pass (+5 kfs, 12 steps) | ~10 min |
| **requested cap** | **$5.00** (covers 2h on the $0.96/h A100 + re-roll buffer) |
