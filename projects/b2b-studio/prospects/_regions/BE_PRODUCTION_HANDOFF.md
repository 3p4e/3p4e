# Belgium production handoff — keyframes, films, pages and draft emails

Captured: 2026-12-09  
Scope: Belgium Stage 1–5 research handoff for keyframe, video, pitch-page and draft-email agents.  
Status: research package complete; production remains approval-gated. This document does not approve a brief, deploy a page, publish a film or send outreach.

## 1. Read these documents first

| Order | Document | Purpose |
|---|---|---|
| 1 | [Belgium pilot and country rules](BE_PILOT.md) | Language, west pricing, registry/financial verification, compliance and country caveats |
| 2 | [Prospect production contract](../README.md) | Work order, official-image rule, production statuses, output locations and production logs |
| 3 | [Research and quality methodology](../METHODOLOGY.md) | Evidence, scoring, compliance, creative quality and owner-approval rules |
| 4 | [Machine-readable index](../index.json) | Authoritative work queue: `priority`, then `fit_score` |
| 5 | [Human-readable index](../INDEX.md) | Review queue and dossier metadata |
| 6 | [Showcase creative rules](../../leads_research/SHOWCASE_CONCEPTS_2026-12-01.md) | Hook, product hero, continuous journey, visual language, generated-text and end-card rules |

Supporting references:

- [Agent roles and regional brief](../_AGENT_BRIEF.md)
- [Nine-section dossier template](../_TEMPLATE_COMPANY.md)
- [Previously pitched inventory](../INVENTORY_PITCHED_2026-12-07.md)
- [Duplicate-check tooling](../dupcheck.py)

## 2. Belgium dossier map

Read the complete dossier before starting an asset. Section 7 contains the film brief and official reference-image URLs; section 10 is the production log. The dossier header supplies `lang_pitch`, `region_pricing`, `recommended_package` and the current `film_status`.

### Automotive

- [Autopolis](../automotive/BE-automotive-autopolis.md) — **hold for identity requalification before production**
- [Ginion](../automotive/BE-automotive-ginion.md)

### Consumer

- [CÎME](../consumer/BE-consumer-cime.md)
- [Cowboy](../consumer/BE-consumer-cowboy.md)
- [Eli](../consumer/BE-consumer-eli.md)
- [RainPharma](../consumer/BE-consumer-rainpharma.md)
- [Renson](../consumer/BE-consumer-renson.md)

### Education

- [My Sherpa](../education/BE-education-my-sherpa.md)

### Food and drink

- [Duvel Moortgat](../food_drink/BE-food_drink-duvel-moortgat.md)
- [Filliers](../food_drink/BE-food_drink-filliers.md)
- [Neuhaus](../food_drink/BE-food_drink-neuhaus.md)

### Furniture

- [Ethnicraft](../furniture/BE-furniture-ethnicraft.md)
- [Extremis](../furniture/BE-furniture-extremis.md)

### Hotels

- [La Butte aux Bois](../hotels/BE-hotels-la-butte-aux-bois.md)
- [Martin's Hotels](../hotels/BE-hotels-martins.md)
- [Thermae Palace](../hotels/BE-hotels-thermae-palace.md)

### Insurance

- [DVV](../insurance/BE-insurance-dvv.md)
- [Ethias](../insurance/BE-insurance-ethias.md)

### Jewellery

- [BAUNAT](../jewellery/BE-jewellery-baunat.md)

### Leisure

- [Plopsa](../leisure/BE-leisure-plopsa.md)

### Real estate

- [Home Invest Belgium](../real_estate/BE-real_estate-home-invest.md)
- [Xior](../real_estate/BE-real_estate-xior.md)

## 3. Agent execution contract

1. **Select work from the index.** Order by `priority`, then descending `fit_score`. Skip every `HOLD` entry and resolve any identity or evidence warning before production.
2. **Read before generating.** Review all nine dossier sections, especially section 7, the official reference images, outreach plan, metadata and existing production log.
3. **Obtain brief approval.** The owner alone sets `brief_approved`. An agent must not approve its own brief or infer approval from this handoff.
4. **Build keyframes from official imagery.** Use the dossier's official image URLs with Qwen-Image-Edit / gpt-image-2 edit routes. Never draw a product from imagination or invent packaging, specifications, claims, logos or readable text.
5. **Generate video only after keyframe approval.** Follow the film brief and showcase creative rules. Reject morphing products, ghosting, text-like scribbles and other visual defects during frame and full-film QC.
6. **Prepare the pitch page as a draft.** Use the dossier's `lang_pitch`, recommended package and west pricing. Confirm generator support for NL, FR or EN before generation; report unsupported languages instead of silently substituting another language. The sector `_SECTOR.md` identifies existing BIG DOGMA example films that may be reused while a custom film is in production.
7. **Prepare the email as a draft only.** Follow the dossier's outreach plan and pitch language. Use roles only: no personal names, personal email addresses or personal phone numbers in repository files.
8. **Record the work.** Put approved outputs in the usual `showcase/` and render-relay locations and append their paths under `## 10. Production log` in the relevant dossier.
9. **Return a per-company handoff.** Include keyframe paths, video paths or example-film reuse decision, pitch-page draft path, email-draft path, current status, production-log entry and unresolved evidence/rights/language/compliance issues.

Production status sequence:

```text
research_done → brief_approved → kf_in_progress → kf_approved
→ video_in_progress → film_qc → pitch_sent
```

Do not set `pitch_sent` unless an actual owner-approved send has occurred outside this production task.

## 4. Binding gates and caveats

- **No automatic production approval.** At capture the Belgium dossiers are research handoffs; the current dossier header remains authoritative. The owner sets `brief_approved`.
- **Financial verification:** verify every figure against CBSO annual accounts before any send. Do not convert unverified figures into page or email claims.
- **Identity and website gaps:** unresolved website-access failures remain open checks. Requalify Autopolis's stale identity before any creative or outreach work.
- **Language:** follow each dossier's `lang_pitch`; obtain native-speaker review before outreach where applicable.
- **Compliance:** verify the consolidated Belgian outreach-law text before the first send, including sender identification and a simple, free opt-out. Apply sector-specific alcohol and financial-promotion review where relevant.
- **Duplicates:** repository screening does not replace the private server-list check. Run `dupcheck.py --server-list` on the outreach machine before the first email.
- **Privacy:** no personal data in the repository. Personal contacts belong only in the approved private server store after owner authorisation.
- **Rights and disclosure:** use official imagery, complete the rights review, retain the concept-film end card and apply the required AI disclosure.
- **No external action:** do not send emails, deploy pages, publish generated films or merge production branches without explicit owner approval.

## 5. Brain-map node

```text
BIG DOGMA
└── Prospect production
    └── Belgium — complete Stage 1–5 research handoff
        ├── Country rules: BE_PILOT.md
        ├── Production contract: prospects/README.md
        ├── Queue: index.json (priority → fit_score)
        ├── Dossiers: 22 Belgian company files across 10 sectors
        ├── Creative rules: SHOWCASE_CONCEPTS_2026-12-01.md
        └── Gates: owner brief approval → official-image keyframes
            → keyframe approval → video/QC → draft page/email
            → verification/private duplicate check → owner send approval
```
