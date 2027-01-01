# Higgsfield video analysis as a second QA pass (analysis, 24 Dec 2026)

Owner request: analyse the Higgsfield analysis tool and its method, then adopt it. Status: method documented and **piloted on 24 Dec 2026** (result at the end of this file; this line was corrected on 1 Jan 2027, it still said "not yet piloted"). A paid call needs the owner's OK; no estimate tool exists for it.

## What the tool offers (from the tool definitions, not yet tested)
| Call | Input | Output | Notes |
|---|---|---|---|
| `video_analysis_create` | an uploaded MP4 (`video_input_id`, via media_upload + PUT + media_confirm) **or** a public `youtube_url`; optional `prompt`; `mode` | job id, status queued | costs credits per analysis; 3-5 min |
| `video_analysis_status` | job id | `scenes` (storyboard) or `analysis` (text answer) | poll every 30-60 s |
| `video_analysis_jobs` | page size, cursor | list of earlier analyses | currently empty for this workspace |

Modes: `glance` (default, summaries and simple questions), `deep` (detailed timeline of shots, edits, dialogue, music), `precision` (targeted motion, continuity and artifact checks; **uploaded MP4 only, up to 200 MiB**, always returns text).
Stated limit: the longer the video, the less accurate the scene-by-scene result, so short clips are best.
Account today: Plus plan, 485.49 credits, no analyses run yet.

## Why it fits us
Our own QA so far = contact sheets at 1-1.5 fps read by eye, plus the Dec NIM vision audit. That missed slop (the 9:16 pouring film passed). `precision` mode is built for motion/continuity/artifact questions, which is exactly slop: floating objects, spawning objects, bad hands, morphing, liquid physics. It is a **second opinion**, not a replacement for our eyes.

## Method to adopt
1. **Cut per shot.** Films are 5 s shots with 0.5 s crossfades (see `catfilms/cut.py`: shot k starts at k*(5-X)). Cut each shot to its own MP4 with ffmpeg (about 5 s, 540p or 720p, small files). One analysis per shot keeps accuracy high and cost predictable. Skip the outro card.
2. **Upload only what is allowed.** NEVER upload MiniMax H3 material (licence: stays on Mumbai, no clouds). Never upload client private data or faces from private shoots. Our AI films for the site/YouTube are public already.
3. **Ask a fixed question** (mode `precision`), positive wording:
   "Check this 5 s AI-generated clip for visual defects. For each, give the second, what is wrong and severity 1-3 (1 subtle, 2 clear, 3 obvious): hands and fingers, faces, objects that float, appear, vanish or change shape, liquids and pouring, glass and bottles, text and logos, limbs and body proportions, physics, flicker. If it is clean say CLEAN."
4. **Parse** the text into `{film, shot, second, severity, note}` and merge with our own frame-sheet findings; keep both sources in one table.
5. **Human gate.** Severity 2-3 from either source = candidate defect. The owner (or the frame review) confirms before a film is pulled or re-rendered. Never auto-remove.
6. **Feed the existing pipeline:** confirmed defects go to `catfilms/regen_plan*.py` (shot regeneration) or to the trim/hide tools (`launch/site_work/hide_films.py`), and into the Slop Hunt answer key as before.
7. **Log** every analysis id and the credits spent in `docs/` or the scratchpad; check `video_analysis_jobs` for the history.

## Pilot (needs owner approval: it spends credits)
Run `precision` on the 5 shots of one known-bad film (the pouring film, cf_wine_1, shot 1-4 clips) and on the cellar shot of cf_wine_4 (4.7-8.7 s, floating bottle) plus one clean shot as a control. Success = it flags the defects we found by eye and stays quiet on the control. Report credits per call. If it works, extend to the 40 branded films and new renders before delivery.

## Open questions
- Credits per analysis (unknown until the first call; balance 485.49 now).
- Whether YouTube links work in precision mode (the doc says no: MP4 upload only).
- Whether results are stable enough to rank severity (check on the pilot).

## Pilot result (24 Dec 2026, run with the owner's approval)
Setup: 5 clips cut with ffmpeg in the cloud container (no audio, 540-720p, 4.5-5 s, public winery films only), uploaded with `media_upload` + PUT + `media_confirm`, analysed with `mode=precision` and the fixed defect question above. Each finished in about 10 s.

Cost: the ledger shows about **1 credit per analysis** (1.11, 0.96, 1.01, 1.20, 1.21 = 5.49 credits for five). The balance briefly dropped by 15 after the first call and came back (a hold, not a charge): trust `transactions`, not `balance`, for cost.

| Clip | What we know (our review) | Tool said | Verdict |
|---|---|---|---|
| p1 pouring film 0-5 s | known slop (owner flagged) | 4 defects: wine passes through the glass, bead-like strands, rope-like splashes, merging blobs (sev 2,2,3,3) | caught |
| p2 pouring film 5-10 s | looked fine to us | CLEAN | agrees |
| p3 cellar bottle, cf_wine_4 4.5-9 s | bottle rises with no visible hand (our sev 2) | CLEAN | **missed** |
| p4 pour into glass, cf_wine_4 9-13.5 s | beaded ring at the rim, odd level (our concern) | level barely changes while pouring (sev 2); fingers fused at 4.3-4.5 s (sev 1, likely the crossfade) | caught (plus one probable false positive) |
| p5 control, cf_wine_3 0-4.5 s | clean | CLEAN | agrees |

Reading: strong on liquids/physics, blind to "who is holding the object" reasoning (missing hand). It recognises crossfades. Treat as a cheap, fast second pass that raises candidates; a CLEAN does not clear a shot.

Adopted procedure: every new render and every film headed for a pitch or the site gets (1) our frame-sheet review and (2) per-shot `precision` analysis (about 1 credit per shot); a defect from either source goes to the owner for a decision; nothing is removed or re-rendered automatically. Standing exclusions: H3 files and any private/client material never leave our servers.
