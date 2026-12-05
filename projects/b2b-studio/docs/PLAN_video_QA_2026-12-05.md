# Video QA of every deployed film (plan, 5 Dec 2026)

Owner request: analyse every video deployed on bigdogma.tech and on the company pitch pages frame by frame for AI slop and
defects, using the most capable NVIDIA NIM vision model with all the context it needs (title, description, keyframe and video
prompts). Remove slop films from the company pitch pages and add them to Slop Hunt. Where possible, cut a defective film so it
becomes usable again. Give every film a professional cinematographic critique and quality check.

## 1. What gets checked

`/opt/bd_work/vqa_inventory.json` holds the deployed videos, de-duplicated by content (hard links and identical files count once).

| | Count |
|---|---|
| Unique videos | **745** (6.4 GB) |
| Studio films on bigdogma.tech | 293 (9 of them also on pitch pages) |
| Company and sector films on pitch pages | 313 (16:9 and 9:16 are separate renders, so both are checked) |
| Hero, shot and how-to excerpts | 139 |

Slop Hunt originals (`films/hunt/`) are not deployed films. They are used only to calibrate the pipeline (§5).

## 2. Model choice

The NIM account was tested on 5 Dec with the same coffee clip, as 4 images and as a video:

| Model | Images | Video | Notes |
|---|---|---|---|
| **nvidia/nemotron-3.5-super-vl-120b-a12b** | yes | **yes** | Largest vision model on the account, reasons before answering; already the Slop Hunt referee. **Main model.** |
| nvidia/nemotron-3-nano-omni-30b-a3b-reasoning | yes | yes | Fast; caught the hard cut and the looping steam. **Second opinion.** |
| nvidia/cosmos-reason2-8b | – | – | Listed, but returns 404 (not enabled for our account) |
| moonshotai/kimi-k3.1-pro | overloaded | no | No video input |
| nvidia/ai-synthetic-video-detector | – | – | Detects *that* a video is AI, which all of ours are; useless here |

## 3. Context given to the model, per film

`vqa.py meta` builds `meta.json` with the following for each video:

- **Title, line or description, sector.**
  - Studio films: `catfilms/plan*/*.json` (`title_en`, `desc_en`), the Slop Hunt catalogue (`hunt_films.json`) and the page i18n.
  - Pitch films: the page's own `data-t` and caption.
- **Per-shot intent.**
  - The keyframe (image) prompt and the motion (video) prompt of that shot.
  - Sources: `catfilms/plan/<cat>.json` (+ `plan_regen` overrides), `showcase/films/<film>/keyframes/kf_prompts.json` + `jobs.json` (16:9 `_h` and 9:16 `_v` jobs separately), and the render bundles on the server for the round-2 films.
  - 465 of the 745 have prompts. The rest (older prospect films, excerpts) are judged from title and context.
- **Shot boundaries.** Our cut is 5 s LTX clips with 0.5 s crossfades (16:9) or 0.04 s (9:16), plus the end card. These are used when they match the duration; otherwise 5 s windows.
- **Technical facts.** Resolution, fps, bitrate, duration.

With the intent, the model can tell "a face appeared on the pot" from "a pot shaped like a face", and can flag shots that do not show what the prompt asked for.

## 4. Pipeline (`tools/vqa/vqa.py`, runs on the Mumbai host, resumable)

| Pass | What | Coverage |
|---|---|---|
| A tech | ffmpeg `signalstats` on **every frame** (320 px) | Freezes (≥ 12 identical frames), luma flicker spikes inside a shot, black frames |
| B shot | Every shot sent **as a video clip** (640 px) with film context and that shot's keyframe and motion prompts | Temporal defects that stills miss: morphing, identity drift, boiling textures, physics. Also realism and intent-match scores per shot. |
| C frames | **Every frame at 2 fps**, 6 consecutive frames per request (640 px), neighbours compared | Frame-level detail: hands, faces, text, product shape |
| D verify | Every severity ≥ 2 report: 3 full-size frames (1280 px) at t−0.25, t and t+0.25, judged again by **both** models with reasoning | Removes false positives |
| E critique | One mid frame per shot, plus all facts and confirmed defects | Cinematographer's critique (below) |

**Defect taxonomy:** anatomy, face, morph, object, physics, geometry, text, duplicate, product, texture, intent, other.

**Not defects:** motion blur, depth of field, grain, compression, lens flare, deliberate crossfades, grading or style, camera moves, slow motion, and timelapse that the prompt asks for.

**Severity:**
- 3: obvious on a phone, ruins credibility.
- 2: noticeable to an attentive viewer or on a big screen.
- 1: only when paused.

**A defect is confirmed** when the main model says real with confidence ≥ 0.6 **and** either the second model agrees or the confidence is ≥ 0.85.

**Critique** (pass E): scores 1–10 for composition, lighting, camera, colour, continuity, editing, subject clarity, storytelling, realism and premium feel. Also an overall score, a verdict (premium, good, needs_work or slop), strengths, weaknesses, concrete fixes, and the best and weakest shot.

## 5. Calibration before the full run

The pipeline first runs on 4 Slop Hunt originals with known defects from the answer key (`slop_key.json`): sector_wine (severity 3 at 12 s), cf_energy_1_commercial (severity 2 at 9 s), cf_landscaping_1_transform (severity 2 at 15 s) and cf_pharma_4_commercial (severity 3 at 17 s).

- **Recall:** the known defects must be found.
- **Precision:** the pipeline's extra findings are checked by eye.
- **Tuning:** thresholds and prompts are adjusted before the 745-video run.

## 6. Decisions per film (`vqa.py report`)

**Statuses:**
- **slop:** any confirmed severity 3, or confirmed severity 2 in ≥ 2 different shots, or critique overall ≤ 4 or verdict "slop".
- **minor:** confirmed defects that don't reach slop. The film stays; it is listed for the next regen round.
- **clean.**

**Trim plan ("can they be cut to be usable again?" Yes, often):**
- **When:** the defects sit in at most a quarter of the shots, not in shot 1 (the hook) and not in the end card.
- **How:** drop those shots and re-join their neighbours with the same crossfade. The music is re-cut on the new length with a fade.
- **Limit:** the film must stay ≥ 12 s and ≥ 60 % of its length. A 6-shot 25 s film loses 4.5 s per dropped shot.
- **Otherwise:** the film needs a regen (Vast/LTX pipeline as on 29 Nov) or is retired.

**Human gate (owner rule "premium, non-slop"):** every slop and trim decision is checked by eye on its evidence frames before anything changes on a live page. The model proposes; the studio decides.

## 7. Actions after review

1. **Backups:** every changed page and film is backed up first.
2. **Pitch pages:**
   - A slop film is removed from the company's films grid (16:9 and 9:16 card).
   - A trimmed version replaces it where one exists.
   - A page never ends up with no film: the best clean film of the same sector is added instead.
   - Pages already emailed keep their URL, so links in sent mail stay valid.
3. **"More from the studio" on pitch pages:** slop studio films are left out via `/opt/bd_work/vqa/exclude.json`, which `studio_catalog.py` reads.
4. **Slop Hunt:**
   - The original of each removed or trimmed film is kept as a hunt copy (`films/hunt/<id>.mp4`).
   - Its confirmed defects go into the answer key (`build_slop_key.py`), with severity → tier (3 = easy 1 %, 2 = medium 2 %, 1 = hard 3 %).
   - Pitch-only films get hunt ids `p_<name>`.
5. **Studio site:** slop films are replaced by the trimmed cut where there is one; otherwise they stay only in Slop Hunt.
6. **Cloudflare:** purge for changed files.

## 8. Cost and time

| Pass | Requests |
|---|---|
| B (shot) | ≈ 745 × 5 |
| C (frames) | ≈ 745 × 11 |
| D (verify) | ≈ 2 × the flagged defects |
| E (critique) | 745 |

That is about 15–17 k NIM requests: about 7 h at the 36 requests per minute we allow ourselves. It runs in the background with 4 workers, company-page films first, most-used first. NIM is free on this account, and nothing runs on a paid GPU.

## 9. Output

- `/opt/bd_work/vqa/report.json` (server; private).
- An HTML report for the owner: per film, the status, defect frames with times, the critique and the trim plan.
- A summary in `docs/` without private page tokens.
