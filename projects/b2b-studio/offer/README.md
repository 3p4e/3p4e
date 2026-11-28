# Offer configurator v2 + offer PDF (pitch pages)

**v2 (28 Nov 2026, local, not deployed):** 3 packages (Starter / Campaign / Monthly) + one shared add-on list; sector cards
(developer, seasonal, employer, LED, staging, interiors, timelapse, multi-market) are presets of the same list. Prices depend on the
client's **region** (`base` MK/AL/XK/BA/ME/BG, `rs`, `hr`, `si`, `em` TR/GE/AM/MD/UA, `intl` CN + rest, `west` UK/CH/NO/IS/DE…), not on the page
language. Volume discount 5/10/15 % from €4k/€8k/€15k production (× region factor), monthly 6 mo −10 %, 12 mo −15 %; express +20 % and
extended rights +25 % on the discounted production (never compounded). Review and rationale: scratchpad `OFFER_REVIEW.md`.
- Region per page: `inject.inject(page, region=… | country=…)`; live roll-out `patch_live_pages.py <site> --regions=page_regions.json`.
  Put the same `page_regions.json` (token → region) in `$DATA/`: the service then ignores the region the browser sends.
- Card prices on v1 pages are rewritten to the v2 price of the page's region (card and configurator always agree).
- Consent checkbox is required (server rejects without `consent: true`); consent time + version stored; `purge` runs daily
  (`RETENTION_DAYS`=730 deletes offers + PDFs, `IP_DAYS`=30 drops IPs). Client copy by e-mail only with `CLIENT_COPY=1`.
- PDF: light logo on the dark band (`assets/bd_logo_header.png`; `bd_logo_header_light.png` only for white backgrounds), bigdogma.tech under the logo,
  footer "BIG DOGMA · AI STUDIO | MK · bigdogma.tech · inf.unit@… · number · page x of y", validity 30 days.
- Tests: `tests/make_samples.py <out>` (pricing rules + 6 sample PDFs), `tests/e2e_test.js <sr page> <en LED page> <out>` (22 checks).

## v1 notes (still valid for deploy / operations)

Every pitch page's offer section gets: "I WANT IT!" on each package card opens a configurator pre-filled at the package's locked
minimum (presets Minimum / Recommended / Full, extras above), plus a **Custom offer** card (whole catalogue, minimum order = that
country's Pilot minimum, or "ask for a custom quote" with a brief only). Contact form, then Submit: the server recomputes the price,
issues **BD-OF-YYYY-NNNNNN**, stores JSON + PDF, the browser downloads the PDF, and we get an e-mail (or Telegram) with everything.
If the script or the API is down, the existing mailto buttons keep working; if a submit fails, a mailto with the selection opens.

| File | What |
|---|---|
| `catalog.py` → `catalog.json` | option model for p1 p2 p3 b1–b6 + custom, 6 languages, prices scaled from `launch/site_work/prices_by_lang.json`; `python3 catalog.py` rebuilds and asserts Minimum = bottom, Full = top of every range |
| `configurator.js` / `.css` | front end (no libraries), served by the service at `/api/offer/static/…` |
| `inject.py` | adds `data-pkg` to cards, the Custom-offer card and the `<link>`/`<script>` (used by `cut/pitch_v3.build` → `offer_configurator()`, so every generator gets it) |
| `offer_service.py` | stdlib HTTP service, port 8790; SQLite numbering; PDFs under `$DATA/offers/` |
| `offer_pdf.py` | A4 PDF (reportlab), DejaVu Sans for Latin/Cyrillic, WenQuanYi Zen Hei for Chinese |
| `patch_live_pages.py` | server-side roll-out to the live pages (idempotent, backups, `--dry-run`, `--undo`) |
| `Dockerfile`, `docker-compose.yml`, `nginx_offer.conf` | deployment |
| `tests/make_samples.py`, `tests/e2e_test.js` | sample PDFs + preset checks; Playwright end-to-end |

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
