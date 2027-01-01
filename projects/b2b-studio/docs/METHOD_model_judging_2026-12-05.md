# How we judge keyframes and videos per AI model (5 Dec 2026)

Owner: "Think of a method and criterion on how to judge the kfs and videos generated per image and video ai model using the APIs we
have at disposal. Check if NVIDIA NIM can provide good AI choice, or Google, or Kimi."

## 1. What the judge APIs can do today (tested 5 Dec)

| Judge | Images | Video | Status on our keys | Pilot result |
|---|---|---|---|---|
| NVIDIA NIM `nvidia/nemotron-3.5-super-vl-120b-a12b` | yes | yes (mp4) | works, about 4 s per call | Caught both known hard defects in every run (EV badge, person on the yacht). Its ranking agreed with the eye review on the EV shot (tau about +0.9) and was mixed on yacht and perfume. On perfume it ranked HiDream last because HiDream added a window and room to a prompt that asked for a plain pink background: a correct adherence call that the eye review had missed. |
| NVIDIA NIM `nvidia/nemotron-3-nano-omni-30b-a3b-reasoning` | yes | yes (+ audio) | works, about 1 s per call | Caught both hard defects every time; rankings weaker and less stable between shuffled runs (tau about +0.1). |
| NVIDIA NIM `moonshotai/kimi-k3.1-pro` (Kimi through our NVIDIA key) | yes | not tested | listed; overloaded (503) during the pilot | Pilot run still retrying; see the log `tools/bake/judge_kimi.log` once it finishes. |
| NVIDIA NIM `nvidia/cosmos-reason2-8b`, `google/gemma-3-12b-it` | — | — | listed but "function not found" for our account (404) | not usable |
| Google Gemini (`GEMINI_API_KEY`) | yes | yes (strong video understanding) | "Permission denied on the service": the Generative Language API is not enabled for that key's project | Needs the owner to enable the API on the key's Google Cloud project, or to name the key meant for this. |
| Moonshot direct (`MOONSHOT_API_KEY`) | yes | — | "Incorrect API key" | Not needed: Kimi is reachable through NIM. |

**Conclusion:** use NIM now. Nemotron-3.5 Super VL is the main judge and Nano Omni the second opinion; add Kimi K3.1 when it is not
overloaded. Add Gemini as an independent third family once a working key is enabled. Judges from different families disagree in
different ways, which is the point of a panel.

## 2. The method

### 2.1 Keyframes (per shot, all candidate models together)
1. **Blind, shuffled, twice.** The candidates are shown as letters A–E in random order, with the shot's prompt. Every judge runs each
   shot **twice with a different order**. Position bias is real (the pilot rankings moved between orders), so the two runs are averaged.
2. **Hard gate first** (pass or fail; a single fail means the keyframe is not used, whatever its beauty):
   - every explicit prompt requirement is met: object, count, view and time of day, plus the exclusions (no people, no logo, badge or
     lettering, no text);
   - no visible AI defect: melted, duplicated or missing parts, garbled text, wrong anatomy, cartoon look in a photoreal brief;
   - a defect counts if **any** judge reports it **in either run**. This is deliberately strict: 8/8 detections in the pilot.
3. **Score** (1–10, averaged over judges and runs). Weights: adherence 0.25, realism 0.25, craft (composition, light, colour) 0.2,
   animatability 0.15, premium feel 0.15. Animatability means a clear subject, stable shapes, room for the planned camera move, and no
   fine repeated detail that morphs.
4. **Objective checks** (free, local): resolution and aspect ratio, sharpness (Laplacian variance), exposure and clipping, and an
   OCR pass (any detected text means a fail when the prompt excludes text).
5. **Decision:** among the keyframes that pass the gate, the highest score goes to the video stage. If the top two are within 0.5, a
   person picks; the eye decides taste, the machines decide rules.

### 2.2 Videos (per shot, same keyframe, different video models or settings)
1. **Hard gate**, from the existing `tools/vqa` pipeline (it already reviews all 749 live films). Two passes: frames at 2 fps (6 per
   request) with timestamps, plus clips of each shot core sent as video. Fail on:
   - morphing or identity change of the subject: a car becoming another car, a bottle changing shape;
   - objects appearing or disappearing, physics errors, flicker, faces in objects, text.

   Every defect needs a time stamp, and a confirmed defect needs both models.
2. **Motion adherence:** the requested camera move (arc, push, tracking, drone rise) happens, measured two ways:
   - optical flow (OpenCV Farneback): the direction of the global flow and its amount;
   - the VLM is asked "does the camera do X".

   The pilot's perfume clip was nearly static although an arc was asked for; flow catches that in a second.
3. **Temporal consistency (objective):**
   - the similarity of the subject between the first and last frames (crop by the judge's bounding box; SSIM or embedding distance);
   - frame-to-frame luminance flicker;
   - sharpness over time (detail must not wash out).
4. **Score** (1–10): temporal consistency 0.3, motion adherence 0.2, realism and physics 0.2, craft 0.15, premium 0.15.
5. **Cost line:** minutes per clip and dollars per clip next to the score. A setting must earn its time: pick the cheapest setting whose
   score is within 0.3 of the best and that has no hard fail.

### 2.3 Calibration (so we trust the numbers)
- Keep a **gold set** of about 30 keyframes and 30 clips with known verdicts: the owner's and our eye calls, plus the defects found
  in past reviews.
- Re-run the judges on the gold set whenever a judge model or the prompt changes. The target is at least 90 % recall on hard defects
  and a positive rank agreement. The pilot gave 100 % recall, and a rank agreement that was positive only for Super VL.
- The rank correlation (Kendall tau) and the defect recall are logged per judge, and a judge that falls below target is dropped.

## 3. Why not trust one judge's ranking alone
The pilot showed it:
- defect detection is reliable;
- taste is not;
- a single judge reorders candidates when only the order changes.

So the judges **gate and score**, the panel **averages**, and a person **decides the close calls**. This is the same rule as the
existing film review ("send only what passes").

## 4. Files
- `tools/bake/judge_kf.py`: the blind keyframe judge (shuffled twice per judge, hard-defect check, Kendall tau against the gold).
- `tools/vqa/`: the video defect pipeline (frames and clips, two models, confirmed defects, grades A–F).
- Next to build: `judge_vid.py` (the video comparison above, with optical-flow motion and the consistency metrics), reusing `vqa.py`'s
  NIM client.

## 5. Result of the speed test (LTX-2.5 dev bf16, EV shot, same HiDream keyframe, RTX PRO 6000 96 GB)
| Setting | Time per 5 s clip | Look |
|---|---|---|
| A 1920x1088, 30 steps | 6.6 min | best, crisp and stable |
| B 1920x1088, 20 steps | 4.5 min | **rejected**: heavy smear and ghosting on the moving car |
| C 1536x864, 30 steps | 3.6 min | very close to A; **default for production** |
| D 1280x704, 30 steps + SeedVR2 7B to 1080p | 2.8 + 2.7 = 5.5 min | crisp, but no faster than A |
| (reference) Kandinsky 6.0 Pro, 1280x720 | 30 min | good, too slow |
| (reference) SeedVR2 7B to 1440p after A | +4.6-5.2 min | visibly crisper detail; for hero and web masters |

Rule:
- Never drop below 30 steps.
- Use C for every shot.
- Size note (25 Dec): 1536x864 is valid for one-stage renders only. Two-stage and Layout-To-Render need multiples of 64: use 1536x896 (speed and look not tested) or 1280x704.
- Use A, optionally with SeedVR2, for hero shots and client deliveries.
- Note (1 Jan 2027): "use C for every shot" was written for this test of the full model. The standard (section 1) now states which version is the default: distilled for bulk, tests and guided shots; the full model for hero shots and for creatures or people in motion. `judge_vid.py` and the gold set of section 2.3 are still not in the repository.

All test assets are on Mumbai /opt/bd_masters/bakeoff_20261205/: 27 keyframes, 14 clips and the logs. Both boxes are destroyed;
Vast credit is $5.11.
