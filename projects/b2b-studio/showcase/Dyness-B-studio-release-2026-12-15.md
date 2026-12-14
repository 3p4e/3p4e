# All Done — Dyness B studio release

Date: 2026-12-15  
Film: `con_dyness_b` — **Dyness · Quiet Power**  
Public studio: https://bigdogma.tech/#films  
Direct film: https://bigdogma.tech/films/con_dyness_b.mp4?v=a3c3317854

## Release authorization and scope

The owner instructed: “You check the deliverables and judge them for slope and if all pass please deploy on them suitably on the respective web page or even in the studio web page”. Final visual/slop judgment and suitable studio deployment were therefore delegated to the agent. This record does not claim a separate direct owner approval of every rendered video.

No emails were sent, no prospect was marked `pitch_sent`, no pull request was merged, no outreach gate was completed, and no unrelated infrastructure was destroyed. Original, corrected and rejected production assets were retained.

## Final film

- Duration: 24.209 seconds; catalogue label `0:24`.
- Picture: 1920×1080, H.264, 24 fps, `yuv420p`, fast-start.
- Audio: AAC, 48 kHz stereo; integrated loudness −14.1 LUFS; true peak −2.4 dBTP.
- Full picture and audio decode: clean.
- MP4 bytes: 9,413,082.
- MP4 SHA-256: `82079c4d7fe6e9ceba6501e4b1a91e317abfb14052f5bd3a2caaee8007c5f8d0`.
- Poster SHA-256: `46bad2c244b798bfde44743dcc755d917b4428e2c487ff6c3eb3f0c1b4a8dc8d`.
- Music: studio-owned original ACE-Step library take reused as a music bed, not represented as bespoke Dyness commissioning.
- Disclosure from frame one: AI-generated. End card and catalogue disclosure: `Concept film · not commissioned by Dyness`.

## Editorial and visual QC

The selected five-shot set received dense representative-frame review. Four shots use 4.6-second accepted-motion segments. The solar shot uses only its clean 2.5-second opening so late panel-grid drift is excluded. A 3.6-second studio end card completes the film. Hard cuts join the shots, with a 0.4-second fade only into the end card.

Corrected battery shots preserve the D emblem, DYNESS wordmark, casing, vents, labels and full product framing. The kitchen and unbranded EV charging detail passed geometry/coherence review. This release uses the new photoreal product work, not the older withdrawn Dyness concept.

## Live catalogue installation

The actual current live sources were downloaded and hash-verified before patching. During the first installation attempt, an optimistic concurrency check detected another agent's homepage update and stopped before any public file was replaced. The Dyness-only patch was rebased onto that newer homepage, preserving the new `chapter_fx` and title updates, and all preconditions were checked again immediately before installation.

- All-films count: 69 → 70.
- Concept-films count: 20 → 21.
- Player manifest entries: 203 → 204.
- Eight catalogue languages: MK, EN, SQ, SR, HR, SL, BG, ZH.
- `classic.html`: `57427b9598968e8c227d7c45cd28afc56e3b9d6ddc6cefc4212108c6b40afff3`.
- `i18n.js`: `9bf391509972d94a43217a10b83ed0ec2ed99ee3648ffed1a6a670261d012f0c`.
- `index.html`: `ef5052c5efc1dd9b6806905dad8dccc385d4aa6e808fc75243f314c5097f5231`.
- `vplay.js`: `9f57e6e549e043cedc5e627586681545bff6fa3375a5b86861e6751b5e8fc226`.
- Rollback copy: `/opt/stacks/bigdogma-site/rollback/dyness-b-20261215T183234Z`.
- The public MP4 and poster were downloaded again and verified byte-for-byte. The MP4 responds with HTTP 200, `video/mp4`, the correct content length and byte-range support.
- Dyness is explicitly MP4-only in `vplay.js`; no absent HLS playlist is probed.

## Desktop and mobile browser acceptance

Real Chromium checks passed at 1440×1000 in English and 375×812 in Chinese:

- Catalogue counts, concept filtering and Load more; all 21 concept cards shown.
- Dyness title, disclosure, image alternative text and 0:24 label in both languages.
- Direct MP4 playback at 24.209 seconds, 1920×1080, with one audio track and native controls.
- No Dyness HLS request, HTTP error or unexpected failed request.
- Close button and Escape both close the dialog, unlock the page and restore focus to the Dyness card.
- No horizontal overflow, console errors or page errors.
- Closing the player produces expected Chromium `net::ERR_ABORTED` cancellations of outstanding media range requests; playback and HTTP checks pass.

Machine records: `final-qc.json`, `deployment.json`, and `browser-verification/browser-qc.json` in the production release folder.

## Source fix

`projects/b2b-studio/showcase/kf_showcase.py` now supports opt-in `preserve_brand` for exact-reference branded keyframes. It retains the product's printed text, logos and brand marks and forbids removal, redesign, misspelling or replacement. The default unbranded behavior remains unchanged.

## Operational notes

- The Mumbai root filesystem remains nearly full (about 45 MB free after this release). Only system cache/journal space was cleared; no films, deliverables, project media or rollback assets were deleted. Future releases need safe capacity planning rather than deleting deliverables.
- Earlier session diagnostics accidentally exposed credential values in tool output. Rotate the affected credentials at owner convenience; no secret values are included in this handoff or committed release records.
