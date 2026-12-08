# FR Pilot — France market screen (Stage 1)

> Date: 2026-12-08 · Order per `G1_LAUNCH_KIT_BER_LON_PAR_BRU.md`: Berlin → London → Brussels → **Paris**.
> Scope: Paris / Île-de-France first, then Lyon, Bordeaux, Champagne.
> Evidence basis: Wikipedia API (en + fr) and the CNIL prospecting page, fetched live this session. Companies flagged ❓ below still need a Kbis / Pappers / Infogreffe pull before any send.

## 1. Languages
- **French primary.** All outreach in French; formal "vous".
- **English** only for international groups with an English site (Kering, LVMH, Accor, public luxury groups).
- Pitch page: needs a **`lang=fr`** variant of `cut/sector_pitch.py` (not built yet — see §8).

## 2. Outreach law — cold B2B e-mail (verified at CNIL)
Source: CNIL, "La prospection commerciale par courrier électronique, SMS-MMS et automate d'appel", fetched 2026-12-08 (cnil.fr, HTTP 200). The CNIL page cites **Code des postes et des communications électroniques (CPCE), Art. L34-5** and **GDPR Art. 21 (right to object)**.

| Case | Rule |
|---|---|
| Individuals (B2C) | Prior consent required; pre-ticked boxes forbidden. |
| **Professionals (B2B)** | **Permitted without prior consent** when the message relates to the recipient's profession (CNIL example: software pitched to an IT director). On **legitimate interest** (GDPR Art. 6.1.f). |
| Duties (B2B) | 1. Inform the person, at collection or first use, that the address may be used for prospecting. 2. Give a **simple, free opt-out**, at collection and in **every send**. 3. Keep a suppression ("liste repoussoir") list. |
| Data from third parties | Must verify the person was informed and can object. |

**What this means for us:** the e-mail channel that Germany's UWG §7 closed is **open in France**, under the same conditions as Belgium's CEL Art. XII.13. We must log: source of address, date of notice, opt-out link in every send.

> Correction to earlier session note: my first draft cited "Code de commerce L.121-20-5". That was unverified and wrong. The correct base is CPCE L34-5 + GDPR Art. 21, per CNIL.

## 3. Price region
`prices_by_lang.json` → **west = 2.0** (`fr` tier): SQUIRE €900–1,500 · KING €3,500–6,000. Paris luxury houses pay agency rates of €15k–€100k for brand films (⚠️ estimate, no live source this session). Our 25 s silent films at 10–25 % of that anchor.

## 4. Growth data sources
| Source | Use | Access |
|---|---|---|
| **Pappers.fr** | Free company data, filings, Kbis equivalent | ✅ free, no key |
| **Infogreffe.fr** | Official Kbis extract | ✅ free search, paid doc |
| **INSEE Sirene** | Company register | ✅ free API |
| **Bpifrance / French Tech 120** | Growth lists | ⚠️ web |
| **FT1000 Europe (France filter)** | Growth ranking | ⚠️ paywalled |
| **Choiseul 100 / Challenges** | French growth rankings | ⚠️ paywalled |
| Trade fairs | VivaTech, Maison&Objet, SIHH/Watches & Wonders, Mondial de l'Auto, Vinitech, SIAL | dated triggers |

## 5. Sector screen (0–3 × 5 criteria)
Criteria: film need · budget fit · growth evidence · outreach legality · proof we have.

| Sector | Film | Budget | Growth | Legal | Proof | Total | Verdict |
|---|---|---|---|---|---|---|---|
| Luxury hospitality (palaces) | 3 | 3 | 2 | 3 | 2 | **13** | KEEP |
| Jewellery (Place Vendôme) | 3 | 3 | 2 | 3 | 2 | **13** | KEEP |
| Fashion maisons | 3 | 3 | 2 | 3 | 2 | **13** | KEEP |
| Beauty & fragrance | 3 | 2 | 2 | 3 | 2 | **12** | KEEP |
| Champagne & wine | 3 | 2 | 2 | 3 | 1 | **11** | KEEP (alcohol: export/tourism angle only, like DE/BE) |
| Luxury food (pâtisserie, épicerie) | 2 | 2 | 2 | 3 | 1 | **10** | KEEP |
| Automotive (French brands) | 2 | 3 | 1 | 3 | 1 | **10** | KEEP |
| Real estate / REITs | 2 | 2 | 2 | 3 | 1 | **10** | KEEP |
| Aerospace & defence | 1 | 3 | 2 | 3 | 0 | 9 | BENCH (compliance heavy) |
| Banking & insurance | 1 | 3 | 1 | 3 | 0 | 8 | BENCH (in-house studios) |
| Energy & utilities | 1 | 3 | 1 | 3 | 0 | 8 | BENCH |
| Pharma | 1 | 3 | 2 | 1 | 0 | 7 | DROP (ad rules) |

## 6. Long list (Wikipedia-verified names)
All names below returned a Wikipedia extract this session (en or fr). **Trigger dates are ⚠️ inferred** — no live press check yet; confirm via Pappers / company news before any send. Gate 1 (not in `INVENTORY_PITCHED_*`) run via `dupcheck.py` after dossiers exist.

### Hospitality — palace hotels (11)
| Company | Wiki | Note |
|---|---|---|
| Hôtel de Crillon (Rosewood) | fr ✅ | Place de la Concorde; Rosewood group |
| Le Bristol Paris | fr ✅ | One of Paris's 12 palaces |
| Le Meurice | en ✅ | Brunei-owned, 1st arr. |
| Plaza Athénée | en ✅ | Brunei-owned |
| Four Seasons Hotel George V | en ✅ | George V |
| The Peninsula Paris | en ✅ | Peninsula group |
| Mandarin Oriental, Paris | en ✅ | 135 rooms, opened 2011 |
| Shangri-La Paris | ❓ | Not found on en/fr Wiki this session — verify |
| Hôtel Ritz Paris | ❓ | en title redirected, no extract — verify |
| Cheval Blanc Paris | ❓ | Not found — verify |
| Fouquet's Paris | en ✅ | Brasserie, Champs-Élysées |

### Jewellery — Place Vendôme (6)
Cartier (brand) ✅ · Van Cleef & Arpels ✅ · Boucheron ✅ (26 Place Vendôme) · Chaumet ✅ · Mauboussin ✅ (1827) · Repossi ✅ (LVMH). Lorenz Bäumer ✅ (designer, Place Vendôme). Messika ❓.

### Fashion maisons (12)
Chanel ✅ · Dior ✅ · Hermès ✅ · Louis Vuitton ✅ · Saint Laurent ✅ · Givenchy ✅ · Balmain ✅ · Balenciaga ✅ · Jean Paul Gaultier ✅ · Lanvin ✅ (1889) · Chloé ✅ · Celine ✅ · Maison Margiela ✅. (13 — trim to 12 at short list.)

### Beauty & fragrance (7)
L'Oréal ✅ · Guerlain ✅ · Caudalie ✅ · Clarins ✅ · L'Occitane en Provence ✅ · Groupe Rocher ✅ · Yves Rocher (company) ✅ · Francis Kurkdjian ✅ (perfumer; Maison Francis Kurkdjian not found — verify). Nuxe ❓.

### Champagne & wine (6)
Moët & Chandon ✅ · Veuve Clicquot ✅ (1772) · Dom Pérignon ✅ · Champagne Krug ✅ (1843) · Château Margaux ✅ · Château Lafite Rothschild ✅.

### Luxury food & pâtisserie (8)
Ladurée ✅ · Pierre Hermé ✅ · Dalloyau ✅ (1682) · Angelina ✅ · Galeries Lafayette ✅ · Le Bon Marché ✅ · Printemps ✅ · La Samaritaine ✅. (Department stores listed here as gifting/food channels; treat as one group at short list.)

### Automotive (5)
Renault ✅ · Peugeot ✅ · Citroën ✅ · Bugatti ✅ · Alpine ✅.

### Real estate (7)
Nexity ✅ · Kaufman & Broad ✅ · Gecina ✅ · Icade ✅ · Covivio ✅ · Klépierre ✅ · Mercialys ✅ · Unibail-Rodamco-Westfield ❓ (empty extract — verify).

### Dropped at Gate 1 (exclusion classes)
Publicis (ad agency = competitor) · Capgemini · BNP Paribas, Société Générale, Crédit Agricole, BPCE, Axa, CNP (in-house comms / regulated) · Airbus, Safran, Thales, Dassault (defence) · Michelin, Valeo, Forvia (B2B suppliers, no consumer film need) · Groupe SEB (appliances, price-led).

**Total dossier candidates: ~55 → trim to 22–24 at Stage 2/3.**

## 7. Film angle for France
French luxury sells **savoir-faire and heritage**. Our silent 25 s format fits: no voiceover to translate, craft macro (leather, gem, vine, pastry), palace light, end card. Palace hotels and Place Vendôme maisons have the budget; beauty and champagne have the export need.

## 8. Blockers / next
1. `lang=fr` pitch page variant — not built.
2. Pappers/Kbis pull per company for trigger dates and legal form (❓ marks).
3. `dupcheck.py --server-list` on the outreach machine before any send.
4. Every send: FR opt-out link + suppression list, per CNIL.
5. `feedback.json`: FR sectors seeded 2026-12-08.

## 9. Sources
1. CNIL, "La prospection commerciale par courrier électronique, SMS-MMS et automate d'appel", cnil.fr, fetched 2026-12-08 (HTTP 200). Cites CPCE Art. L34-5, GDPR Art. 21.
2. Wikipedia API, en.wikipedia.org + fr.wikipedia.org, fetched 2026-12-08 with User-Agent `BigDogmaProspectResearch/1.0`. Companies marked ✅ returned an extract; ❓ did not and need verification.
3. `G1_LAUNCH_KIT_BER_LON_PAR_BRU.md` — execution order.
4. `prices_by_lang.json` — west tier.
