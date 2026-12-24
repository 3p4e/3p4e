# Technogym "First Stroke" render package

Concept: projects/b2b-studio/docs/CONCEPT_technogym_first_stroke_2026-12-21.md (brief approved by the owner 21 Dec 2026).
Generic unbranded previsualisation. Not a Technogym asset. Label as AI-generated.

1. Keyframes: put fs01.png .. fs05.png (1280x704 or 16:9, generic reformer, no text or logos) in `technogym/kf/`. The owner approves each visually first.
0. Setup in a sandbox behind an HTTPS proxy (Claude Code cloud): `python3 -m pip install 'modal[api-proxy-support]==1.7.0'`, then provide MODAL_TOKEN_ID and MODAL_TOKEN_SECRET (profile azu-sozon) as environment variables or `modal token set`. Without the extra the client fails with "Could not connect to the Modal server".
2. Free local check: `python3 projects/b2b-studio/render/modal_first_stroke.py` (lists missing keyframes, no spend).
3. One-shot test: `modal run projects/b2b-studio/render/modal_first_stroke.py` (renders fs01 only). Look at the whole clip.
4. If good and the owner approves the scope: `--only fs02,fs03,fs04,fs05` (or `--only all`).
5. Pull and verify: `modal volume get bigdogma-ltx-cache outputs/first_stroke ./first_stroke_out`, compare sha256 with manifest.json,
   review each clip with the five-frame protocol, then `modal app list` to confirm the app stopped. Report actual credits from the dashboard.
Re-rolls need a new id (for example fs04_r2) in the jobs file; accepted clips are never overwritten.

## Previz (free, local)
`render/previz/` makes a generic camera previz of a shot (e.g. `node render.mjs fs04`) before any GPU render. See
docs/PREVIZ_AND_REVIEW_WORKFLOW_2026-12-21.md.
