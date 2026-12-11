# United Kingdom prospect research — closed register

> Country: United Kingdom (`GB`)  
> Research closed: **2026-12-11**  
> Status: **5 ACTIVE_RESEARCH · 10 HOLD · 2 DROP** among the 17 opened dossiers.  
> Production/outreach status: **no candidate is send-ready; no candidate has owner brief approval.**

This register replaces the legacy pilot. The earlier file used inferred triggers, unverified revenue ranges and obsolete ownership/listing claims. Those claims are not carried forward. A repository-side clean result is not private-server clearance.

## 1. Market screen

- **Primary/pitch language:** English (UK spelling). `lang_pitch: en` for every active dossier.
- **Pricing:** `region_pricing: west`; use the canonical `offer/catalog.json` package definitions. No unsupported local-production price comparison is used.
- **Discovery method:** sector screen → named discovery pool → exact legal entity → dated Gate 1 trigger → filed/official financial evidence → website/video/paid audit → explicit decision. The discovery pool is not a dossier quota.
- **Primary financial source:** Companies House company profiles and latest filed accounts. Press figures are labelled separately and never promoted to official-filing status.
- **Current trigger window:** dated event within the previous six months, or launch within the next six months, measured on 2026-12-11. P1 additionally requires a trigger within 90 days and score 8+.
- **Scoring:** trigger 0–3 + visual hero 0–2 + video gap 0–2 + budget signal 0–2 + reachability 0–1; deduct 2 for evidenced ad-rule friction or an in-house studio where applicable.
- **Negative-evidence rule:** an empty search, timeout, HTTP 403, inaccessible ad library or partial extraction is not evidence that a trigger, video or advertisement does not exist.

## 2. Sector screen

| Sector | Visual potential | Trigger availability | Rule friction | Close-out treatment |
|---|---|---|---|---|
| Automotive retail | High | Dealership openings and franchise launches | Manufacturer/IP approvals | Keep only with a specific dated site/model event |
| Furniture/design retail | High | Collections, limited editions and stores | Design/archive IP | Keep only with a dated hero product or opening |
| Luxury D2C/editorial | High | Drops and editorial activations | Image/likeness and claims | Keep only with current dated activation and exact SKU route |
| Jewellery/luxury experience | High | Collections, boutiques and experiences | Product/partner IP | Keep; awards alone must connect to a filmable current story |
| Premium food/gifting/retail | High | Seasonal installations, stores and products | Product/food claims | Keep only when the exact date and current season are evidenced |
| Hotels/hospitality | High | Openings and material refurbishments | Property/entity mapping | HOLD where only recurring seasonal programming exists |
| Alcohol | High | Releases and visitor experiences | CAP/BCAP and responsible-marketing friction | Conditional; no active candidate this round |
| Off-plan real estate | High at project level | Project launches | Entity/project/CGI mapping | Reopen only at exact project level |
| Pharma/medical and abstract financial services | Low or high-friction | Not pursued | High | Excluded from this wave |

## 3. UK electronic-marketing operating rule

The UK route is narrower than the legacy register suggested:

1. **PECR corporate-subscriber rule:** marketing email to a corporate subscriber does not require prior PECR consent in the same way as email to an individual subscriber. This does not remove UK GDPR, identity, opt-out or suppression obligations.
2. **Individual subscribers:** sole traders and some partnerships require a separate analysis; do not assume the corporate-subscriber route applies. Prior consent or a valid soft opt-in must be evidenced where required.
3. **Lawful basis:** document the UK GDPR lawful basis separately from PECR. Legitimate interests is not a blanket exemption and requires the appropriate assessment and balancing.
4. **Message requirements:** identify the sender, provide a valid simple opt-out and honour objections. Maintain suppression so an opted-out recipient is not contacted again.
5. **Forms/social routes:** do not assume a website contact form, LinkedIn or another direct-message route is outside electronic-marketing rules. Each proposed channel needs its own review.
6. **Binding send gates:** exact legal form and recipient role, lawful basis, repository duplicate check, private `--server-list` and `--sent-log` checks, owner approval, approved brief/page/assets, and current suppression review.
7. **No sending from research:** every `outreach_status` remains draft-only or disabled. Only the owner can move a qualified dossier to `brief_approved`.

Official starting point: ICO direct-marketing and PECR guidance, `https://ico.org.uk/for-organisations/direct-marketing-and-privacy-and-electronic-communications/`.

## 4. ACTIVE_RESEARCH handoff queue

Work order follows `priority`, then descending `fit_score`; where scores tie, the register order is not an owner approval sequence.

| Dossier | Exact entity | Trigger | Tier | Score | Package | Immediate handoff blockers |
|---|---|---|---|---|---|---|
| `automotive/GB-automotive-lookers.md` | Lookers Limited, `00111876` | Battersea Omoda/Jaecoo formal launch reported 7 Dec 2026 for Jan 2027 | B | 8/P1 | king | Reconfirm launch; private duplicates; owner brief; site/OEM asset permission |
| `food_drink/GB-food_drink-fortnum-mason.md` | Fortnum & Mason Public Limited Company, `00084909` | Official Christmas-windows making-of published 3 Nov 2026 | B | 8/P1 | king | Revalidate season; private duplicates; owner brief; window/artist asset permission |
| `jewellery/GB-jewellery-boodles.md` | Boodle & Dunthorne Limited, `00472968` | Walpole Best Luxury Experience award dated 9 Nov 2026; current Townhouse context | B | 8/P1 | king | Check existing Townhouse coverage; private duplicates; owner brief; interior/product permission |
| `furniture/GB-furniture-heals.md` | Heal's (1810) Limited, `12111617` | Owl Cabinet available 6 Aug / 1 Sep 2026 | C | 6/P2 | knight | Revalidate limited availability; private duplicates; owner brief; exact product-image permission |
| `consumer/GB-consumer-bluebella.md` | Blue Bella Ltd, `05566892` | Modern Sensuality editorial dated 7 Dec 2026 | C | 6/P2 | knight | Select exact SKU; private duplicates; owner brief; product/likeness permission and brand-safety review |

### Required negative signals retained

- **Lookers:** FY2025 gross profit fell 2.9%, aftersales revenue fell 5.0%, and structural changes/closures and margin pressure remain relevant despite statutory PBT growth.
- **Fortnum & Mason:** 5% revenue growth is not tier-A hyper-growth; consumer, cost, supply-chain, cyber and product-safety risks remain.
- **Boodles:** FY2025 operating profit and profit after tax declined despite 19% revenue growth; partner concentration and FX/gemstone exposure remain.
- **Heal's:** FY2025 turnover declined approximately 3% and gross margin fell from 51.5% to 50.8%, despite improved operating profit and EBITDA.
- **Bluebella:** latest filed group turnover was broadly flat/down slightly, adjusted EBITDA moved into loss, loss increased, and cash/net assets declined. Double-digit e-commerce growth does not erase those figures.

## 5. HOLD decisions — opened dossiers

| Dossier | Decision | Binding reason | Reopen evidence required |
|---|---|---|---|
| `automotive/GB-automotive-sytner.md` | HOLD | Legacy EV/site triggers not revalidated | Exact current launch/opening, current accounts and fresh marketing audit |
| `consumer/GB-consumer-body-shop.md` | HOLD | Current UK entity/perimeter and fresh trigger unresolved | Exact entity, post-restructuring scope, current launch and financials |
| `food_drink/GB-food_drink-adnams.md` | HOLD | Inferred export/tourism trigger; alcohol friction | Dated release/opening, exact entity/accounts and compliant treatment |
| `food_drink/GB-food_drink-cotswolds-distillery.md` | HOLD | Inferred maturation/export trigger; alcohol friction | Dated release, exact entity/accounts and responsible-marketing plan |
| `food_drink/GB-food_drink-hotel-chocolat.md` | HOLD | Fresh trigger and current post-acquisition scope unresolved | Exact entity, current launch and comparable financial evidence |
| `food_drink/GB-food_drink-masons-gin.md` | HOLD | No current launch/growth/budget evidence; alcohol friction | Exact entity, fresh release/opening and official growth evidence |
| `hotels/GB-hotels-bulgari.md` | HOLD | No dated London-specific launch; entity/financial scope unresolved | Property-specific trigger and exact UK entity/accounts |
| `hotels/GB-hotels-canary-riverside.md` | HOLD | Inferred residence/property trigger; entity scope unresolved | Current launch and separate hotel/residence entity mapping |
| `jewellery/GB-jewellery-asprey.md` | HOLD | Heritage is not a trigger; current launch and financials unresolved | Dated collection/boutique event and exact entity/accounts |
| `real_estate/GB-real_estate-berkeley.md` | HOLD | Combined group/brand record lacks one exact project/entity trigger | Project-level launch, marketing entity and approved CGI |

HOLD records contain nine sections for audit continuity but deliberately contain no film concept or outreach draft. They are excluded from the active work queue.

## 6. DROP decisions

| Dossier | Decision | Reason |
|---|---|---|
| `automotive/GB-automotive-pendragon.md` | DROP | The legacy standalone dealership-network prospect no longer matches the post-Lithia operating perimeter. Any future opportunity requires a newly scoped entity and trigger. |
| `hotels/GB-hotels-ace-hotel.md` | DROP | Ace Hotel London permanently closed in September 2024; it is not a current property prospect. |

DROP records remain only as duplicate-prevention/audit records. No production or outreach is permitted.

## 7. Other named discovery-pool candidates — closed at discovery

These names appeared in the legacy long list but did not receive a corrected nine-section dossier. They are not active and must not enter an outreach list.

| Name | Decision | Reason |
|---|---|---|
| Barratt / Taylor Wimpey | HOLD at discovery | Combined legacy reference is not an exact current project/entity trigger |
| Plymouth Gin | HOLD at discovery | No current dated company-specific trigger established; alcohol friction |
| Sacred Spirits | HOLD at discovery | No current dated company-specific trigger established; alcohol friction |
| Blacks Outdoor Retail | HOLD at discovery | Generic seasonal-kit rationale does not meet Gate 1 |
| Argos / Sainsbury's Habitat | DROP for this wave | Legacy combined prospect is not an exact entity/project with a evidenced visual-hero trigger |
| Major banks, telecoms, pharma, supermarkets and oil/gas named in the legacy exclusion note | DROP for this wave | Sector/exclusion decision only; not individually qualified companies or dossiers |

No unreviewed name may be treated as approved merely because it appeared in the old discovery list.

## 8. Production and asset handoff rules

1. `ACTIVE_RESEARCH` means research complete only. It does not imply `brief_approved`, keyframe approval, page generation or outreach approval.
2. Section 7 in each active dossier is the production starting point. Follow `VIDEO_STANDARD_PRACTICE.md` and the showcase concept rules.
3. Product-specific keyframes require official imagery through approved image-edit routes. Official URLs are research references, not reuse permission.
4. Do not draw a real vehicle, furniture item, jewellery piece, lingerie SKU, window installation or Townhouse interior from imagination.
5. Logos, claims and readable text are added in post only from authorised copy/artwork. Preserve the concept-film end card and AI disclosure.
6. The user-authorised generic-asset exception permits original unbranded previsualisation only when clearly labelled generic. It cannot be substituted for a prospect's actual product or premises.
7. Personal contacts are excluded. If the owner later authorises private contact storage, it belongs only in the private server store, never in these dossiers or generated pages.
8. Revalidate time-sensitive launches, seasonal displays and product availability immediately before proposed use.

## 9. Outreach-draft status

The five active dossiers contain a subject and three-sentence opener for owner review only. They are **not approved drafts for sending**. Before any first email run on the outreach machine:

```bash
python3 dupcheck.py --server-list /path/recipients.json --sent-log /path/sent.log
```

A zero repository-side duplicate result does not satisfy this private check. No send, follow-up, page publication or social/contact-form message is authorised by this register.

## 10. Primary sources and audit limitations

- Companies House filing histories: Lookers `00111876`; Heal's `12111617`; Blue Bella `05566892`; Fortnum & Mason `00084909`; Boodle & Dunthorne `00472968`; Sytner `02883766`.
- Lookers trigger: Motor Trader Lookers index, `https://www.motortrader.com/tag/lookers`, 7 December 2026; trade press.
- Heal's trigger and product references: `https://www.heals.com/pages/the-owl-cabinet`.
- Bluebella trigger: `https://www.bluebella.com/pages/bb-world`, 7 December 2026 item.
- Fortnum & Mason trigger: official film `https://www.youtube.com/watch?v=xIVgwc43Rtg`, 3 November 2026; campaign page `https://www.fortnumandmason.com/stories/christmas-windows-2026`.
- Boodles trigger: Walpole official winners report `https://www.thewalpole.co.uk/news/all-the-winners-at-the-british-luxury-awards-2026`, 9 November 2026; Boodles journal and official channel.
- Ace Hotel closure: public closure announcement/reporting; closed September 2024.
- Pendragon transaction: official/company reporting of the completed Lithia acquisition in February 2024.
- Paid-media status remains unknown where Meta/Google libraries could not be accessed. Fast checks and empty search results were not converted into “no ads.”
- Scanned Companies House PDFs were OCRed for research. Ambiguous figures require visual filing verification before external publication; the figures used in active dossiers were reconciled to the extracted accounts and carry year/scope labels.
