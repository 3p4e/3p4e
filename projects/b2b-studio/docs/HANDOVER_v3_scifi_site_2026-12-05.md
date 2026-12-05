# HANDOVER: bigdogma.tech v3 ("sci-fi command deck" redesign)
Written 5 Dec 2026, 18:40 UTC, by the session that built bigdogma.tech/v2.html. For the agent in a new chat that has the owner's new
design plugins loaded (**frontend-design**, **audit-suite**, **Website Design**). Read this file top to bottom before you touch anything.

---

## 0. TL;DR
- Build **v3 of the BIG DOGMA studio website** (bigdogma.tech): the full site (every section, account and login, Slop Hunt, offer
  configurator, My account, admin, 8 languages), restyled in a **sci-fi / steampunk / high-tech HUD** look.
- Build it **next to the live site** (`/v3.html` + `/v3/` assets). Do not replace the live `index.html` until the owner approves.
- Start from the approved direction of **bigdogma.tech/v2.html**: the owner called it "great". Keep its quality bar (one signature
  moment per screen, everything else quiet) and push it into the new style.
- Use the owner's installed design plugins. This handover exists because they did not load in the old session.
- Work on **your own branch** (suggested `claude/v3-scifi-site`). Merge to `main` by PR with detailed commit messages. The old
  session keeps working on `claude/higgsfield-setup-36wadp` (renders, video QA, outreach): do not push to it.

---

## 1. The owner's request (verbatim, typos kept)
> "bigdogma.tech/v2.html is great but we need to impklement the other content also, the acvcount login, abnd the other featuires
> al;so in suitable design, i want the style to be sci fi, steam punik, high teck visuakl lokk website , akira, gghost in the shel,
> neon genesis evangelion style , protoss, terran, brood wars, style dashboard website, cabn you achive that?"
>
> "use the new learned sklills if not , then create and in dept detauiled handover file and give me the file and the breanch link to
> give to the other agent in another hcat"

Earlier design feedback from the same owner (it still applies):
- v1 motion prototype (`/motion.html`): "basic … research premium pages … not generic Claude design … plugins on github … artistic
  capabilities". **Generic AI-looking pages are rejected.** No purple-gradient SaaS look, no Inter/Roboto card grids.
- Floating Slop Hunt button: "way too big … much much smaller, it can expand on mouse over". It is now a 40 px circle that expands
  on hover (`launch/site_work/huntfab.js`). Keep it small in v3.
- Logo transitions in the header: "crap … drop the transitions all together". The header BD logo effects now change with a **hard
  cut, no transition** (`logo_fx/hdr.js`, 5 Dec). **Do not add transitions back** between logo effects.
- Logo: use the stacked lockup **BIG / DOGMA** (white, Russo One) + **AI STUDIO | MK** (gold, letter-spaced) everywhere, together with
  the BD triangle mark. "The low resolution is not intentional": always use the **vector** files (section 6).

---

## 2. The visual direction (what "sci-fi command deck" means here)
**Inspiration only.** Akira, Ghost in the Shell, Neon Genesis Evangelion and StarCraft / Brood War (Protoss, Terran) are mood
references. **Never copy** their names, logos, characters, typefaces, UI art, sounds or iconography, and never name them on the site.
The result must be BIG DOGMA's own visual language.

The proposed design system (the owner did not object):
- **Command-deck structure.** The site reads as a tactical HUD / RTS command interface:
  - angled (chamfered) panel corners, thin glowing borders, corner brackets;
  - scanlines and a faint grid;
  - readouts, status bars, unit-card style film tiles;
  - a "minimap" style section navigation;
  - boot / sync sequence on load (data ticking in).
- **Two faction palettes with a toggle.** BD gold `#F2C14E` stays the master accent in both.
  - *Industrial*: amber and rust on gunmetal; rivets, hazard stripes, worn steel. Terran / steampunk.
  - *Psionic*: cyan and violet energy on dark gold; glowing filigree lines, crystal geometry. Protoss.
  - Remember the choice in `localStorage`, wrapped in try/catch.
- **Anime-cyber typography and alerts.**
  - Huge condensed warning-screen headings, in the spirit of the Eva title cards.
  - Small katakana-like accent labels as decoration only. Avoid real Japanese text unless it is correct.
  - Labels such as `SYS / SYNC / LINK`.
  - Red alert bars, glitch / RGB-split section transitions.
  - Neon city light; a data-rain or circuit layer behind the hero (canvas, cheap).
- **Content renamed in the fiction** (copy changes need all 8 languages, section 5):
  - account / login → "pilot authentication" terminal;
  - My account → pilot dossier, with the Slop Hunt discount as a "credit" readout;
  - offer configurator → "mission briefing";
  - Slop Hunt → "target acquisition", with a radar-style marker;
  - films → "archives / recon footage";
  - admin → "command".

  Keep it legible: the plain meaning must stay obvious to a business client.
- **Craft rules.**
  - The films are the product: the UI frames them and never fights them.
  - Fast on phones: 375 px with no horizontal scroll, 16 px gutters.
  - `prefers-reduced-motion` turns the effects off.
  - No layout shift; keyboard and focus states.
  - Fonts are self-hosted: there is no Google Fonts call on the pitch pages, because of their CSP (section 4).
- **What v2 already proves** (reuse the pieces): leader countdown, letterbox ratios, pinned film-strip reel (GSAP ScrollTrigger),
  projector-beam cursor, pre-rendered grain (4 frames at half resolution), Lenis smooth scroll, Cormorant serif.
  - The source is `launch/site_work/v2.html`, about 190 lines, self-contained.

**Before writing code:** run the frontend-design skill's process (aesthetic direction, typography and colour decisions). Show the
owner a first screen (home hero + login + My account) early, then add the rest. Deliver previews as links on bigdogma.tech.

---

## 3. Scope checklist for v3 (feature parity with the live site)
The live single page `index.html` (about 490 KB) has these sections, in order: `#showreel`, `#films`, `#industries`, `#sectors`,
`#i2v` (image-to-video), `#buildup`, `#process`, `#pricing`, `#faq`, `#contact`.

Plus:
- [ ] Header with the BD mark logo effects (`logo_fx/*`, hard cut between effects), lockup, nav and language switch
  (mk, en, sq, sr, hr, sl, bg, zh).
- [ ] Hero background films (`logo_fx/hero_bg.js`) and the full-screen BD reel splash / screensaver (`reel.js`, `showreel.js`).
- [ ] Film gallery: categories, newest-first ordering and the category chip thumbnails (`newest.js`, `films/added.json`). The player
  (`vplay.js`) plays HLS with MK/EN audio and subtitles (`subs/`).
- [ ] BD logo gallery ("what AI can do with one logo"): `media/intro/*.mp4` (AI logo films) and `media/bd/*.mp4` (coded effects).
  A grading run is under way in the old session: some will be retired, so read the list from the data, do not hard-code it.
- [ ] Pricing and the **offer configurator**.
  - `/api/offer/static/configurator.js` + `.css`, injected by `index.html` with id `bd-offer-js` / `bd-offer-css`.
  - It builds the quote form and produces a PDF offer.
  - Restyle it with CSS overrides scoped to v3, or a v3 skin of `offer/configurator.css`. **Do not break the live one**: it is shared
    with the pitch pages.
- [ ] **Account**: register, login, logout, delete account, My account overview (`account.html`). Login and register dialogs are
  also inside `slop.js` and `hunt.js`.
- [ ] **Slop Hunt** (`slophunt.html` + `hunt.js`) and the floating Start button (`huntfab.js`):
  - login required;
  - random film from the pool, avoiding the last 12;
  - pause, mark the spot, server check;
  - tiers 1 / 2 / 3 % off one order.
- [ ] **Admin** (`admin.html`): admin-only dashboard, the same login.
- [ ] Chat widget (`chat.js`), FAQ, contact block (data from `brand/brand.json`), privacy page (`privacy.html`), `404.html`.
- [ ] SEO: `sitemap.xml` and `robots.txt`. v3 must be `noindex` until it replaces the live page.

---

## 4. Infrastructure (how the site actually runs)
### 4.1 Hosts
- **bigdogma.tech** (studio site): Mumbai VPS, nginx container `bigdogma-site`, files at `/opt/stacks/bigdogma-site/site/`
  (6.7 GB, mostly `films/` and `media/`).
  - **The live server files are the source of truth.** They have been patched in place many times.
  - The repo copies in `projects/b2b-studio/launch/site_work/` are mirrors of the scripts.
  - **Do not regenerate `index.html` with `gen_site.py`.** It reads a scratchpad tree from an old session that no longer exists and
    would wipe months of patches. Build v3 as new files.
- **pitch.bigdogma.tech** (one personal pitch page per company): `/opt/stacks/ai-studio-pitch/site/<token>/index.html` (+ `zh.html`,
  `classic.html`).
  - There are about 904 tokens. They are private links to real companies: **never list tokens in the repo or in chat output.**
  - nginx there serves only first path segments of 8 or more characters (hence `/_bdstudio/`).
  - The CSP allows scripts and fonts only from `'self'` and `https://bigdogma.tech`.
  - Pitch pages load shared assets from bigdogma.tech (`logo_fx/hero_bg.js`, `fonts/`, `huntfab.js`, `/_bdstudio/more.js`).
  - Any change to those shared files changes 900 pages at once.
- **Offer / accounts API**: docker service `bd-offer` (source `projects/b2b-studio/offer/`), behind nginx at `/api/offer/*` on both
  hosts.
  - Its secrets are in `/opt/stacks/offer/.env` on the server: **never print it**.
- **Cloudflare** sits in front of bigdogma.tech, zone `3702e872bd931e43cd8d1b6b92010138`.
  - Purge with
    `POST https://api.cloudflare.com/client/v4/zones/<zone>/purge_cache`, headers `X-Auth-Key: $CLOUDFLARE_API` (container env) and
    `X-Auth-Email: <the studio's Cloudflare login>`. The email is not written in the repo; ask the owner.
  - Body `{"purge_everything":true}`, or `{"files":[exact URLs incl. ?v=]}`.
  - Every changed JS/CSS file gets a new `?v=` tag in the HTML that loads it.

### 4.2 Getting a shell on the servers
The cloud container has no outbound SSH. Everything goes through a runner relay: `projects/b2b-studio/tools/remote.py`.

- Env: `RUNNER_URL` + `RUNNER_TOKEN`, or `KVM4_RUNNER_URL` + `KVM4_RUNNER_TOKEN`. Names only, never print the values.
- Commands:
  ```
  python3 tools/remote.py india '<shell cmd>' [timeout]     # shell on the Mumbai VPS
  python3 tools/remote.py put <local file> <server path>    # upload (chunked, checksummed)
  python3 tools/remote.py get <server path> <local file>    # download
  python3 tools/remote.py relay '<cmd>'                     # shell on the relay itself
  ```
- **The relay often resets (504).** Wrap calls in a retry loop (up to 5 tries, sleeping 8/16/24 s).
- **A dropped shell call is not retried automatically** (to avoid running a send script twice): check the server state yourself.
- Long jobs: `(setsid -f bash -c "…" </dev/null >/dev/null 2>&1 &)` on the server.
- A safety check in the agent harness blocks `rm` on shell-variable paths: write literal absolute paths.

### 4.3 The API v3 must talk to (same origin, cookie auth)
- **Cookie** `bd_s`: HttpOnly, `Path=/api/offer`, `Domain=bigdogma.tech` (shared with the pitch pages), SameSite=Lax, Secure.
- Requests use `credentials: 'include'`. Errors come as `{"error": "<code>"}` with HTTP 4xx; `login` → 401.

| Method | Path | Purpose |
|---|---|---|
| GET | `/api/offer/health` | `{ok, smtp, telegram}` |
| POST | `/api/offer/acct/register` | `{email, password, …}` → sets the cookie, returns `me` |
| POST | `/api/offer/acct/login` | `{email, password}` → cookie + `me` (rate limit 10 per 15 min per IP) |
| POST | `/api/offer/acct/logout` | clears the cookie |
| POST | `/api/offer/acct/delete` | `{password}` confirms; deletes the account |
| GET | `/api/offer/acct/me` | the logged-in user's summary, including the slop discount credit; works logged out too |
| GET | `/api/offer/acct/overview` | My account data (401 if logged out) |
| GET | `/api/offer/slop/hunt` | Slop Hunt film pool with titles |
| GET | `/api/offer/slop/status?film=<id>` | targets / found / left per tier, `login` flag (no answer times leak) |
| POST | `/api/offer/slop/claim` | `{film, t, x, y}` marks a spot; server + NVIDIA vision referee decide |
| GET | `/api/offer/admin/dashboard` | admin only (403 otherwise) |
| GET | `/api/offer/catalog/<lang>.json` | price catalogue per market / language |
| POST | `/api/offer` | submits a quote → offer number `BD-OF-YYYY-NNNNNN` |
| GET | `/api/offer/BD-OF-….pdf` | offer PDF |
| GET | `/api/offer/static/<file>` | configurator.js / .css |

- Read the request bodies exactly in `offer/offer_service.py` (handlers `acct_post`, `do_GET`, `do_POST`) and `offer/accounts.py`.
- Existing front-end callers to copy from: `launch/site_work/account.html`, `hunt.js`, `slop.js`, `admin.html`.
- Tests: `offer/tests/slop_test.py` (36) and `offer/tests/slop_v2_test.py` (14) must stay green if you touch the API. **v3 should not
  need API changes.**

### 4.4 Files and libraries already on bigdogma.tech (reuse, do not add CDNs)
- **Vendor libraries:**
  - GSAP 3.13.0 (core, ScrollTrigger, Flip, SplitText): `/vendor/gsap/3.13.0/`;
  - Lenis 1.3.30: `/vendor/lenis/1.3.30/`.
- **Fonts:**
  - Cormorant (Latin + Cyrillic): `/fonts/cormorant.css`;
  - Manrope: `manrope-*.woff2`;
  - Russo One: `russo.ttf`.
  - Any new font must be self-hosted woff2 with **Cyrillic** coverage (Macedonian is the primary language) and a CJK fallback for
    `zh`.
- **Live root files:** `index.html`, `i18n.js`, `site.css`, `site.js`, `fx.css`, `fx.js`, `vplay.js`, `reel.js`, `showreel.js`,
  `newest.js`, `slop.js`, `hunt.js`, `huntfab.js`, `chat.js`, `mark.js`, `dogma_logo.js`, `account.html`, `admin.html`,
  `slophunt.html`, `privacy.html`, `404.html`, `v2.html`, `motion.html`, `bd-motion.js`, `bd-booth.js`.
- **Live directories:** `films/` (HLS + MP4 + posters, `films/added.json`, `films/hunt/`), `media/` (`intro/`, `bd/`, `bd_mark.svg`),
  `logo_fx/`, `subs/`, `email/`, `fonts/`, `vendor/`.

---

## 5. Languages
- `i18n.js` holds 8 languages: **mk** (primary, rendered into the HTML), en, sq, sr, hr, sl, bg, zh.
- Every new label needs all 8. Keep the fiction labels short and translatable, or keep them as English UI decoration ("SYNC",
  "LINK") and put the real meaning in the translated text next to them.
- Extra strings exist in `launch/site_work/i18n_extra.json`; prices per language are in `prices_by_lang.json` and the
  `/api/offer/catalog/` endpoint.
- Translation helper: `launch/site_work/translate_site.py`.

---

## 6. Brand assets (vector, use these)
`projects/b2b-studio/brand/`:
- `lockup_stack.svg`: BIG / DOGMA / AI STUDIO | MK, text as outlines (no font needed).
- `lockup_mark_stack.svg` (mark left of the text) and `lockup_mark_stack_vertical.svg` (mark above the text).
- `mark.svg`: BD mark, `currentColor`.
- `make_lockup.py` regenerates them; `render_lockup.mjs.js` renders the PNGs.
- `brand.json`: contact details. It is the only source for email, phone and WhatsApp on the site.

Also:
- Live gradient mark: `https://bigdogma.tech/media/bd_mark.svg`.
- Colours: white `#F2F0EA`, gold `#F2C14E`.
- The BD mark: **B** = two small triangles stacked, **D** = one large right-pointing triangle (a play button), drawn as loose
  hand-drawn multi-stroke tattoo lines. Do not redraw it; use the SVG.
- Studio line in footers and cards: **"BIG DOGMA · AI STUDIO | MK"**.

---

## 7. Delivery plan (suggested)
1. **Read first:**
   - `v2.html`, `bd-booth.js`, `site.css`, `account.html`, `hunt.js`;
   - `offer/offer_service.py` (routes);
   - `docs/PROPOSAL_visual_motion_2026-12-05.md`.
2. **Look and decide.** Look at the live site and v2 with Playwright, desktop and 375 px. Chromium is preinstalled; do not run
   `playwright install`. Run the frontend-design process.
3. **Build v3 step by step**, as `site/v3.html` plus `site/v3/` (css, js, assets), on the server:
   - a) shell + hero + nav + language switch + faction toggle;
   - b) login / register / My account;
   - c) films + player + BD logo gallery;
   - d) Slop Hunt;
   - e) pricing + configurator skin;
   - f) process, FAQ, contact, chat, footer, 404 / privacy;
   - g) admin.

   After each step: deploy to `/v3.html` (noindex), test, show the owner the link.
4. **Test every step:**
   - console clean; no horizontal scroll at 375 px; reduced motion;
   - all 8 languages switch;
   - login, logout and register against the real API (use a test account, then delete it via `acct/delete`);
   - Slop Hunt claims still work;
   - the configurator still produces an offer PDF (do not submit real offers to clients: check the PDF only).
5. **Go live only on the owner's approval:**
   - back up `index.html` (and every replaced file) to `/opt/bd_work/<name>_pre_v3_<date>`;
   - swap in v3; purge Cloudflare; re-test.
6. **Pitch pages:** the same style can follow via an opt-in script (the old session prototyped `bd-booth.js` on `<token>/booth.html`).
   Only after the owner approves the studio site, and remember the CSP.
7. **Record everything:**
   - commit each step to your branch with a detailed message, then PR and merge to `main`;
   - copy every server file you changed into `projects/b2b-studio/launch/site_work/` (v3 under `launch/site_work/v3/`).

GitHub from a cloud session: **only `gh api` REST works**.
- Create a PR: `gh api repos/3p4e/3p4e/pulls -X POST -f title=… -f head=<branch> -f base=main -f body=…`.
- Merge it: `gh api repos/3p4e/3p4e/pulls/<n>/merge -X PUT -f merge_method=merge`.
- `gh pr` and GraphQL are refused.

---

## 8. Standing rules from the owner (binding)
- **Never send an email without the owner's explicit approval.** v3 must not trigger any outreach or offer mail.
- **Back up before any update** of a live file.
- **Never print secrets** (env values, `.env`, tokens, keys). Name env vars only.
- **Private data stays private.**
  - It belongs in the scratchpad or on the server under `/opt/bd_work/private/`, never in the repo.
  - This covers pitch tokens, client emails and lead lists.
  - "AZ" is never made public.
- Films and visuals must be **premium, not slop**.
- No EU/UK/US/KR GPU boxes if you ever render. Pull all assets off a box before destroying it.
- Outreach addresses come only from the company's own website. Not your job here, but do not change outreach code.
- Every change is committed, PR'd and merged to `main`, with detailed commit messages. Commit footer:
  ```
  Co-Authored-By: <the model you run as> <noreply@anthropic.com>
  Claude-Session: <your session URL>
  ```
  The PR body ends with "🤖 Generated with [Claude Code](https://claude.com/claude-code)" and your session URL.

---

## 9. What the OTHER session is still doing (do not collide)
The old session (branch `claude/higgsfield-setup-36wadp`) continues these. **Do not edit their files without coordinating** (ask the
owner).
- **Render box** (Vast, Türkiye): 6 new sector films (yacht, whisky, EV charging, hotel, perfume, insurance) → deploy as studio films.
  It will add entries to `films/` and `films/added.json`, so v3 must read the film list from data.
- **Video QA of all 749 deployed films** (`tools/vqa/`, server `/opt/bd_work/vqa/`).
  - It will retire about 30% (F grade) from the galleries and move them into the Slop Hunt pool, and swap films on pitch pages.
  - Expect `films/` and the Slop Hunt pool (`hunt.js` data from `/api/offer/slop/hunt`) to change underneath you.
- **BD logo films grading** (`tools/vqa/bd_qa.py`): the BD gallery list will shrink and new logo films will be added.
- **Header logo effects** `logo_fx/hdr.js` (hard cut, owner-mandated) and the background `logo_fx/hero_bg.js` + `reel.js`
  (just reverted to their pre-5-Dec versions). Reuse them in v3; do not rewrite their transitions.
- **Inbox routine and the scheduled outreach sends** (6–7 Dec). Not yours.

Files both sessions might touch:
- `site.css`, `index.html` (the live one), `huntfab.js`, `hunt.js`, `slophunt.html`.
- In v3, prefer **new files** under `/v3/` that import or reuse the old scripts, over editing shared live files.

---

## 10. Useful references in the repo
- `projects/b2b-studio/docs/PROPOSAL_visual_motion_2026-12-05.md`: the motion proposal behind v2.
- `projects/b2b-studio/docs/LOG_2026-12-05.md`: today's work log.
- `projects/b2b-studio/VIDEO_STANDARD_PRACTICE.md`: film pipeline (only if you need footage).
- `projects/b2b-studio/launch/site_work/v2.html`: **the approved starting point**.
- `projects/b2b-studio/launch/site_work/bd-booth.js`: the pitch-page "production slate" prototype.
- `projects/b2b-studio/launch/site_work/site_nginx.conf`: nginx config of the studio site. Changing it needs a container restart;
  avoid if possible.
