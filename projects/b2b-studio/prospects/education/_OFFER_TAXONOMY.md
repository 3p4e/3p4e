# Learning and scientific visualisation — offer taxonomy and research contract

Version 1.0 · 13 December 2026 · Internal research and production-preparation standard

## 1. Purpose and placement

This taxonomy broadens prospect discovery without creating duplicate companies or weakening any entity, trigger, financial,
visual-reference, privacy, legal or owner-approval gate. It covers education for children and adults, story adaptation and
scientific or engineering explanation.

- Use `sector: education` for schools, universities, tutoring companies, education publishers, curriculum platforms and owners
  of children’s learning IP.
- Keep a manufacturer, engineering company, museum, science organisation or healthcare company in its ordinary commercial sector.
  Add the optional learning/science YAML fields to that exact opportunity.
- One entity plus one film opportunity equals one dossier. An alternate offer is an alternate inside that dossier, not a duplicate.
- `learning_offer: not_applicable` is valid for ordinary commercial work. Existing dossiers need no retroactive field migration.
- New offers use `recommended_package: custom` and a quote-only brief. Existing prices and timelines do not automatically apply.

## 2. Offer definitions

| ID | Buyer examples | Film/deliverable | Required evidence before brief approval |
|---|---|---|---|
| `curriculum_explainer` | School network, university, publisher, EdTech platform | Lesson sequence, worked explanation, diagram-to-motion film | Learning objective; learner band; curriculum jurisdiction; source curriculum and version; pedagogical review |
| `childrens_story` | Children’s publisher, author/rights owner, learning platform | Animated story episode, read-aloud visualisation, story-derived learning sequence | Story/character/illustration rights; adaptation scope; age fit; safeguarding; language review |
| `mechanical_simulation` | Manufacturer, engineering firm, training provider, museum | Assembly/disassembly, mechanism, force/flow sequence, machine operation | Engineering drawings or authoritative source; operating limits; expert reviewer; scale and simplification statement |
| `scientific_process` | Research communication team, university, science publisher, museum | Process over time, observation-to-explanation sequence, model visualisation | Primary/authoritative scientific sources; model boundary; scientific reviewer; uncertainty treatment |
| `chemistry_visualisation` | Educator, publisher, laboratory training or science platform | Molecular/particle sequence, reaction visualisation, laboratory concept | Mechanism and conditions; stoichiometry where relevant; chemistry review; no unsupported safety instruction |
| `biological_interaction` | Educator, publisher, biological research communication team | Cell, organism, ecosystem or physiological interaction | Biological sources; spatial/temporal scale; state/causality distinction; biological reviewer |
| `anatomy_visualisation` | Medical/nursing educator, anatomy publisher, training body | Structure, spatial relation, physiological motion | Anatomical references; reviewer scope; no diagnosis, treatment, efficacy or patient-specific claim |
| `teacher_training` | Teacher-training provider, school network, professional learning body | Teaching demonstration, process instruction, scenario sequence | Intended professional objective; pedagogical review; safeguarding where classroom situations appear |
| `institutional_recruitment` | School, university, tutor/provider, programme owner | Programme launch, course introduction, campus or enrolment film | Dated trigger; approved programme facts; brand permission; no outcome guarantee |

## 3. Learner and subject metadata

Use one primary learner band: `early_childhood`, `primary`, `lower_secondary`, `upper_secondary`, `higher_education`, `adult`,
`all_ages`, or `not_applicable`. “All ages” is a deliberate design choice, not a substitute for audience research.

Record the subject in plain language (`subject_domain`), the jurisdiction or exam framework (`curriculum_jurisdiction`), the exact
curriculum edition/source (`source_curriculum`) and a measurable intended explanation (`learning_objective`). Do not claim that a
film improves grades, attention, safety, health or understanding unless that claim has separate substantiation and approval.

## 4. Discovery sources and commercial triggers

Research these sources in addition to existing sector rankings:

1. Official curriculum/publisher catalogues, new course or programme pages, education-platform release notes and funding awards.
2. School/university programme launches and campus openings; teacher-training launches; museum/exhibition education programmes.
3. Children’s publishers and rights owners with a newly announced series, adaptation, anniversary edition or platform partnership.
4. Engineering/science publishers, university communication programmes and manufacturers launching technical training.
5. Public procurement and grant notices where a funded visual-learning deliverable is explicit. A notice is a lead, not permission
   to bid, use branding or produce.

Valid P1 triggers remain dated and within 90 days, or a precisely dated confirmed future launch. An evergreen subject, an old viral
video, general digitalisation or the mere existence of a curriculum is not a trigger. Zero qualifying prospects is a valid result.

## 5. Buying committee — roles only

Map only applicable roles: procurement owner; marketing/programme lead; curriculum lead; publisher/rights manager; head of digital
learning; scientific/engineering communication owner; subject-matter reviewer; safeguarding lead; accessibility lead; legal/IP;
localisation owner. No personal names, direct personal email addresses or personal phone numbers in dossiers or handoffs.

## 6. Evidence and scoring additions

The ordinary 0–10 score remains unchanged. For this offer family, visual-hero points require a specific explainable object or
sequence, not generic classrooms. Video-gap points require positive evidence of a format/content gap. An inaccessible channel is
`unknown_access_failed`, not “no video”. Budget points can use a funded project, documented production procurement or evidenced
paid distribution; institution size alone is not a production-budget signal.

Additional fit notes are non-scoring gates:

- **Curriculum fit:** exact learning objective and source exist.
- **Rights fit:** story/curriculum/brand assets can plausibly be licensed or owner-supplied.
- **Review fit:** an appropriate independent or client-appointed reviewer role is identifiable.
- **Safeguarding fit:** age-appropriate production and data/likeness controls are feasible.
- **Accessibility/localisation fit:** languages, captions/transcript and subject terminology can be reviewed.

## 7. Required YAML states

Fields and controlled values are defined in `_TEMPLATE_COMPANY.md`. `build_index.py` validates supplied values but does not require
these fields on legacy records. Research may honestly record unknown or pending. State transitions are restrictive:

- `story_rights_status`: `unknown`/`pending`/`blocked` cannot become `brief_approved`; only `cleared` or evidenced `not_required`.
- `scientific_review_status`: only `approved_with_scope` or evidenced `not_required` can pass brief approval.
- `safeguarding_status`: only `cleared_with_controls` or evidenced `not_required` can pass brief approval.
- `accessibility_status`: only `cleared_with_controls` can pass final QC.
- `localisation_status`: only `cleared` or evidenced `not_required` can pass localisation handoff.

`brief_approved` remains an owner decision. No research agent, reviewer or automated validator can infer it.

## 8. Production boundaries

- Use official/approved references. Unbranded reusable previsualisation must be labelled generic and never represented as a
  prospect’s actual product, curriculum, story world, research or anatomy.
- Scientific-looking rendering is not scientific validation. Every causal step, label, scale change and omitted step is reviewable.
- Separate depiction from instruction. A visualisation is not a laboratory protocol, medical advice or safety certification.
- Children: no identifiable likeness, voice or personal data without explicit permission and safeguarding controls. Prefer
  fictional/non-identifiable designs only where rights permit; do not imitate a living illustrator’s or studio’s protected style.
- No readable generated text inside model output. Add verified labels, equations, captions and end cards in post from approved text.
- Capability language on the studio site is not portfolio evidence. Only approved, real work may be labelled as a produced film.

## 9. Handoff package

A production-ready learning/science handoff contains the dossier, completed `_BRIEF_INTAKE.md`, rights register, scientific source
set, reviewer scope and decision, safeguarding plan, accessibility/localisation plan, keyframe plan, shot/claim map and QC record.
A research-only handoff explicitly lists open gates and remains `research_done` or `HOLD`.

No dossier or website update authorises production, deployment, repository operations, Open Brain writes or outreach.
