# BIG DOGMA prospect research — wave 2026-12-07

Lead research for **bigdogma.tech** (BIG DOGMA · AI STUDIO | MK): which companies to pitch AI brand films to, why, and the film brief for each one.
The keyframe and video agents start from here.

## 1. How the folder is organised

One Markdown dossier per company, grouped by sector. The sector is the axis the keyframe and video work follows, because every sector already has example films in `catfilms/plan/`.

```
prospects/
  README.md                  <- this file: rules, scoring, handoff contract
  _TEMPLATE_COMPANY.md       <- every dossier follows this exactly
  INDEX.md                   <- one table of all prospects, sorted by priority (built from the dossier headers)
  index.json                 <- the same data, machine-readable for the pipeline
  <sector>/
    _SECTOR.md               <- sector brief: market, why video sells here, our example films, typical objections
    <REGION>-<sector>-<slug>.md   <- company dossier
```

Region codes in the file names: `BAL` (Western Balkans: MK, RS, AL, XK, BA, ME), `CEE` (BG, RO, HR, SI, GR, CY, HU, PL, CZ, SK, TR, Caucasus), `WEU` (DACH, Benelux, UK, IE, FR, IT, ES, PT, Nordics), `MEA` (Gulf, Egypt, wider MENA), `APA` (China, Asia-Pacific, Americas exporters), `BE` (Belgium pilot, see `METHODOLOGY.md`).

Start with `METHODOLOGY.md` (how to research) and `INVENTORY_PITCHED_2026-12-07.md` (who was already pitched).

## 2. The research team (agent roles)

Each regional research agent works as a small agency team and writes from all of these angles:

| Role | Owns |
|---|---|
| Online Marketing Manager (lead) | Picks the targets, sets priority, writes the pitch angle and outreach plan |
| Market & Growth Analyst | Revenue, profit, growth, funding and rankings, each with source and confidence |
| B2B Sales Development (SDR) | Buying committee by role, channels, timing trigger, objections |
| Digital / Web Auditor | Deep read of the company's site and social video: what exists, what is missing |
| Creative Strategist | The film brief (section 7) under the showcase creative rules |
| Compliance check | Sector ad rules (pharma, alcohol, finance), GDPR basis for outreach, IP/permission risk |

The orchestrator (this session) sets the scope, removes duplicates, checks quality and builds `INDEX.md` and `index.json`.

## 2.1. Learning, children’s stories and scientific visualisation (v1.1)

Use `education/_OFFER_TAXONOMY.md` to choose the offer, `education/_BRIEF_INTAKE.md` to scope it,
`education/_PRODUCTION_SOP.md` to route approvals and `education/_QC_CHECKLIST.md` before handoff. Keep one dossier per exact
commercial opportunity: use `sector: education` for education providers/publishers/platforms and children’s learning IP; retain
the commercial sector for an engineering or science company buying a simulation. Add the optional learning/science YAML block
from `_TEMPLATE_COMPANY.md`; do not create a duplicate sector folder or duplicate company dossier.

These offers are quote-only (`recommended_package: custom`) until curriculum, rights, expert-review, safeguarding, accessibility
and localisation scope are known. Research can record unknowns. `brief_approved` cannot: all applicable rights and review gates
must be cleared. No invented mechanisms, reactions, anatomy, learning outcomes, efficacy or safety claims. No identifiable child
likeness or child personal data without explicit permission and safeguarding controls. The ordinary `explain` package remains for
product/service explainers, not a shortcut around these gates.

## 3. Growth tiers (as requested: top growth plus the two levels below)

| Tier | Who | Typical evidence | Why we want them |
|---|---|---|---|
| **A: hyper-growth / high profit** | Revenue growth ≥ 30 % a year, or a ranking such as Deloitte Fast 50, FT1000 or Biznis.rs 99; or high margin with a big launch pipeline | Filings, rankings, funding rounds, IPO | Large budgets and constant launches. Harder to reach and often have an agency, so pitch a pilot |
| **B: strong-growth mid-market** | 10–30 % growth, expanding into new markets or opening new sites | Expansion news, new plants, new models, M&A | The best fit for our price ladder. Marketing is lean, so a fast, cheap film is a real win |
| **C: growing regional SMB** | Positive growth, a local leader, an owner-run decision | New locations, rebrand, first export | Quick yes from the owner, retainer potential (BARON monthly), referrals |

Each regional agent aims for about **3 A + 4 B + 3 C**.

## 4. Fit score (1–10)

Score = trigger strength (0–3) + visual product (0–2) + video gap on their channels (0–2) + budget signal (0–2) + reachability (0–1).
Minus 2 if their ad rules block our film style (medical efficacy claims, alcohol ads in an alcohol-ban market) or an in-house studio clearly covers it.
**P1** = fit 8 or more with a trigger in the last 90 days. **P2** = fit 6–7. **P3** = the rest.

## 5. Hard rules for every agent

1. **No personal data in the repo.** No names, personal e-mails or phone numbers of individuals. Use roles only. A company's public contact page URL is fine. Personal contacts go only to the private server store (`/opt/bd_work/private/`), and only after the owner says so.
2. **Every figure has a source and a year.** Mark it ✅ official, ⚠️ press or ❓ estimate. Never invent revenue, growth or product facts.
3. **No duplicates.** Before writing a dossier, run `grep -ri "<company>" projects/b2b-studio` and skip any company found in `outreach/`, `leads_research/`, `showcase/branded_pitch.json`, `PROSPECTS_NON_EU_BALKANS.md`, `PROPOSALS_TOP10.md` or `B2B_RESEARCH_AND_PROMPTS.md`. Record the result in `already_pitched_check`. Note: the 143 companies of the earlier follow-up wave are listed only on the private server, so the owner must run the final duplicate check against that list.
4. **The film brief follows** `leads_research/SHOWCASE_CONCEPTS_2026-12-01.md` (hook in second one, the product as hero, one continuous journey, one visual language per brand, no invented products, no generated text, concept-film end card).
5. **No outreach is sent from this work.** Sending needs the owner's approval, as in the G1 launch kit.

## 6. Handoff contract for the keyframe and video agents

- Take the dossiers in order of `priority` and then `fit_score` from `index.json`.
- Read section 7 (FILM BRIEF) and the "Official reference images" URLs. Build every product keyframe from those official images (Qwen-Image-Edit / gpt-image-2 edit route); never draw a product from imagination.
- Update `film_status` in the dossier header as the work moves: `research_done → brief_approved → kf_in_progress → kf_approved → video_in_progress → film_qc → pitch_sent`. The owner sets `brief_approved`.
- Put outputs in the usual places (`showcase/`, the render relay) and add their paths to the bottom of the dossier under a `## 10. Production log` heading.
- The sector's `_SECTOR.md` lists the BD example films already live for that sector. Reuse them on the pitch page while the custom film is in production.
