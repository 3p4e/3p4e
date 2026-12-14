# Process Document: Learning and Scientific Visualisation Pipeline

**Owner:** BIG DOGMA Studio Operations | **Last Updated:** 13 December 2026 | **Review Cadence:** Quarterly and after any failed review

## Purpose

Deliver accurate, age-appropriate and rights-cleared educational or scientific films while preserving the studio’s existing
research, evidence, privacy, legal and owner-approval gates. This SOP covers curriculum explainers, children’s story adaptations,
engineering/mechanical simulations, scientific processes, chemistry, biological interactions, anatomy, teacher training and
institutional recruitment.

## Scope

Included: prospect classification, intake, source provenance, rights, reviewer assignment, script/storyboard, keyframes, motion,
labels, sound, accessibility, localisation, QC and handoff. Excluded: unsolicited production, public publishing, outreach,
clinical advice, laboratory/safety certification, assessment validation and claims of measured learning efficacy.

## RACI Matrix

| Step | Responsible | Accountable | Consulted | Informed |
|---|---|---|---|---|
| Market/prospect research | Research lead | Studio owner | Sector researcher, compliance role | Production coordinator |
| Offer and learner classification | Creative strategist | Research lead | Curriculum/pedagogy reviewer | Studio owner |
| Rights and entity clearance | Compliance/IP role | Studio owner | Rights owner, client legal/procurement role | Production coordinator |
| Scientific/engineering source set | Subject researcher | Creative strategist | Qualified subject-matter reviewer | Script/storyboard role |
| Safeguarding assessment | Safeguarding role | Studio owner | Client safeguarding role, legal role | All production roles |
| Script, storyboard and claim map | Script/storyboard role | Creative strategist | Subject and pedagogy reviewers | Owner |
| Brief approval | Studio owner | Studio owner | Relevant reviewers | Production coordinator |
| Keyframe/motion production | Visual production roles | Production coordinator | Subject reviewer, accessibility role | Studio owner |
| Scientific/visual QC | Subject reviewer + QC role | Production coordinator | Script role, accessibility/localisation roles | Studio owner |
| Final acceptance and release decision | Studio owner | Studio owner | Client approver where commissioned | All relevant roles |
| Outreach, if separately authorised | Authorised outreach role | Studio owner | Legal/compliance role | Research lead |

A reviewer is identified by role and subject scope in repository files. Personal reviewer/contact details stay outside the repo.

## Process Flow

```text
research_done
  → classify offer and audience
  → exact entity + dated trigger + duplicate check
  → rights / curriculum / scientific sources / safeguarding assessment
  → reviewer roles assigned
  → script + storyboard + shot/claim map
  → technical and subject preflight
  → OWNER brief_approved
  → kf_in_progress
  → keyframe subject + rights + safeguarding review
  → OWNER kf_approved
  → video_in_progress
  → motion + labels + sound + accessibility + localisation
  → film_qc (technical + subject + rights + safeguarding)
  → owner/client acceptance as applicable
  → separately authorised publication or pitch_sent
```

Any failed gate returns the package to the relevant earlier state. Research completion alone never advances `film_status`.

## Detailed Steps

### Step 1: Classify and isolate the opportunity
- **Who:** Research lead and creative strategist.
- **When:** A candidate enters the country long list.
- **How:** Select one `learning_offer`; choose the sector folder by buyer type; check the exact legal/brand entity and duplicates;
  add the optional YAML block. Use `custom` quote-only scope.
- **Output:** One isolated dossier and country-register row.

### Step 2: Establish the commercial and educational/scientific premise
- **Who:** Research lead, curriculum/pedagogy role or subject researcher.
- **When:** Before deep production planning.
- **How:** Record the dated commercial trigger, audience, learner band, objective, curriculum jurisdiction/version or scientific
  question. Separate buyer facts from the proposed depiction. Do not use an evergreen topic as a current trigger.
- **Output:** Dossier sections 1–6 and the intake’s premise block.

### Step 3: Clear provenance and rights
- **Who:** Compliance/IP role with the source researcher.
- **When:** Before `brief_approved`.
- **How:** Register curriculum/story/character/illustration/brand/asset sources, licence or owner-supplied status, territory,
  duration, adaptation rights and required credits. Downloading an asset is not clearance. Public curriculum access is not blanket
  permission to copy expression or branding.
- **Output:** Rights register and cleared/blocked status for every asset class.

### Step 4: Build the source and claim map
- **Who:** Script role and subject researcher.
- **When:** Before keyframes.
- **How:** Number each factual statement, mechanism step, label, equation, causal transition and narration sentence. Link each to
  authoritative sources and the intended shot. Mark simplification, uncertainty, scale/time compression and omitted steps.
- **Output:** Script, source register and shot/claim map with no orphan claims.

### Step 5: Assign independent scoped review
- **Who:** Production coordinator.
- **When:** Before owner brief approval; again after keyframes and motion.
- **How:** Match reviewer competence to subject and learner level. Engineering requires the relevant engineering scope; chemistry,
  biology and anatomy are not interchangeable. A generalist can check clarity but cannot replace subject review. Record approved
  scope and unresolved limitations.
- **Output:** Reviewer assignment, comments, disposition and `approved_with_scope` or blocked state.

### Step 6: Apply safeguarding and privacy controls
- **Who:** Safeguarding role.
- **When:** At concept, casting/design, keyframe, final QC and publication review.
- **How:** Check age-appropriate content, frightening/sexual/violent material, unsafe imitation, stereotypes, data and likenesses.
  Do not generate identifiable children from unauthorised references. Record explicit permissions where any real child’s likeness,
  voice or personal data is involved. Provide a non-child/generic route when permission is absent.
- **Output:** Safeguarding plan and `cleared_with_controls` or `blocked`.

### Step 7: Obtain owner brief approval
- **Who:** Studio owner.
- **When:** Only after applicable rights, scientific review and safeguarding preflight are clear.
- **How:** Review the exact brief, source/claim map, reviewer scopes, controls, cost/timeline assumptions and intended deliverables.
- **Output:** Explicit owner decision; only then `film_status: brief_approved`.

### Step 8: Produce keyframes and motion
- **Who:** Visual production roles.
- **When:** After the relevant approvals.
- **How:** Use approved references and deterministic post-added labels. Keep model-generated scientific text out of frames. Maintain
  continuity of parts, organisms, molecules and anatomy. Do not make a mechanism look plausible by adding unsupported intermediate
  steps. Pause at owner keyframe approval before full motion.
- **Output:** Candidate keyframes, then motion clips and a traceable change log.

### Step 9: Accessibility and localisation
- **Who:** Accessibility and localisation roles, with subject review.
- **When:** Script stage and final QC.
- **How:** Supply accurate captions and transcript; sufficient contrast; legible timing; non-colour-only encoding; reduced-motion
  alternative where interactive; age/reading-level fit; reviewed terminology and equations. Do not silently substitute English.
- **Output:** Caption/transcript files, localisation register and review decisions.

### Step 10: Run final QC and close the handoff
- **Who:** QC role, subject reviewer, safeguarding/accessibility/localisation roles as applicable.
- **When:** Before final acceptance or any release consideration.
- **How:** Run `_QC_CHECKLIST.md`, full decode/audio checks and shot-by-shot source comparison. Verify end cards and AI disclosure.
- **Output:** Signed-off internal QC record with explicit residual limits. Publication and outreach remain separate decisions.

## Exceptions and Edge Cases

| Scenario | What to Do |
|---|---|
| Rights cannot be established | HOLD or redesign with original/owner-supplied material; never infer permission from public access |
| Reviewer disagrees with the visual | Stop the affected shot; map the correction to source; re-review after change |
| No qualified reviewer is available | Keep `required_unassigned`; no brief approval or production substitution |
| Source itself is disputed | Present only the evidenced consensus/boundary or hold; never choose the more cinematic claim |
| Child permission is absent or withdrawn | Remove the likeness/voice/data and affected assets; use a cleared non-identifiable route or stop |
| Client requests a medical/efficacy/learning outcome claim | Require separate substantiation, legal and subject approval; otherwise remove it |
| Reaction/anatomy/mechanism is too complex for duration | Split the sequence or state simplification; do not invent a shortcut |
| Native reviewer unavailable for a localisation | Hold that language; do not substitute English silently |
| Access to ads/social/video fails | Record `unknown_access_failed`; award no absence-based gap points |
| Generic previsualisation is used | Label it generic/reusable and never identify it as the prospect’s branded or scientific output |
| Only research is authorised | Deliver dossier and open-gate list; do not render branded production, publish or contact |

## Metrics

| Metric | Target | How to Measure |
|---|---|---|
| Dossier/index integrity | 100 % parse; 0 new warnings; 0 duplicates | `build_index.py --check`, `dupcheck.py` |
| Source traceability | 100 % of factual/claim-map items linked to approved source | Shot/claim-map audit |
| Rights clearance | 100 % applicable asset classes cleared before brief approval | Rights register |
| Subject review | 100 % applicable shots reviewed at keyframe and final motion | Reviewer disposition log |
| Safeguarding | 100 % child-focused packages assessed; 0 unauthorised child likeness/data | Safeguarding register and privacy scan |
| Accessibility | 100 % delivered films with accurate captions/transcript and legible labels | QC checklist and playback review |
| Localisation | 100 % released languages reviewed; 0 silent English substitutions | Language register |
| Scientific corrections after final QC | 0 known uncorrected material errors | Final issue log |
| Approval integrity | 0 inferred owner approvals; 0 unauthorised sends/publications | Dossier history and release log |

## Related Documents

- `prospects/README.md`, `METHODOLOGY.md`, `_TEMPLATE_COMPANY.md`
- `education/_OFFER_TAXONOMY.md`, `_BRIEF_INTAKE.md`, `_QC_CHECKLIST.md`, `_SECTOR.md`
- `offer/catalog.json` (ordinary packages; new learning/science offers use custom quote-only scope)
- G1 launch approval rules and current country-specific legal review for any separately authorised outreach
