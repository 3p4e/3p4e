# Gay porn videos — project branch

> Branch `project/gay-porn-videos`. Opened 2026-12-08 on director instruction.
> Everything here is grounded in `.a0proj/memory/autodream/memories/uncensored_model_routes.md`
> and the existing probe assets; nothing is claimed as working that was not measured.

## Purpose

Adult male/male video production: explicit keyframes first, then image-to-video.
Separate branch because the register, the model set and the gates differ from
the B2B/film work on `main`.

## Research update — 2026-12-10

See [REFERENCE_ANALYSIS_NON_EXPLICIT_20261210.md](REFERENCE_ANALYSIS_NON_EXPLICIT_20261210.md)
for the user-supplied reference's full-decode camera, lighting, motion, and
transition analysis, plus a three-shot non-explicit AZ/DD adaptation. The commit
contains no source video, source frames, explicit prompts, or explicit outputs.
No render or rental is authorized by that document.

## Research update — 2026-12-09

See [RESEARCH_LTX25_AND_PAID_ROUTES.md](RESEARCH_LTX25_AND_PAID_ROUTES.md).

**LTX-2.5 is no longer a candidate for this project's explicit-video route.**
Its Community License incorporates an Acceptable Use Policy that expressly
prohibits sexually explicit content, including sex acts and fetish content, and
applies to outputs and on-premises use. Self-hosting does not change that.

The replacement research candidate is **Wan 2.2 I2V on owned or expressly
cleared infrastructure**. No hosted route is currently cleared for commercial
explicit production:

- RunPod's terms prohibit pornography/graphic adult content.
- Vast.ai's “obscene” content clause needs written clarification for the intended use.
- Venice's Wan 2.2 Enhanced docs say “Uncensored,” but its ToS has personal,
  non-commercial and User Content restrictions that require written clarification.

No paid generation or model download has been authorized by this research.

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
   models, and the frame visually checked.
3. **Hands.** Mangled hand = plate defect, not a prompt-clause problem (anti-slop rule 14).
4. **Rights/provenance.** The real-photo-derived DD reference is held out of explicit tests
   until consent, releases and publication rights are documented. Initial motion tests use
   fully synthetic adult characters.
5. **Route permission.** No commercial explicit hosted route is verified; obtain written
   provider clearance or use owned infrastructure.
6. **No video pass exists.** Wan 2.2 I2V is the research candidate, gated on 1–5.
7. **Venue terms unconfirmed** for publication (adult content, age verification, likeness).
8. **Disk headroom.** No large model download or media pull while root is nearly full;
   restore at least 20GB free and use an external/model volume.

## Identity rules that apply here

- All depicted subjects must be unambiguously adults.
- No real, identifiable person's explicit likeness without explicit documented consent
  and the required releases. Fully synthetic adults are the initial test route.
- The **partner is deliberately AI-generated** (director call, 2026-12-08): acceptable
  because he is a new character with no real-person claim, not a substituted real identity.
  State this in the provenance whenever his frames ship.
- **DD is the feminised persona** and the existing card is real-photo-derived. Keep it
  out of explicit tests until the rights gate is satisfied. If a cleared reference is
  later used, SFace is run against the DD centroid, not the raw face.

## Route under test

`fully synthetic adult references → approved explicit keyframe → Wan 2.2 I2V on cleared infrastructure`.

Start with Wan2.2-TI2V-5B for the operational smoke; consider Wan2.2-I2V-A14B
only if the basic pipeline passes but quality does not. Model capability is not
yet proven for this project, and no explicit-output success is claimed.

## Gates before any video

- All subjects clearly adult; consent/provenance and provider permission documented
- Photoreal, not painterly — compare against the ~37 studio baseline
- Exactly the intended number of subjects; visual count on the strip
- Hands and anatomy checked at full resolution, not thumbnail
- If a cleared DD reference is used: face ≥200 px and SFace ≥0.50 vs the DD centroid
- Root disk headroom restored; model/output storage placed off the nearly full root volume

## Gates after each video

- Valid codec/dimensions/fps/duration; successful decode and ffprobe
- Start-frame correlation ≥0.90; consecutive-frame correlation >0.8; mean motion >0.6
- Five-frame contact strip plus full-resolution beginning/middle/end review
- Subject count, identity, anatomy, scene and intended motion hold through the clip
- Record cost per accepted clip, including setup, failed takes, retrieval and storage

## Latest verified milestone (2026-12-12)

- `projects/gay-porn-videos/LESSONS_LEARNED_720P_IDENTITY_PIPELINE_20261212.md` — **full arc retrospective (2026-12-08 → 2026-12-12)**: every failed route and its measured cause, the verified solo-LoRA unified-plate recipe, identity/video/infrastructure gates, Vast.ai lifecycle rules, spend close-out, and open next actions.
- `projects/gay-porn-videos/LORA_UNIFIED_PLATE_PIPELINE_20261212.md` — **720p two-man identity lock PASSED** (DD 85/85 frames ≥0.557, AZ 85/85 frames ≥0.560; 0 frozen/black frames; zero skeleton lines or wall seam). Reusable scripts: `tools/vast/build_ddaz_unified_plate.py` + `tools/vast/run_ddaz_vace_720p.py`.

## Modal JuggernautXL v3 milestone (2026-12-13)

- `projects/gay-porn-videos/MODAL_SDXL_HANDOVER.md` — **agent handover** for the Modal `azu-sozon` SDXL + kohya LoRA route (cached L40S image `im-kwyiPNLRMvikp5qaGIb7v9`, volume `vast-ddaz-assets`, self-contained job rule, gates, and cleanup).
- `projects/gay-porn-videos/JUGGERNAUT_V3_MODAL_PIPELINE_20261213.md` — **proportional-head fix + v3 LoRAs on Modal L40S**: native unblended JuggernautXL v6 plates (no oversized heads, no seams, clean-shaven bald AZ), `dd_ohwx_v3` / `az_ohwx_v3` (800 steps each, SHA-256 verified), 4 clean `DDp`/`AZp` cards, and native verification (`DD` three-quarter 0.6370).
- `projects/gay-porn-videos/PROVISIONAL_GEN_KEYFRAMES_AND_V2_LORA_20261213.md` — earlier LUSTIFY v2 provisional keyframes + v2 LoRAs (Vast box `65529577`, $0.4525, destroyed). Superseded by JuggernautXL v3 on Modal.
- `projects/gay-porn-videos/modal_jobs.json` — known-good 4-shot native v3 verification job; run via `/opt/venv/bin/modal run tools/modal/modal_ddaz_v3_verify.py` **only with explicit owner approval**.

## Canonical paths

- `projects/gay-porn-videos/REFERENCE_ANALYSIS_NON_EXPLICIT_20261210.md` — full-decode reference analysis and non-explicit shot plan
- `projects/gay-porn-videos/RESEARCH_LTX25_AND_PAID_ROUTES.md` — sourced route decision
- `media/gay_porn_test/` — probes, un-ignored on this branch
- `media/gay_porn_test/hosted/` — hosted-route keyframes
- `tools/gate_proof.py` — SFace identity gate for rights-cleared references
- `tools/analyze_clip.py` — spec/motion/luma/strip once video exists
