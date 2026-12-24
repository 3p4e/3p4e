# Previz and review workflow (adopted 21 Dec 2026)

Source ideas: two YouTube tutorials the owner shared (a Claude Code video-editing workflow, and a "3D previz then
video model" workflow). We keep what fits our AI films (LTX 2.5 or WAN 2.2 on rented GPUs, music only) and replace
anything paid or product-specific. Owner decision: use LTX 2.5 / WAN 2.2 instead of Seedance; no Higgsfield.

## Adopted
1. **Free local camera previz before GPU time.** `render/previz/` renders a generic low-poly three.js scene with the planned
   camera path (Playwright + ffmpeg, no GPU, no paid call). Output: mp4 + contact sheet. Use it for shots where camera
   motion is the point (First Stroke shot 4 glide). Frames can serve as composition guides or start keyframes; they are
   generic blocks, never presented as the product.
   Run: `cd render/previz && npm i && node render.mjs fs04` (set PLAYWRIGHT_PATH if playwright is not a local dependency).
   New shot = new `shots/<id>.json` (frames, rail, carriage, camera, light).
2. **Approve cheap stills/previz before expensive renders.** Already our keyframe rule; previz is added in front of it.
3. **One clip per beat/shot, re-render only the changed one.** Already how `modal_first_stroke.py` and `splice_shots.py` work.
4. **Independent verifier.** A fresh subagent that did not build the clip checks contact sheets (carriage position,
   broken or blown-out frames, continuity) before the owner sees them. Use a small model; read-only.
5. **Per-second review notes.** Owner (or reviewer) notes use video-editing terms (dolly, tracking shot, rack focus, cut,
   crossfade) with a timestamp; the fix log keeps WHERE / PROBLEM / CHANGE / KEEP per shot.
6. **Hardware-aware rendering.** Before any render, check the GPU/VRAM and pick settings; never default to CPU.
7. **Templates.** A film style that was approved becomes a saved template (job file + prompt skeleton), upgraded after each film.

## Cineabox / CineBox: adopted and installed (21 Dec, owner request)
The tutorial's tool is CineBox (github.com/zubair-trabzada/CineBox, MIT). Code reviewed (local C++17 renderer, ffmpeg pipe, no network,
whitelisted output paths), vendored at pinned commit bb80db7 in `tools/cinebox/`, built, upstream smoke tests pass, and a studio film
`films/first_stroke/` (fs01..fs05 of the Technogym concept) renders. Skill: `.claude/skills/cinebox-previz/SKILL.md` (auto-use in CLAUDE.md).
Two previz tools now: CineBox (fast, simple blocks, shot-table workflow) and render/previz (three.js, detailed models and shadows).

## Options (not adopted now, kept for later)
- HyperFrames (HeyGen, HTML to video) for animated end cards and the AI label; the connector exists but its panel flow needs the owner present.
- Earshot-style free sound library plus a sound-curation player: only if we ever add sound effects (films are music only).
- Rough-cut tools (dead air, filler words, lip-sync, clap test): only for talking-head footage, which we do not make.
- faster-whisper transcripts: only for the caption teasers (`captions` skill).
- Seedance 2.6 and the Higgsfield MCP: excluded by the owner (paid credits, promo-code plan).
- Recolor/hook variants of one film for A/B tests: possible for social teasers; needs owner approval per post.
- WAN 2.2 as a second video model for shots LTX handles poorly (camera-guided motion); test on one shot after the LTX one-shot.

## Guardrails
Standing rules win: no outbound mail or spend without owner approval, positive prompt wording, films premium and non-slop.

## Test results (21 Dec 2026)
- **fs04 (First Stroke glide):** 121 frames, 1280x704 in about a minute, CPU only. A fresh reviewer flagged a hard slowdown at the
  end of the glide; fixed with a constant-speed `glide` ease. (Its "black frame" was only the empty 12th cell of the contact sheet.)
- **portal (second tutorial's own example):** 30 s, 10 shots, 720 frames at 960x528 in about 80 s, CPU only. First pass had a rock
  blocking shots 3 and 4 and the camera inside the vehicle in shot 5; fixed, re-rendered, contact sheet checked. Shots 7 and 8
  still clip through the portal ring (acceptable for previz). Stage two was prepared but NOT run: start frames
  `out/portal/kf/p01..p10.png` and `render/previz/portal_ltx_jobs_DRAFT.json` for LTX 2.5 / WAN 2.2. The previz stills are flat low-poly,
  so they must be restyled to photoreal keyframes (image model on a GPU box) and owner-approved before any render. No GPU spend yet.
- Not tested: whether LTX/WAN follows the previz motion better than text alone. That needs one paid one-shot (owner approval).

Update 22 Dec: see VIDEO_PIPELINE_REVIEW_2026-12-22.md for the sanity check, the corrected role of each tool, the v2 workflow and the A/B test plan.
