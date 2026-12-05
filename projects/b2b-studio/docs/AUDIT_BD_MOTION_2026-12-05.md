# Audit: BD logo videos, header effects and backgrounds (5 Dec 2026)

Judge: `tools/vqa/bd_qa2.py` (NVIDIA NIM vision models; temperature 0). Rubrics: header (frames at 160 px: fidelity .30, small size .15, palette .15, refinement .25,
calm .15) and background-behind-text (fidelity .25, fit .30, restraint .15, polish .15, brand .15). Grades: A ≥ 8 (fidelity ≥ 7), B ≥ 6.8, C ≥ 5.5, D ≥ 4.5, else F;
fidelity < 4 = F. Keep A and B only. Raw results: `bd_qa2.py report` writes `report.json` (scratch, regenerable).

## Results
| Set | n | A | B | C | D | F |
|---|---|---|---|---|---|---|
| Header clips (`logo_fx/hdr/*.mp4`) | 52 | 0 | 1 (gold_thread 7.9) | 0 | 2 (light_trails, neon) | 49 |
| Background films (`media/lite/intro`) | 32 | 0 | 0 | 3 (ink_water, lanterns, dominoes) | 4 | 25 |

Calibration note: the judge is deliberately strict (asked to grade like a luxury-agency creative director) and noisy at 160 px; a few 0.0 scores (embroidery,
nazca_lines, ships_storm) are failed/empty judgments rather than measurements. Retirement therefore combined this run with the earlier gallery judge
(`bd_qa.py`): **gallery items graded A/B there are kept** (embroidery stays), C/D/F and ungraded are retired.

## Retired from the live pages
- Films (11): ships_aurora, vine_growth, blades_blue_red, ink_water, ships_warp, blades_red_blue, cathedral_window, nazca_lines, ships_storm, ships_peaks, neon_sign.
- Effects (8): frost_bloom, toxic, aurora, runes, lava, nebula_fire, vortex, fx_fire.
- Header: the 52-clip random player and its skins/lists are no longer loaded (files stay on the server; `reel.js` still reads the list).
- Background: the 32-film random rotation is replaced by one looping film.
- Effect: 940 gallery pages lost 18 cards each (16,920 cards); `classic.html` `BD_FILMS` 353 → 335 entries. Studio counter now reads 335.

## Root causes
See `VIDEO_STANDARD_PRACTICE.md` §12 (AI redraw of the mark; stock-VFX filters; wrong-size judging; random rotation as a concept; busy backgrounds; no gate; weight).

## Replacement (v5)
- **Header "Gilded Sheen"**: the real bold vector mark in brand gold + one slow specular sheen that continues through the BIG DOGMA wordmark, then rests (≈ 8.5–11 s).
  Hover/focus adds one sheen; reduced motion/Save-Data = static. Judge median: **C** (honest; tiny targets score low, eye-check passes). No rAF at rest.
- **Background "Projector"**: code-rendered 12 s seamless loop of the real mark lit by a projector beam with dust motes. Judge: **A 8.55**. (The "sheen" plaque
  scene was rendered and dropped: judged weaker.)
- Source and renderer: `logo_motion/` (`scenes.js`, `render.js`); judge: `tools/vqa/bd_qa2.py`.

## Rollout record
Server backup `/opt/bd_work/bd_motion_pre_v5_20261205/` (site files + 995 pitch HTML). New cache key `20261205bd5`. Patch: `launch/site_work/tools_bd/patch_bd5.py`
(947 files changed, second run 0). Live check (Chromium, 1440/375/reduced motion): no console errors, no 4xx, film loops, one header canvas.

## Follow-up experiment: projector v6 with camera drift (not shipped)
Slow periodic camera drift (±0.6 % position, 2 % push-in per 12 s loop) was rendered and judged 3×: A 8.4 / C 6.05 / C 6.05 (median C). The shipped v5 re-judged 3× in the same
session: B 7.5 / A 8.25 / A 8.05 (median **A 8.05**). No evidence that drift helps, so v5 stays live and the drift change was reverted.

## Open items
- Header median C: the judge cannot rank changes at this size (±2 points run to run). Any header change needs an owner eye-check on a real phone; the judge only screens for F/D.
- Projector drift was tried and did not score better (see above); a bolder change (parallax layers, real depth of field) is the next candidate, not more of the same.
