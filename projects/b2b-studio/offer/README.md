# Offer configurator v4 + offer PDF (pitch pages)

**Find the slop (29 Nov 2026, live).** Visitor accounts (e-mail + scrypt password, HttpOnly cookie `bd_s` on .bigdogma.tech) in `accounts.py`.
On bigdogma.tech, films with a known AI mistake show "Find the slop n/N" + "Slop here" (`launch/site_work/slop.js`). The answer key
`/opt/stacks/offer/data/slop_key.json` (built by `build_slop_key.py` from the audit; never served, never committed) is checked on the server
(±2.5 s, 3 misses per film per day, 30 per day). Each find = 1 % off one order (`catalog.price(..., slop=True)`, one per order, extra finds roll over).
After a shot is regenerated: rebuild the key with `--drop film:t` and copy it to the data dir (earned finds stay valid). Tests: `python3 tests/slop_test.py`.
Account deletion: `POST /api/offer/acct/delete {password}` or by hand: `accounts.delete_account(db, email)`.

**v4 (1 Dec 2026, owner-approved restructure; catalog version 4, backup of v3 in `catalog.v3.json`): the ladder grows by films.**
- Every film is one item delivered in 16:9 and native vertical 9:16 (no separate "mobile" line; old selections that send `mobile` are accepted and ignored).
- 6 full-resolution stills per film are included ("value €30 per film"); `kv` is now "6 extra stills" at €30.
- Base prices (region factor × base, round €50; SQUIRE keeps its v3 regional prices): SQUIRE 600 (1 film) · HERALD 950 (2) · KNIGHT 1,350 (3) ·
  BARON 750 / month (2 per month, min. 3 months) · COUNT 1,850 (4, 1 hero 45 s) · DUKE 2,500 (6) · PRINCE 3,300 (8) · KING 4,800 (12).
  Variants keep their v3 offset: LED 3,750 · launch kit 1,450 · explainer pack 1,500 · multi-market 5,850.
- Saving shown = à la carte (same list prices) − package price; floor €350 per film. 2 revision rounds per film, extra rounds paid.

**v3 (28 Nov 2026): the court-rank ladder.**
- SQUIRE < HERALD < KNIGHT < BARON < COUNT < DUKE < PRINCE < KING; EMPEROR = custom.
- Every rank = items from ONE shared add-on list minus a visible 5–12 % package saving, rounded to €50. LED = PRINCE variant, multi-market = KING variant.
- Prices by region (base MK/AL/XK/BA/ME/BG ×1.0, rs ×1.15, hr ×1.3, si ×1.45, em TR/GE/AM/MD/UA ×1.25, intl ×1.5, west UK/CH/NO/IS/DE… ×2.0).
- Volume discount only on à-la-carte items (never on a package). BARON commitment 6 mo −5 %, 12 mo −10 %. Express +20 %, extended rights +25 %, both on the net amount and never compounding.
- Owner summary: scratchpad `OFFER_LADDER.md`; review: `OFFER_REVIEW.md`.
- `python3 catalog.py` rebuilds `catalog.json` and prints the region table. `tests/make_samples.py <out>` checks: strict ladder +10 % per region, bundle = components − saving, no stacking, tamper cases; it also renders 7 PDFs. `tests/e2e_test.js <sr page> <en LED page> <out>` runs 25 browser checks.
- Live roll-out: `patch_live_pages.py <site> --regions=<private page_map.json> [--dry-run --out=<preview dir>] [--undo]`. It rewrites each v1 card to a rank card with one region price and a "what you get" line, applies per-page overrides (`cards` retarget or `-` drop, `quote`, `blurb`, `skip`), replaces the terms line, and appends EMPEROR. It is idempotent, keeps `*.bak-offer` backups and prints a report line per page.
- The service reads the same map from `$DATA/page_regions.json`: the region is taken from that file, so a forged cheaper region does not work.
- Consent is required and stored with time and version. Daily purge (RETENTION_DAYS 730, IP_DAYS 30).
- **Client copy e-mail stays OFF** (`CLIENT_COPY` unset) until SPF/DKIM/DMARC for bigdogma.tech are verified. Offers reach us via Telegram or SMTP-to-us only.
- PDF issuer: BIG DOGMA · AI STUDIO | MK / Blagoj N., Founder / inf.unit@bigdogma.tech / bigdogma.tech (no address, no registration or VAT numbers). Sign-off "For BIG DOGMA: Blagoj N., Founder". Light logo on the dark band, bigdogma.tech under the logo, footer with page x of y.
- **French (9 Dec 2026):** `fr` is available in the sector pitch generator, catalogue, configurator and PDF. France uses the `west` region. Base page copy is in `cut/pitch_v3_data/strings_fr.json`, gallery and industry-film titles in `gallery_fr.json`; catalogue copy is translated from English through `lang_fr.json`; sector film, vocabulary, UI and formal-vous draft-email copy is in `cut/sector_pitch.py`.
- **TODO:** native-speaker check of the mk / sq / sl / sr / zh / fr terms, notes and add-on labels (`catalog.py` UI/PDF/ADDONS, `inject.py` TERMS/BLURB) before sending offers. French review is still required before any outreach; generating a draft never authorises sending it.

## v1 notes (still valid for deploy / operations)

Every pitch page's offer section gets: "I WANT IT!" on each package card opens a configurator pre-filled at the package's locked
minimum (presets Minimum / Recommended / Full, extras above), plus a **Custom offer** card (whole catalogue, minimum order = that
country's Pilot minimum, or "ask for a custom quote" with a brief only). Contact form, then Submit: the server recomputes the price,
issues **BD-OF-YYYY-NNNNNN**, stores JSON + PDF, the browser downloads the PDF, and we get an e-mail (or Telegram) with everything.
If the script or the API is down, the existing mailto buttons keep working; if a submit fails, a mailto with the selection opens.

| File | What |
|---|---|
| `catalog.py` → `catalog.json` | option model for p1 p2 p3 b1–b6 + custom, 9 languages (including French), prices scaled from `launch/site_work/prices_by_lang.json`; `python3 catalog.py` rebuilds and asserts Minimum = bottom, Full = top of every range |
| `configurator.js` / `.css` | front end (no libraries), served by the service at `/api/offer/static/…` |
| `inject.py` | adds `data-pkg` to cards, the Custom-offer card and the `<link>`/`<script>` (used by `cut/pitch_v3.build` → `offer_configurator()`, so every generator gets it) |
| `offer_service.py` | stdlib HTTP service, port 8790; SQLite numbering; PDFs under `$DATA/offers/` |
| `offer_pdf.py` | A4 PDF (reportlab), DejaVu Sans for Latin/Cyrillic, WenQuanYi Zen Hei for Chinese |
| `patch_live_pages.py` | server-side roll-out to the live pages (idempotent, backups, `--dry-run`, `--undo`) |
| `Dockerfile`, `docker-compose.yml`, `nginx_offer.conf` | deployment |
| `tests/make_samples.py`, `tests/e2e_test.js`, `tests/fr_pitch_test.py` | sample PDFs + preset checks; Playwright end-to-end; French localization and west-region integration checks |

## Deploy (India server)
1. Copy the code: `rsync -a offer/ india:/opt/stacks/offer/app/` (only code + `catalog.json` + `assets/`; no data, no secrets).
   `mkdir -p /opt/stacks/offer/data && chown 10001:10001 /opt/stacks/offer/data` (the container runs as uid 10001).
   Copy `docker-compose.yml` to `/opt/stacks/offer/`.
2. `/opt/stacks/offer/.env` (chmod 600), all optional:
   ```
   SMTP_HOST=smtp.hostinger.com
   SMTP_PORT=465
   SMTP_USER=inf.unit@bigdogma.tech
   SMTP_PASS=…            # mailbox password, only here
   SMTP_FROM=inf.unit@bigdogma.tech
   ```
   Without SMTP the service sends each offer (summary + PDF) to the Telegram chat of the website chat bot: it reads `tg_token`/`tg_chat`
   from `/opt/stacks/bd-chat/data/config.json` (mounted read-only), or from `TG_TOKEN`/`TG_CHAT` if set. Every attempt is logged in `data/notify.log`.
   With SMTP: one mail to `OFFER_TO` (inf.unit@bigdogma.tech) and a copy with the PDF to the client.
3. `cd /opt/stacks/offer && docker compose up -d --build` → `curl -s https://pitch.bigdogma.tech/api/offer/health`
   Routing: Traefik labels (same as bd-chat). If you prefer the pitch nginx to proxy instead, use `nginx_offer.conf`.
4. Optional rate limits: `RATE_10MIN` (default 5) and `RATE_DAY` (default 20) offers per IP.

## Roll-out to the live pages
```
scp offer/patch_live_pages.py offer/inject.py offer/catalog.json india:/opt/stacks/offer/app/   # already there after step 1
python3 /opt/stacks/offer/app/patch_live_pages.py /opt/stacks/ai-studio-pitch/site --dry-run
python3 /opt/stacks/offer/app/patch_live_pages.py /opt/stacks/ai-studio-pitch/site
python3 /opt/stacks/offer/app/patch_live_pages.py /opt/stacks/ai-studio-pitch/site --undo     # rollback from *.html.bak-offer
```
Markers: `id="bd-offer-css"`, `id="bd-offer-js"`, `<!--bd-offer-->…<!--/bd-offer-->` (Custom card `#bdcust`), `data-pkg` on cards.
Cards whose price range matches no catalogue package (e.g. Foton Motor "Localisation") keep their mailto button.
Do the roll-out only after the service answers on `/api/offer/health` (the page loads the script from there; if it 404s the page just keeps the old buttons).
New builds: `cut/pitch_v3.py` injects automatically (`OFFER_CONFIGURATOR=0` turns it off, `OFFER_API_BASE` changes the API host for tests).

## Operations
- Re-issue a PDF (same number, same link): `docker exec bd-offer python /app/offer_service.py reissue BD-OF-2026-000123`
- All offers: `sqlite3 /opt/stacks/offer/data/offers.db 'select number, datetime(ts,"unixepoch"), company, email, pkg, total from offer'`
- PDF link for us: in the e-mail/Telegram summary (`/api/offer/<number>.pdf?k=<key>`; without the key → 404).
- Numbers come from a per-year counter in SQLite and are never reused (a number is consumed even if PDF rendering fails; `reissue` fixes that).
- Price changes: edit `launch/site_work/prices_by_lang.json` (or the reference prices in `catalog.py`), run `python3 catalog.py`, redeploy `catalog.json`
  and restart the container. Live pages need no re-patch (cards are matched by range: if a range changes, re-run the patch on rebuilt pages).

## Local test
```
python3 -m venv /dev/shm/offvenv && /dev/shm/offvenv/bin/pip install -r offer/requirements.txt
DATA=/dev/shm/offtest/data CORS_ORIGINS=http://127.0.0.1:8000 PAGE_PREFIXES=http://127.0.0.1:8000/ RATE_10MIN=100 /dev/shm/offvenv/bin/python offer/offer_service.py &
OFFER_API_BASE=http://127.0.0.1:8790 python3 cut/pitch_v3.py 08_nelt_RS /dev/shm/offtest/page_sr
OFFER_API_BASE=http://127.0.0.1:8790 python3 cut/pitch_v3.py fotonmotor_zh /dev/shm/offtest/page_zh
(cd /dev/shm/offtest && python3 -m http.server 8000 --bind 127.0.0.1 &)
/dev/shm/offvenv/bin/python offer/tests/make_samples.py <out>
PW=/opt/node-tools/node_modules/playwright node offer/tests/e2e_test.js http://127.0.0.1:8000/page_sr/index.html http://127.0.0.1:8000/page_zh/index.html <out>
```
Fonts: the Docker image installs `fonts-dejavu-core` (Bitstream Vera/DejaVu licence) and `fonts-wqy-zenhei` (GPL with font embedding exception);
nothing is bundled in the repo. `FONT_DIR` can point to another folder with `DejaVuSans.ttf`, `DejaVuSans-Bold.ttf`, `wqy-zenhei.ttc`.

## v5 (2026-11-29): deliverable bundles, bonus rule, hr / bg
- (v3, superseded by v4 above) Bundles are sets of deliverables (film 20-30 s, mobile 9:16 version, 15 s cut-down, spin-off clips, key-frame stills, hero film), never sectors. Key frames to choose from per film: 3/4/4/3/5/6/8/10 (SQUIRE..KING). Base prices 600 / 700 / 950 / 400 per month / 1,550 / 2,050 / 2,900 / 4,450.
- Bonus rule (catalog.price + configurator.js, identical): a lowered package has no package bonus and is never dearer than the package (capped 2 % under it); extras above the package earn a growth bonus (3/5/8/10 % when extras reach 10/25/50/100 % of the package price, or the absolute ladder, whichever is better); EMPEROR / a la carte ladder 3 % from 2,000 ... 18 % from 30,000 (x market factor). Discount rounding is half up in `rh10` to match the browser.
- `configurator.js fillCards()` refreshes the static rank cards of the pitch pages from the catalogue, so a bundle change reaches every live page without republishing it.
- Croatian and Bulgarian offer texts: `make_langs_extra.py` -> `langs_extra.json` (machine translation of the English catalogue plus a small correction table); `catalog.build()` maps the English structure through it. Re-run after adding catalogue strings.
- Tests: `python3 tests/make_samples.py <out>` (pricing, monotonicity, EMPEROR ladder, sample PDFs in 8 languages).

## Language films (catfilms/)
- `sector_ml.py` builds, from a published Macedonian film, a language-neutral picture (neutral end card: brand line + AI disclosure) and a Macedonian and an English audio track; `pack_sector_ml.py` packs them into one HLS stream (`vplay.js` shows a language button and starts in the page language). `OLD=1` handles the older films (card start detected from the video). `make_vtt.py` writes the Macedonian and English subtitles with the same timing.
- English voice: Kokoro-82M (open source, CPU), translation by `work/vo_en_translate.py` / `old_vo_en.py` (not in the repo: scratchpad).
