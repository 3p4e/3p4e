# QA postmortem: cf_wine_6_story (and the winery delivery of 2026-12-23)

Owner, 2026-12-23: film 6 is slop and must be deleted; analyse why it is slop, how to detect it and why it was not caught; harden QA/QC during and after production for all videos.

## What is wrong with the film (looked at full-resolution frames)
| Time | Defect | Class |
|---|---|---|
| 0.4 s | Two arms enter from the left edge with no body; the hand holding the shears is fused with the grape cluster | anatomy / hands fused |
| 5.8-8.0 s | Wine is poured from a glass decanter onto the top of a barrel and pools there like a splash (nobody pours wine onto a barrel); the decanter spout runs into a wine-glass bowl and the two objects merge | impossible action, object fusion |
| 14.7-17.3 s | Crowd scene: many background faces and hands are soft and smeared; two bottles with identical blank labels; hand on the table loses its fingers | crowd detail, repeated objects |
| 19.0-21.5 s | Toast: the two glass rims fuse where they touch; the gripping fingers merge with the stem | object fusion, hands |
These are two families: **local defects** (fused hands, glass into glass) and **semantic defects** (an action that makes no physical sense). A defect checker that only looks for bad fingers and faces finds the first family at best and never the second.

## Why it was not caught: the facts
1. **It was caught, on 6 Dec.** `/opt/bd_work/vqa/qa_summary.json` graded cf_wine_6_story **F, action "rerender"** ("hands on the left edge holding the shears and grapes appear fused"), and cf_wine_4 F, cf_wine_5 F, sector_wine F. The finding sat in a report. Nothing in the production path read it. The winery set was built and linked to the owner on 23 Dec from films that carried an open F. This was a process failure, not a detector failure.
2. **A check that cannot fail was reported as a pass.** The 23 Dec "winery QA" (vqa_wine.py) covered six *other* stock films, not cf_wine_1-6, and its "clean" meant "no defect confirmed" with the grade defaulted to D because no critique existed. "Clean" was the wrong word and it let the six cf_wine films look checked.
3. **No grade is not a good grade.** qa_summary.json lists only the flagged rows (379 of 749 items). A film that is absent from it was either good or never graded, and the pipeline treated both as good (cf_wine_1, 2, 3 are in this group).
4. **Detector limits** (review/slop_audit.py and the NIM grader): one 1 fps contact sheet at 360 px (fingers and glass rims are not resolvable); one model, one pass; a verification step that discards a finding unless it is visible in a +-3 s strip (kills recall); crossfades excluded by rule (ghosting at a cut was graded "intentional"); the model is the same family that missed voiced tracks in the speech scan, so it is not trusted as the only judge; no check of action plausibility.
5. **No human look at full resolution before delivery.** The owner's eye was the first full-resolution review, and the owner caught films 2, 4, 5 and 6 within minutes.

## Hardening (in force from 2026-12-23)
Code: `tools/qa_gate.py`, data: `qa/` (`RETIRED.json`, `film_grades.json`, `signoff/`). Rule: CLAUDE.md, film delivery rule 7.
1. **Unknown is not clean.** No grade on record = blocked until a sign-off exists for that exact file.
2. **A finding blocks.** Grade F blocks until a sign-off names the fix and re-grades A-C; retired films (`RETIRED.json`) can never be built, linked, deployed or pitched.
3. **Sign-off belongs to the exact file** (sha256). Any re-encode, cut or outro change voids it.
4. **Automatic checks on every deliverable:** audio present, no silent gap (rule 4), no black or frozen stretch before the outro hold, audio not clipped, studio outro on the last frame, speech scan (rule 3), resolution, duration. "Not run" never passes at the publish stage.
5. **Detail review before the owner sees anything:** `qa_gate.py sheets` gives shot-aware sheets (every cut, never more than 1 s between frames, 640 px tiles). The reviewer lists defects per timestamp in the sign-off, including semantic ones, by this checklist: (a) hands and fingers, (b) bodies entering or leaving frame, (c) objects fusing (glass to glass, tool to hand, bottle to hand), (d) liquids and flames doing something impossible, (e) the same object repeated or changing identity between shots, (f) crowds and faces in the background, (g) text and labels, (h) ghosting at transitions, (i) action plausibility: would a person do this?
6. **Two stages.** `preview` (what the owner is sent to look at) needs automatic checks plus a detail-review sign-off. `publish` (site, pitch, email) additionally needs the owner's approval recorded for that file.
7. **Reports use plain words.** "Clean" is only used for a film that passed the gate. A check that found nothing but could not fail is reported as "not checked".
8. **During production:** run the detail sheets on every generated shot before it is cut in (a defect is cheapest to reject at the shot), and again on the finished film.

## State after this review (honest)
- Retired: cf_wine_5_explainer, cf_wine_6_story. Built files and download links removed (the studio-site copies are still online; see below).
- cf_wine_1..4 deliverables: **no sign-off exists**, so the gate blocks them. Detail review so far: film 1 sheets 1-2 of 4 looked at (stylised splash, no clear defect, last two sheets not looked at); film 2 and 4 cut around the defects the owner marked; film 3 not reviewed. Film 4 still carries an F from 6 Dec (action "rerender") that no one has re-graded. They stay in the owner's hands as previews only.
- sector_wine (studio) is graded F (fingers merge with the glass stem, hands blend into crate). Blocked, not built. sector_wine_film (pitch pages) has no grade: unknown, blocked.
- Not solved: no automated model is trusted as a sole judge yet. The gate cannot see semantic defects by itself; it makes sure a human or model look is recorded for every file and that findings stop the line.
