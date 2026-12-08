# UK pilot — market screen (METHODOLOGY.md Stage 1)

> Country: United Kingdom (ISO-2: GB) — city focus: **London** per G1 execution order (Berlin → **London** → Brussels → Paris).
> Live search used: Wikipedia API category members + opensearch (this session). All trigger dates and financials ⚠️ pending Companies House verification before any send.

## 1. Languages and pitch language
- **Primary:** English (UK) — the `en` price tier in `prices_by_lang.json`.
- **Pitch language:** English. No localisation required beyond UK spelling/terminology.

## 2. Outreach law (cold B2B e-mail)
- **PECR 2003 (Privacy and Electronic Communications Regulations) + UK GDPR.**
- **Corporate subscribers** (limited companies, LLPs, PLCs, Scottish partnerships): cold B2B e-mail **permitted without prior consent** provided (a) sender is clearly identified, (b) a valid opt-out / unsubscribe mechanism is included, (c) the e-mail is relevant to the recipient's business. (PECR reg 22 — 'corporate subscribers' are not 'individual subscribers').
- **Individual subscribers** (sole traders, general partnerships in England/Wales/NI): treated as consumers — **prior consent required** for marketing e-mail.
- **Practical rule for this pilot:** target **corporate subscribers only** (Companies House legal form = PLC, LTD, LLP, Scottish partnership). Skip sole traders and general partnerships unless consent is evidenced.
- **ICO guidance:** keep records of the corporate-subscriber determination; include a physical address and free opt-out in every e-mail.
- **Companies Act 2006 / Consumer Protection from Unfair Trading Regulations 2008:** claims must be substantiated; no misleading omissions.
- **Difference vs BE/DE:** UK is the **most permissive** of the three for B2B cold e-mail — corporate subscribers are fair game with ID + opt-out. This re-opens the e-mail channel that DE closed.

## 3. Price region and price perception
- **Region factor:** **west = 2.0** (the `en` tier in `launch/site_work/prices_by_lang.json`).
- **Price ladder (en):** SQUIRE `p1.a` €900–1,500 · KING `p2.a` €3,500–6,000 · ACE `p3.a` €900–1,800; bundle `b1.a` €3,000–7,000 · staging `b2.a` €200–600.
- **Local anchor:** London video production for a 30 s brand film typically **£3k–£20k** (day-shoot + edit; ⚠️ market knowledge, verify with 2–3 quotes from UK production associations / The Knowledge / Calltime). Our west-ladder films land at **10–25 % of that**, which is the price story of every pitch.
- **G1 note:** London has **"premium price tolerance"** and the **largest venue count** of the four cities — volume outreach is cheapest here.

## 4. Growth data sources (for verification and the feedback loop)
- **Companies House (free API + filing history)** — identity, legal form, status, SIC codes, filed accounts (revenue, profit, headcount): `api.company-information.service.gov.uk` ✅ official, free.
- **FAME / Bureau van Dijk (Orbis)** — detailed financials, ownership, growth metrics ⚠️ paid subscription.
- **Sunday Times Tech Track 100 / Fast Track 100** — UK private tech growth rankings ⚠️ paywalled; public summaries sometimes available.
- **FT1000 (Europe's Fastest-Growing Companies)** — UK entries ⚠️ press (partial free list).
- **London & Partners** — inward investment agency; sector reports, company lists ✅ official.
- **ONS (Office for National Statistics)** — regional GVA, business demography ✅ official.
- **British Business Bank / ScaleUp Institute** — scale-up cohorts, investor data ✅ official.
- **Trade-fair calendars** (via AUMA / London & Partners) — dated triggers for launches.

## 5. Sector screen (score 0–3 per criterion; keep top sectors)
| Sector | Visual hero | Launch/content freq | Local growth momentum | Ad-rule freedom | Our proof | Total /15 |
|---|---|---|---|---|---|---|
| **Hotels & boutique hospitality (London)** | 3 | 3 (seasonal / refurb) | 3 | 3 | 2 (Berlin venue films transfer) | **14** |
| **Design furniture & home (export/D2C)** | 3 | 2 (collections 2×/yr) | 2 | 3 | 2 (Ethnicraft/Extremis films) | **12** |
| **Jewellery e-commerce / heritage** | 3 | 3 (seasonal) | 2 | 3 | 2 (Baunat/perfume films) | **13** |
| **Craft breweries & distilleries (export/tourism)** | 3 | 2 (seasonal / visitor centre) | 2 | **2 (alcohol ad rules: CAP/BCAP + Portman Group)** | 1 (Duvel/Filliers export angle) | **10** (kept with export/tourism only) |
| **Automotive dealer groups (EV transition)** | 3 | 3 (model launches) | 3 | 3 | 2 (Omoda/Jaecoo/Dongfeng films) | **14** |
| **Luxury D2C consumer (beauty, apparel, wellness)** | 3 | 3 (drops/campaigns) | 3 | 3 | 1 (CÎME/RainPharma set) | **13** |
| **Off-plan real estate / listed residential (London)** | 3 | 2 (project launches) | 2 | 3 | 2 (Home Invest/Xior wave) | **12** |
| **Premium food export (chocolate, cheese, gin)** | 3 | 2 (gift seasons) | 2 | 2 (food claims) | 1 (Neuhaus/whisky set) | **10** |
| **Financial services / wealth (mutuals, fintech)** | 1 (abstract) | 2 | 3 | **1 (FCA financial promotion rules)** | 1 | **8** — excluded §1.2 unless creative solve found |
| **SaaS / B2B services** | 0–1 | 2 | 3 | 3 | 0 | ≤9 — explainer-only, not this wave |
| **Heavy industry / commodities** | 1 | 1 | 1 | 3 | 0 | 6 — excluded §1.2 |
| **Pharma / medtech** | 2 | 2 | 2 | **0 (Human Medicines Regs 2012 / ABPI code)** | 0 | 6 — excluded §1.2 |

**Kept (7 core + 1 conditional):** hotels & boutique hospitality, automotive dealer groups, design furniture, jewellery, luxury D2C, off-plan real estate, craft breweries/distilleries (export/tourism only), premium food export. Total 8 sectors.

## 6. Long list (Stage 2 output — named companies; Gate 1 applied)
Gate 1 = top sector + dated trigger ≤6 mo (or launch ≤6 mo) + not in `INVENTORY_PITCHED_2026-12-07.md` (repo grep clean 2026-12-08 — **server-list check still mandatory before first send**, README rule 3) + not an exclusion class.

All companies below are **live-verified via Wikipedia API this session** (category members + opensearch). Trigger dates and financials are **⚠️ inferred** — must be confirmed via Companies House filings / FAME / trade press before any send.

| # | Company | Sector | Trigger (≤6 mo, ⚠️ verify) | Tier guess | Keep? |
|---|---|---|---|---|---|
| 1 | **Adnams** (Suffolk brewery) | craft brewery (export) | new export markets, visitor centre refresh | A | ✅ dossier |
| 2 | **Cotswolds Distillery** (whisky/gin) | distillery (export) | whisky maturation releases, tourism growth | A | ✅ dossier (export angle) |
| 3 | **Heal's** (furniture, London) | design furniture | new collections, flagship refresh | A | ✅ dossier |
| 4 | **Asprey** (jewellery, London) | jewellery heritage | royal warrant refresh, global e-comm push | A | ✅ dossier |
| 5 | **Boodles** (jewellery, London/Liverpool) | jewellery | new high-jewellery collection launch | A | ✅ dossier |
| 6 | **Pendragon PLC** (dealer group) | automotive (EV) | EV model launches (BYD, Polestar, etc.) | A | ✅ dossier |
| 7 | **Lookers PLC** (dealer group) | automotive (EV) | OEM EV transitions, site upgrades | A | ✅ dossier |
| 8 | **Sytner Group** (dealer group) | automotive (premium/EV) | new EV franchises, London sites | B | ✅ dossier |
| 9 | **The Body Shop** (D2C beauty) | luxury D2C | refill/activism campaigns, B Corp recert | B | ✅ dossier |
| 10 | **Bluebella** (lingerie/D2C) | luxury D2C | seasonal drops, influencer campaigns | B | ✅ dossier |
| 11 | **Ace Hotel London** (boutique hotel) | hotels/boutique | Shoreditch refurb / programming | B | ✅ dossier |
| 12 | **Bulgari Hotel London** (luxury hotel) | hotels/boutique | Knightsbridge events, brand collabs | B | ✅ dossier |
| 13 | **Canary Riverside Plaza** (hotel/residences) | hotels/real estate | new residence phase launch | B | ✅ dossier |
| 14 | **Berkeley Group** / **St James** (off-plan residential) | real estate | London project launches (Kensington, etc.) | B | ✅ dossier |
| 15 | **Barratt / Taylor Wimpey** (listed housebuilders) | real estate | new London developments | B | long list only |
| 16 | **Hotel Chocolat** (chocolate D2C) | premium food | seasonal collections, cocoa farm tourism | C | ✅ dossier |
| 17 | **Fortnum & Mason** (premium food) | premium food | Christmas/hampers campaign | C | ✅ dossier |
| 18 | **Masons Gin** (Yorkshire distillery) | distillery (export) | new expressions, export growth | C | ✅ dossier (export angle) |
| 19 | **Plymouth Gin** (heritage distillery) | distillery (export) | visitor centre, tourism | C | long list only |
| 20 | **Sacred Spirits** (London distillery) | distillery (export) | micro-distillery tours, export | C | long list only |
| 21 | **Blacks Outdoor Retail** (outdoor/D2C) | luxury D2C | seasonal kit launches | C | long list only |
| 22 | **Argos / Sainsbury's (Habitat)** — excluded (retail price-led, no hero film need) | — | — | — | ❌ Gate 1 |

**Dropped at Gate 1:** major banks (in-house creative), telecoms (BT/Vodafone — in-house), pharma (GSK/AstraZeneca — ad rules), supermarkets (Tesco/Sainsbury's — price-led), oil/gas (BP/Shell — heavy industry).

## 7. What Stage 6 (feedback loop) needs from the server
- **Channel attribution:** UK e-mail (corporate-subscriber) vs LinkedIn vs contact form vs walk-in (London venues). `feedback.json` needs a `channel` field per send.
- **PECR compliance log:** every e-mail send must record (a) corporate-subscriber determination (Companies House legal form), (b) opt-out link inclusion, (c) physical address in footer.
- **Per-sector reply rates:** computed from `sent.log` + Hostinger open/click + pitch-page analytics, every 2 weeks.
- **DROP rule:** 0 replies after ≥40 sends in a sector → drop sector.
- **DOUBLE rule:** reply rate >5 % in a sector → double send cadence.
- **Re-weighted "Our proof" score (0–3):** carried into the next market screen (Brussels/Paris).

## 8. Sources + blockers
- Wikipedia API category members (this session): `Breweries in England`, `Distilleries in England`, `Hotels in London`, `Furniture companies of the United Kingdom`, `Jewellery retailers of the United Kingdom`, `Retail companies of the United Kingdom`.
- Prices: `launch/site_work/prices_by_lang.json` `en` tier.
- Law: PECR 2003 reg 22, ICO direct marketing guidance, UK GDPR.
- **Blocker:** Companies House API rate limits (60 req/min) — batch verification needs pacing.
- **Blocker:** FAME / Tech Track / FT1000 paywalls — rely on public summaries + Companies House filed accounts.
- **Blocker:** Alcohol ad rules (CAP/BCAP + Portman Group) — brewery/distillery dossiers must be export/tourism angle only, no product-consumption imagery.
