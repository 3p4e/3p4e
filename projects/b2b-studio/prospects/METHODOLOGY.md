# Prospect research methodology: BIG DOGMA · AI STUDIO | MK

Version 1.1, 13 Dec 2026. First applied to the Belgium pilot (`prospects/*/BE-*.md`, `_regions/BE_PILOT.md`); expanded for learning, children’s storytelling and scientific visualisation.

## 0. Why a method, and what it fixes

About 690 cold e-mails had gone out by 6–7 Dec. The research behind them was mostly wide: rankings, the largest companies, one
trigger each. Replies came mainly from insurance. The weak points were:

- Companies were picked because they were big or growing, not because they had **a reason to need a film now**.
- Many targets (big pharma, steel, oil, automotive suppliers) cannot buy a concept film. Their ad rules forbid it, they have no
  consumer-facing product, or their spend sits with a global agency.
- There was no feedback loop: reply data per sector was never fed back into which sectors to research next.

The method below turns research into a funnel: **market → sector → company → film brief**. Each stage has explicit gates, and a
company that fails a gate is dropped early, before deep research is spent on it.

## 1. What we sell, and therefore whom we look for (the ideal customer profile)

BIG DOGMA makes cinematic AI films **without a shoot**, 7–10 days after keyframe approval, at 1–5 % of a production-house price.
That is valuable when **all three** of these are true:

1. **Visual hero:** there is a product, place, mechanism, system or idea that can carry a film: a car, yacht, building,
   bottle, device, resort, food item, story world, curriculum concept, mechanical process or biological system. A pure B2B
   service with nothing to show is weak (exception: a properly evidenced explainer).
2. **Content demand outruns budget or time:** frequent launches, many SKUs or markets, seasonal campaigns, a lean marketing team,
   or a product that does not exist physically yet (off-plan property, a pre-launch device).
3. **We can legally and credibly show it:** the claims stay out of regulated territory, product images are available, and the film
   style suits the brand (premium and imaginative, not documentary).

### 1.1 Company types that fit (ranked by evidence so far)

| Rank | Type | Why | Evidence |
|---|---|---|---|
| 1 | Insurers and bancassurance, especially new products or brand refreshes | Abstract product; a film is the only way to show it | Replies received (Alliance, Dunav) |
| 2 | Off-plan real-estate developers and resorts | Selling what is not built yet; renders exist | Strongest wave-1 interest, developer film set |
| 3 | New car / EV brands, importers and dealers | Many models, frequent launches, localisation | Foton, Dongfeng, Omoda/Jaecoo |
| 4 | Exporting consumer-product makers launching in new markets (e-bikes, home energy, robotics, beauty) | Launch cadence, many markets, often no local film partner | Dyness, NIU, Mammotion |
| 5 | Hotels, spas and boutique hotel groups opening new sites | Seasonal, visual, booking-driven | Terme Olimia, Domes |
| 6 | Premium food, drink and confectionery exporters | Hero product, gifting seasons | Tikveš, Amrut (watch the alcohol rules) |
| 7 | LED/display makers and venues with screens | Need content for the screens they sell | LED package exists |
| 8 | Education providers, publishers, curriculum platforms and children’s IP owners | Teaching sequences, story adaptations, programme launches and all-age learning | New offer taxonomy; commission and rights evidence required |
| 9 | Engineering, science, chemistry, biology and anatomy communicators | Mechanisms and systems that are difficult to film or understand from static diagrams | New offer taxonomy; subject-matter review required |

### 1.1a Expanded learning and scientific offer map

Keep one dossier per exact commercial entity and opportunity. Do not duplicate a company merely because it could buy several
offers. Use `sector: "education"` for schools, universities, tutoring, education publishers, curriculum platforms and children’s
learning IP. Keep engineering or science companies in their commercial sector and add the optional learning/science metadata to
the relevant opportunity. Full offer definitions and production controls are in `education/_OFFER_TAXONOMY.md` and
`education/_PRODUCTION_SOP.md`.

| Offer ID | Addressable buyer and deliverable | Non-negotiable gate |
|---|---|---|
| `curriculum_explainer` | A curriculum-aligned concept, process or worked explanation | Named learning objective and curriculum/source provenance |
| `childrens_story` | Animated adaptation of a story for children | Story, character and illustration rights; safeguarding |
| `mechanical_simulation` | Machine motion, assembly, forces or engineering sequence | Engineering source and qualified technical review |
| `scientific_process` | Evidence-bound visual explanation of a scientific process | Scientific source and reviewer scoped to the subject |
| `chemistry_visualisation` | Particles, reaction sequence or molecular interaction | No invented mechanism, stoichiometry, conditions or safety claim |
| `biological_interaction` | Cells, organisms, ecosystems or physiological interactions | Scale/state distinctions and biological expert review |
| `anatomy_visualisation` | Structures, spatial relationships or physiological motion | Anatomical expert review; no diagnosis, efficacy or treatment claim |
| `teacher_training` | Classroom/training sequence, instructions or professional learning | Pedagogical review and accessibility |
| `institutional_recruitment` | Programme, campus, course or institutional launch film | Dated commercial trigger; no learning-outcome guarantee |

Age bands are `early_childhood`, `primary`, `lower_secondary`, `upper_secondary`, `higher_education`, `adult` and `all_ages`.
An education/science dossier may begin with `unknown`, `pending` or `required_unassigned` review states, but it may not enter
`brief_approved` until every applicable right, review and safeguarding gate is cleared. Scientific-looking imagery is not evidence:
all mechanisms, labels, causal sequences and learning claims need cited sources and scoped review. Use `recommended_package:
"custom"` with a quote-only brief for these offers until scope, reviewer effort, rights and localisation are known; the existing
`explain` package remains for ordinary product/service explainers only.

### 1.2 Company types to exclude or deprioritise

- **Prescription pharma and medical devices with efficacy messaging.** Directive 2001/83/EC Title VIII restricts advertising, and the
  budget often sits with global agencies. Consumer promotion remains excluded. Separately scoped employer branding, corporate
  communication or non-promotional education/scientific visualisation may be researched only with exact entity, audience,
  jurisdiction, claims and expert-review gates; it is never authorised by this research category alone.
- **Heavy industry, commodity, oil and B2B suppliers with no visual product** (steel, cement, wiring harnesses): low film demand.
- **Global brands with in-house studios or retained global agencies** (tier A at the very top). Pitch only through a local
  subsidiary with its own budget, and only with a pilot offer.
- **Companies in insolvency or restructuring**, or with a negative trigger (layoffs, recall).
- **Alcohol in a market with a strict advertising regime**, unless the angle is tourism, export or corporate.

## 2. The research funnel

### Stage 1: market screen (once per country, about 1 hour)
Output: the `_regions/<COUNTRY>_PILOT.md` section "Market screen".

1. **Languages and pitch language.** Belgium: NL in Flanders, FR in Wallonia, FR/NL/EN in Brussels, DE in the East Cantons.
2. **Outreach law.** Check whether cold B2B e-mail is allowed and under what conditions (ePrivacy Directive 2002/58/EC Art. 13 as
   transposed nationally, and GDPR legitimate interest, Art. 6(1)(f) and Recital 47), plus the AI Act transparency duty for
   AI-generated content (Regulation (EU) 2024/1689 Art. 50).
3. **Price region and price perception.** What a local production house charges for a 30 s film. This sets our anchor.
4. **Growth data sources.** The national filings register, fastest-growing rankings, funding trackers and the stock exchange.
5. **Sector screen.** Score each candidate sector 0–3 on five criteria; keep the top 5–7 sectors:

| Criterion | 0 | 3 |
|---|---|---|
| Visual hero | none | a strong physical or aspirational product |
| Launch / content frequency | yearly | monthly or more |
| Local growth momentum | shrinking | many fast-growing firms |
| Ad-rule freedom | heavily restricted | free |
| Our proof (films live, replies) | none | live films plus replies |

### Stage 2: long list (20–40 companies per country)
Sources, in this order:
1. **Growth rankings:** national "gazelle" lists, the Deloitte Technology Fast 50, FT1000 Europe's Fastest-Growing Companies.
2. **Trigger discovery:** prioritise dated launches and changes from the last 90 days. A precisely dated, confirmed future launch may
   also qualify. Older news is background only, never a current P1 trigger.
3. **Sector associations and trade fairs**, from the exhibitor lists of the next 6 months.
4. **Filings** to confirm size and growth (Belgium: the National Bank's Central Balance Sheet Office; the KBO/BCE register for identity).

Gate 1 (keep a company only if all are true): it is in a top sector or has a separately evidenced addressable new offer; it has
a dated trigger in the last 90 days or a precisely dated confirmed future launch; it is not in the inventory
(`INVENTORY_PITCHED_2026-12-07.md` plus the server list); it is not in an exclusion class (§1.2). Education/science candidates
also need a plausible rights route and reviewer route; missing routes mean HOLD, not an invented clearance.

### Stage 3: short list and growth tier (10–16 companies)
Assign the tier from evidence:
- **A:** revenue growth ≥ 30 %/yr over 3 years, a gazelle or Fast 50 listing, or high margin together with a big launch pipeline.
- **B:** 10–30 % growth or clear expansion (new markets, plants, models).
- **C:** a growing regional leader with an owner-run decision.

Keep a mix of about 30 % A, 40 % B and 30 % C. **A** gives logos and budget, **B** gives the most deals, **C** gives the fastest
yes and retainers.

### Stage 4: deep dossier (one per company, template `_TEMPLATE_COMPANY.md`)
Research checklist, in this order. Stop and drop the company if a red flag appears.

| # | Look at | What to extract | Red flag |
|---|---|---|---|
| 1 | Their website: home, about, products, news, careers | Products, markets, languages, tone, brand colours, last news date, official images for keyframes | Site stale for over 12 months |
| 2 | Filings and rankings | Revenue and profit for 3 years, headcount, growth, ownership | Losses with cuts, insolvency |
| 3 | Video audit: YouTube, Instagram, TikTok, LinkedIn, the site's hero | What video they publish, how often, how good, which formats are missing (9:16, localised) | A strong in-house video team posting weekly |
| 4 | Ad activity: Meta Ad Library, Google Ads Transparency | Do they run paid video? Which markets? | None (a weak budget signal, not a block) |
| 5 | Trigger | Dated event plus our film angle | No trigger: P3 only |
| 6 | Buying committee | Roles only (marketing head, brand manager, export manager, owner-CEO for C), agency of record if public | Global agency on retainer: pitch a pilot |
| 7 | Compliance | Sector ad rules, claims we must not make, IP and image permission | Showing the product needs a licence they will not give |
| 8 | Film brief | Concept, shot list, palette, reference image URLs | No usable official imagery |

### Stage 5: fit score and priority
Score (0–10) = trigger (0–3) + visual hero (0–2) + video gap (0–2) + budget signal (0–2) + reachability (0–1).
Subtract 2 for ad-rule friction or an in-house studio.

- **P1:** score 8 or more and a trigger within 90 days. Make the film and pitch this week.
- **P2:** score 6–7. Pitch with sector example films this month.
- **P3:** the rest. Nurture with content only.

### Stage 6: the feedback loop (the step that was missing)
Every 2 weeks, take from the server (counts only, no personal data in the repo): e-mails sent, opens, page views and replies **per
sector, per country and per tier**. Re-weight the "Our proof" criterion in Stage 1 from those numbers. Drop any sector with zero
replies after 40 or more sends. Double the effort on any sector whose reply rate is above 5 %.

## 3. Quality rules (carried over from the README)
- Every figure has a year, a source and a confidence mark: ✅ official, ⚠️ press, ❓ estimate. Never invent a number.
- No personal data in the repo: roles only. Personal contacts go only to the private server store.
- Film briefs follow the showcase creative rules: the product is the hero, there are no invented products, no generated text, and
  the film ends on the concept-film card.
- Nothing is sent without the owner's approval.

## References
1. Regulation (EU) 2016/679 (General Data Protection Regulation), Art. 6(1)(f) and Recital 47. OJ L 119, 4.5.2016, p. 1–88. https://eur-lex.europa.eu/eli/reg/2016/679/oj
2. Directive 2002/58/EC (Directive on privacy and electronic communications), Art. 13 (unsolicited communications). OJ L 201, 31.7.2002, p. 37–47. https://eur-lex.europa.eu/eli/dir/2002/58/oj
3. Regulation (EU) 2024/1689 (Artificial Intelligence Act), Art. 50 (transparency obligations for AI-generated content). OJ L, 12.7.2024. https://eur-lex.europa.eu/eli/reg/2024/1689/oj
4. Directive 2001/83/EC (Community code relating to medicinal products for human use), Title VIII, Art. 86–100 (advertising). OJ L 311, 28.11.2001, p. 67–128. https://eur-lex.europa.eu/eli/dir/2001/83/oj
5. Belgium, Code of Economic Law, Book XII (law of the electronic economy), Art. XII.13, and the Royal Decree of 4 April 2003 regulating advertising by e-mail (exceptions for legal persons using impersonal addresses). FPS Economy. https://economie.fgov.be (check the current consolidated text before any send)
6. National Bank of Belgium, Central Balance Sheet Office: filed annual accounts. https://consult.cbso.nbb.be
7. FPS Economy: Crossroads Bank for Enterprises (KBO/BCE) public search. https://kbopub.economie.fgov.be
8. Repository evidence: `docs/LOG_2026-12-04.md` §2, `docs/LOG_2026-12-05.md` §1 and §8, `leads_research/LEADS_2026-12-01_europe.md` (replies by sector), `leads_research/SHOWCASE_CONCEPTS_2026-12-01.md` (creative rules).
