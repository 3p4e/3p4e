# Belgium candidate-production handoff

**Date:** 2026-12-10; final production close-out 2026-12-12  
**Status:** 19 concept films deployed to the studio showcase; owner whole-film acceptance remains false and all outreach gates remain closed.

## Outcome

The active Belgian batch remains 19 companies; Autopolis, Ginion Group and Eli remain HOLD. The owner-review package now contains **99 selected assets across two separate tracks**:

- **80 exact-reference candidates:** 14 P1 candidates after five replacements, plus 66 generated expanded-batch candidates across the other 16 companies.
- **19 original generic reusable concepts:** one per active company, generated without branded reference inputs and explicitly not representative of the linked prospect’s actual product, property, venue, attraction or event.

The audit register separately covers **81 exact-reference shot plans**: 14 P1 shots and 67 expanded records. Ethias shot 1 is the single blocked record and has no candidate file.

All dossiers remain in their existing approval states. The additional 16 remain `research_done`; the P1 companies remain `kf_in_progress`. Nothing has been self-marked `brief_approved` or `kf_approved`. No custom Belgian videos have been rendered.

## Audit and corrected prompt architecture

The complete per-shot audit is:

- `/mnt/agents/output/belgium-batch/Belgium-cinematography-audit.md`
- `/mnt/agents/output/belgium-batch/Belgium-cinematography-audit.json`

It contains all 14 P1 shots, all 67 expanded records including blocked Ethias shot 1, five selected replacements, 19 generic alternatives, company-level primary cuts, durations, editorial logic, residual risks and validation results.

Systemic corrections:

- Every supported motion prompt is now a five-second continuation from the exact start keyframe.
- Editorial cuts, holds and end-card transitions are stored separately in `transition_note`; none is an instruction to morph into another scene.
- Fixed-camera language explicitly excludes pan, tilt, zoom, push, pull and orbit. Moving shots permit only one very small push, pull, lateral drift/slide or arc no greater than five degrees.
- Every required person, hand, interface, object, reflection and spatial feature must already exist in the start frame.
- Morphing, relabelling, new objects, identity changes, new text and generated scene transitions are prohibited.
- Repetitive or seasonally inconsistent shots are alternate-only rather than padded into the primary films.
- Exact-reference and generic tracks remain non-interchangeable.

## Five selected P1 replacements

| Company | Shot | Selected replacement | Correction |
|---|---:|---|---|
| Cowboy | 1 | `shot_01_audit_v4.png` | Static, physically supported bicycle beside a canal; no rider or unsupported balancing. |
| Cowboy | 3 | `shot_03_audit_v2.png` | Official cockpit/interface source; only background bokeh implies travel. |
| BAUNAT | 3 | `shot_03_audit_v3.png` | Full-ring neutral macro; skyline and double exposure removed. |
| Ethnicraft | 3 | `shot_03_audit_v4.png` | Four doors, four recessed handles and unchanged open right-hand door. |
| Ethnicraft | 5 | `shot_05_audit_v2.png` | Exact Bok table alone; no chairs, candle, vase or extra furniture. |

The Bok replacement initially failed with HTTP 400 because the reference download failed. One evidence-based recovery used a fresh public upload of the existing local official reference and completed successfully. Launch, recovery and final selection details are recorded in `/mnt/agents/output/belgium-p1/jobs/audit_replacement_jobs.json`.

P1 selection register: `/mnt/agents/output/belgium-p1/owner-review/manifest.json`. Superseded attempts remain preserved.

## Company review register

| Company | Exact candidates | Primary shots | Alternate / blocked | Generic concept | Owner-review sheet |
|---|---:|---|---|---|---|
| Cowboy | 5 | 1–5 | None | `city-bicycle-dawn` | `/mnt/agents/output/belgium-p1/owner-review/BE-consumer-cowboy/contact_sheet.jpg` |
| BAUNAT | 4 | 1–4 | None | `solitaire-neutral-macro` | `/mnt/agents/output/belgium-p1/owner-review/BE-jewellery-baunat/contact_sheet.jpg` |
| Ethnicraft | 5 | 1–5 | None | `solid-oak-dining-light` | `/mnt/agents/output/belgium-p1/owner-review/BE-furniture-ethnicraft/contact_sheet.jpg` |
| Home Invest Belgium | 5 | 1–5 | None | `unfurnished-apartment-morning` | `owner-review/BE-real_estate-home-invest/contact-sheet.jpg` |
| Xior Student Housing | 3 | 1–3 | None | `student-studio-daylight` | `owner-review/BE-real_estate-xior/contact-sheet.jpg` |
| CÎME | 4 | 1–4 | None | `blank-skincare-ritual` | `owner-review/BE-consumer-cime/contact-sheet.jpg` |
| RainPharma | 4 | 1–4 | None | `unbranded-drink-preparation` | `owner-review/BE-consumer-rainpharma/contact-sheet.jpg` |
| Filliers Distillery | 4 | 1, 2, 3 | Alternate 4 | `copper-distillery-light` | `owner-review/BE-food_drink-filliers/contact-sheet.jpg` |
| Renson | 5 | 1, 2, 3, 5 | Alternate 4 | `minimal-terrace-shade` | `owner-review/BE-consumer-renson/contact-sheet.jpg` |
| Extremis | 5 | 1, 2, 3, 5 | Alternate 4 | `garden-table-golden-hour` | `owner-review/BE-furniture-extremis/contact-sheet.jpg` |
| Martin’s Hotels | 5 | 1–5 | None | `boutique-breakfast-table` | `owner-review/BE-hotels-martins/contact-sheet.jpg` |
| Plopsa Group | 4 | 1, 2, 4 | Alternate 3 | `immersive-cinema-original` | `owner-review/BE-leisure-plopsa/contact-sheet.jpg` |
| Ethias | 2 | 2, 3 | Blocked 1 | `everyday-safety-still-life` | `owner-review/BE-insurance-ethias/contact-sheet.jpg` |
| Duvel Moortgat | 4 | 1–4 | None | `unbranded-beer-foam` | `owner-review/BE-food_drink-duvel-moortgat/contact-sheet.jpg` |
| My Sherpa | 4 | 1–4 | None | `quiet-tutoring-table` | `owner-review/BE-education-my-sherpa/contact-sheet.jpg` |
| Neuhaus | 4 | 1, 2, 3 | Alternate 4 | `plain-praline-box` | `owner-review/BE-food_drink-neuhaus/contact-sheet.jpg` |
| La Butte aux Bois | 4 | 1, 2, 4 | Alternate 3 | `seasonal-plate-macro` | `owner-review/BE-hotels-la-butte-aux-bois/contact-sheet.jpg` |
| Thermae Palace Hotel | 5 | 1–5 | None | `seaside-spa-terrace` | `owner-review/BE-hotels-thermae-palace/contact-sheet.jpg` |
| DVV | 4 | 2, 3, 4 | Alternate 1 | `roadside-warning-scene` | `owner-review/BE-insurance-dvv/contact-sheet.jpg` |

Relative expanded-batch paths above are under `/mnt/agents/output/belgium-batch/`. The absolute-path master register is `owner-review-manifest.json`. Each company manifest records the official reference, source hash, generated-image hash, dimensions, corrected image prompt, video prompt, separate editorial transition, primary-cut state, generic concept, showcase path and local render-relay path.

## Reference and identity corrections

- Home Invest uses exact City Dox press and gallery imagery, including real unfurnished interiors. Other properties remain support-only and are not represented as City Dox.
- Xior uses only the Brinktoren interior on page 6 left of the official Q3 2026 presentation. Trasenster page 6 right is excluded. Low-resolution shots 1 and 3 use fixed cameras.
- CÎME, RainPharma and Filliers use direct official product originals. Existing labels are preserved; no new weight, dosage, efficacy, ingredient-performance or product claims are introduced.
- Filliers is a bottle-and-distillery concept, not an invented event market. Shot 4 is alternate-only because it is a near-duplicate distillery crop.
- Martin’s uses the exact lake/property, restaurant-table and official food imagery. Shot 4 permits no new cutting, lifting or eating action.
- Plopsa preserves official rendered-art and architectural-render styles. Shot 3 is alternate-only; shot 4 is a fixed-camera Plaza hold. Preview access and general opening remain distinct.
- My Sherpa shot 4 now matches its actual no-hands start frame and prohibits adding people, hands, writing or objects.
- CÎME shot 3 permits only a minimal secure-hold adjustment by existing hands; no tube rotation, squeezing or label movement.
- Neuhaus shot 4, La Butte aux Bois shot 3, Renson shot 4 and Extremis shot 4 are alternate-only to avoid repetition.
- DVV shot 1 is alternate-only because snowy woodland conflicts with the sunny roadside primary sequence.
- Ethias remains a two-shot official-reference concept. Shot 1 was rejected with HTTP 403 and was not retried or bypassed. The generic insurance still life is not an Ethias award or event depiction.

The global official-reference register contains 50 records in `reference-manifest.json`. Current per-company copies are in `prospects/_production/<prospect-id>/reference-manifest.json`.

## Reusable generic library

Canonical library and policy:

- `/mnt/agents/output/reusable-concept-library/Reusable-concept-library.md`
- `/mnt/agents/output/reusable-concept-library/manifest.json`
- Review sheets: `review-sheet-1.jpg` through `review-sheet-4.jpg` in the same directory.

All 19 assets measure 1536×864 and were visually reviewed by the agent at contact-sheet scale. No visible branding, packaging copy, protected characters or real-property identifiers were found. OCR produced only texture-like gibberish and was treated as auxiliary evidence, not proof of rights clearance.

Each asset carries `generic_concept_not_actual_company_product_property_or_event`. Reuse requires fresh visual, rights and sector review. Generic concepts must never be represented as the prospect’s actual offering or silently substituted into an exact-reference product film.

## QC and close-out validation

**Validation passed.**

- 14 P1 exact + 66 expanded exact + 19 generic = **99 selected review assets**.
- 67 expanded job records include one blocked Ethias record with no existing candidate.
- 19 production packs checked: zero embedded `Held ending:` transitions and zero contradictory lock-off patterns.
- 335 file instances validated across canonical, owner-review, showcase and relay copies; all selected images measure 1536×864 and match manifest hashes and byte counts.
- 98 pre-audit JSON files parsed successfully; `batch_data.py` compiles.
- Generic showcase and relay paths were corrected to company-specific folders, and five corrected P1 replacements were synchronised to the normalised showcase filenames. No asset was deleted.
- Every expanded job remains `render_eligible: false` and `owner_review_only_not_kf_approved`.

The obsolete `build_packs.py` prompt-building logic must not be rerun over the corrected packs. Durable sources of truth are the corrected supported-batch JSON, production packs, owner-review manifests, audit register and reusable-library manifest.

## Next gate

Review the candidate sheets and identify accepted companies/shots or required revisions. Plan acceptance and agent visual review are not `kf_approved`. Only after representative owner visual acceptance should corresponding video jobs be finalised and a new best-value Vast.ai instance be searched and rented.

No Vast market search or rental has occurred. Instance `64783887` remains excluded. Completed renders must be continuously drained; a new render box must not be destroyed immediately after rendering. Technical and visual video QC remain separate.

No email has been sent, no page deployed, no film published, no branch merged, and no prospect marked `pitch_sent`. Rights, sector legal, CBSO/official-financial, registry/current-trigger, native-language and outreach-machine duplicate-check gates remain open.

## Handoff addendum: owner keyframe approval — 2026-12-11
<!-- OWNER-KF-APPROVAL-2026-12-11 -->
The owner stated: **“Key frames approved.”** This supersedes earlier owner-pending labels for the selected exact-reference assets and the separately labelled generic concepts. Ethias shot 1 remains blocked with no candidate. Alternate-only shots remain outside the primary cut. Concrete render jobs are being finalised; no video had started at the time of this approval record. Generic reuse still requires visual, rights and sector review and is never a silent substitute for an exact-reference product. Outreach, deployment, publication, merging and `pitch_sent` remain unauthorised.

## LTX primary bundle validated — 2026-12-11
<!-- LTX-BUNDLE-VALIDATED-2026-12-11 -->
- Bundle: `/mnt/agents/output/belgium-batch/ltx-primary/jobs.json`
- Manifest: `/mnt/agents/output/belgium-batch/ltx-primary/job-manifest.json`
- 73 primary exact-reference shots across 19 companies; 1280×704, 121 frames, 24 fps, LTX-2.5 distilled, eight steps, CFG 1.
- Excluded: blocked Ethias shot 1, seven alternate-only shots and the separate generic library.
- Dedicated on-demand RTX 6000 Ada instance `65239652` is running in India at a listed total of about $0.5896/hour. Failed pre-start instance `65238803` was removed before any assets were uploaded. Other-agent instance `64783887` remains untouched.
- Bundle upload is checksum-verified. Model setup is running; no video is marked complete by this entry. Outputs require continuous recovery, technical QC and separate visual video review.

## Live render and QC checkpoint — 2026-12-11 09:02 UTC
<!-- LIVE-RENDER-QC-2026-12-11 -->
- The primary queue is active. At 09:02:36 UTC it had completed 38 outputs on instance `65239652`; 37 had been checksum-drained and recovered to persistent local/showcase storage by this checkpoint.
- All 37 recovered clips pass H.264, 1280×704, 24 fps, 121-frame, duration and full-decode checks.
- Agent multiframe visual review covers the approved keyframe and video frames 0, 24, 48, 72, 96 and 120. Current result: **22 passes and 15 visual-QC holds**. Holds concern excessive zoom/orbit, identity/geometry drift, text changes or late-frame ghosting. Originals are preserved.
- QC report: `/mnt/agents/output/belgium-batch/Belgium-video-QC.md`; machine-readable register: `/mnt/agents/output/belgium-batch/video-qc/visual-qc-manifest.json`; recovery register: `/mnt/agents/output/belgium-batch/render-relay/recovered-manifest.json`.
- Three post-batch correction probes are staged for CÎME shot 1, Cowboy shot 3 and Neuhaus shot 1. They retain the approved start keyframes and seeds, use strength 0.60 instead of 0.85, and enable the installed decoder `last_frame_fix`. They wait for `/workspace/BATCH_COMPLETE` and use `/workspace/rerender_out`, separate from the active primary runner.
- A separate rerender drain is active. The primary runner is unchanged. No instance has been destroyed; other-agent instance `64783887` remains untouched.
- These are agent QC decisions, not owner video acceptance or whole-film completion. No company is marked `pitch_sent`; outreach, deployment, publication and merging remain closed.

## Studio release and render close-out — 2026-12-12
<!-- BELGIUM-STUDIO-CLOSEOUT-2026-12-12 -->

This addendum supersedes the earlier no-render/no-publication checkpoints for the specifically owner-authorised Belgian editing and studio-showcase delivery. It does not authorise outreach, `pitch_sent`, unrelated deployments or pull-request merges.

### Recovered media and editorial

- All **73/73 primary clips** were recovered locally and to the relay and passed technical QC. Agent visual QC accepted **32 motion shots** and held **41**. Three correction probes were rejected and none is used in a public edit.
- The 19 films use all 73 primary plans as **32 accepted-motion shots, 24 conservative clean-opening trims and 17 approved-keyframe static holds**. Failed full-length motion was not included merely because it decoded.
- The cuts use hard cuts between shots, a 0.4-second fade into the studio end card, AI disclosure from frame one, exact-product-preserving pad geometry and the disclosure `Concept film · not commissioned by <brand>`.
- Editorial decision list: `/mnt/agents/output/belgium-batch/editing/edit-decision-list.json`.

### Audio and final QC

- ACE-Step generated **38/38 instrumental WAV takes**, two per company. All passed decode, duration, non-silence and loudness checks. Take one is used in every film.
- The complete audio archive is local and on the relay. Relay SHA-256: `95afc6bc983f6807827673b3ce30ce02f60f69e31ffaa1d9faf6bd3a684f61d0`; size: `235750620` bytes. All 19 selected take-one WAVs are also hash-verified on Mumbai.
- All **19/19 delivered MP4s passed the strict release gate**: full video/audio decode, H.264, 1920×1080, 24 fps, yuv420p, AAC 48 kHz stereo, duration matching the corrected picture locks and fast-start.
- Delivered integrated loudness ranges from **−14.3 to −14.1 LUFS**. Delivered AAC true peaks range from **−6.8 to −1.9 dBTP**, meeting the −14 LUFS / ≤−1.5 dBTP target. Final MP4 payload: `152229559` bytes; total final duration: `298.135` seconds.
- Final QC and hashes: `/mnt/agents/output/belgium-batch/final-films/final-qc.json` and `FINAL_FILMS.sha256`. `owner_video_acceptance` remains **false**; agent and browser QC are not owner whole-film visual acceptance.

### Studio deployment and browser acceptance

- Public entry: `https://bigdogma.tech/`; content bridge: `https://bigdogma.tech/classic.html`.
- The catalogue contains **19 Belgian cards, 20 concept films and 203 total player entries**. Titles, disclosures and alt strings were validated for all eight existing site languages. The v3 prerender completed successfully.
- Desktop browser checks passed for the Concept filter, Load more, CÎME, Cowboy and static-hold-heavy DVV playback, Escape and focus restoration. Chinese title/disclosure/alt rendering passed. Mobile at 390×844 passed playback, visible controls, Close/Escape, focus restoration and no-horizontal-overflow checks. Final tested console errors: **zero**.
- The player now uses the mastered 1080p MP4 directly for `con_be_*` films instead of probing nonexistent HLS playlists. The versioned public `vplay.js?v=20261212be` matches the deployed source.
- Mumbai rollback directories: `/opt/stacks/bigdogma-site/backup_belgium_20261211T180946Z` and `/opt/stacks/bigdogma-site/backup_belgium_player_20261211T181654Z`. Every installed release and hotfix payload passed SHA-256 verification. No full-site backup was attempted on the nearly full disk.
- Browser verification record and screenshots: `/mnt/agents/output/belgium-batch/studio/browser-verification.json` and `studio/browser/`.

### Render-instance and spend close-out

- Both dedicated recovery workers exited after their stop markers were set. Local final assets, Mumbai selected WAVs, relay 73-clip recovery and the relay full audio archive were verified before destruction.
- Only authorised instance **65239652** was destroyed; the API returned success and a subsequent instance listing confirmed it was absent. Other-agent instance **64783887 was never touched**.
- Actual Vast charges: **$5.096** for 65239652 and **$0.015** for failed pre-start instance 65238803, total **$5.111**. Machine-readable charge record: `/mnt/agents/output/belgium-batch/ltx-primary/vast-charges.json`.

No email was sent, no company was marked `pitch_sent`, no pull request was merged and no unrelated page was deployed. CBSO/official-financial verification, registry/current-trigger rechecks, Belgian legal review, native-speaker review where required and outreach-machine duplicate checks remain open before any outreach.
