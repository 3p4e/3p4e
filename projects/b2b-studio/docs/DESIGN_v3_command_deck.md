# bigdogma.tech v3: "command deck"

Status: LIVE as the home page since 5 Dec 2026 (owner approved). The former home page is `classic.html` (noindex) and is the content source.
Staging copy: https://bigdogma.tech/v3.html (noindex)
Source: `launch/site_work/v3.html` and `launch/site_work/v3/` (mirror of the server files).

## Idea

The studio is presented as the control room of a film machine: plates, readouts, lamps.
The films stay the only bright thing on screen; the interface around them is dark metal.
The sources named in the handover are mood only. No names, logos, typefaces or interface
art were taken from them, and none of them is named on the site.

## Tokens

| Token | Tungsten (default) | Xenon |
|---|---|---|
| `--bg` | `#0F1113` | `#060913` |
| `--plate` / `--plate2` | `#181B1E` / `#22272C` | `#0C1224` / `#131B36` |
| `--line` | `#3B4148` | `#2B3B6B` |
| `--ink` / `--mute` | `#ECE7DA` / `#A3A59E` | `#E6EEF9` / `#95A6C6` |
| `--heat` (signal) | `#FF9F2E` | `#5CE1FF` |
| `--gold` (brand, both lamps) | `#F2C14E` | `#F2C14E` |

The lamp is set with `html[data-lamp]` and stored in `localStorage.bd_lamp`.

Type: Sofia Sans Extra Condensed (display, self-hosted, Latin + Cyrillic, OFL),
Manrope (text) and Cormorant italic (film titles), the last two from the live site's files.
Shape: 45 degree chamfered plates, 1 px lines, no rounded cards, no shadows.

## One signature moment per screen

| Screen | Moment |
|---|---|
| Hero | SYNC boot once per session, live timecode readout over the film |
| Showreel | Film counter and frame corners on the player |
| Films / library | Hover preview on unit cards, 12 at a time |
| Sectors | Tab deck that swaps the film panel |
| Image to video | Keyframe to clip pairs with a signal arrow |
| Timelapse | Stage strip, click a stage to see the build step |
| Process | Four numbered steps (a real sequence) |
| Pricing | Rank plates with live prices, opens the existing configurator |
| Account | Dossier with a login terminal |
| Slop Hunt | Gate, then the live game inside the deck |
| Admin | Gate, then the live dashboard re-skinned |

Motion: the boot runs once per session and is skipped under `prefers-reduced-motion`
or with `?noboot`. Header logo effects stay hard cuts.

## How it is built

- `v3/core.js` builds the bar, footer, language and lamp switches, the login terminal and the
  small Slop Hunt launcher. It exposes `window.BD3`.
- `v3/home.js` reads the films, prices, FAQ and contact data from the live `index.html`
  at run time and draws them with v3 markup. The offer configurator, the game (`hunt.js`),
  the chat and the admin dashboard are the live files, loaded unchanged.
- `v3/i18n3.js` holds the 49 strings that are new in v3, in all 8 languages. Everything else
  uses the live `i18n.js`.
- No API change, no change to any shared file, no new third-party host.

## Pre-render and go-live

The home page ships with its content already in the HTML: 36 film cards, the 9 price cards,
the FAQ, the image-to-video pairs, the timelapse and the contact block. `v3/prerender.js`
fills the boxes marked `<!--pre:ID-->` in `v3.html` and writes two files:

| File | Use |
|---|---|
| `v3.html` | staging copy, noindex, reads `classic.html` |
| `v3/dist/index.html` | go-live file: indexable, canonical, Open Graph and JSON-LD copied from the classic page, reads `classic.html` |

On load the page still redraws those boxes from the live content page, so a stale pre-render
never shows visitors old films. Prices are not baked in, because they depend on the visitor's
market; the cards carry the same placeholder as the classic page until the configurator fills them.

Run after each content change:

```bash
python3 v3/dev_server.py &
```

```bash
node v3/prerender.js
```

The switch is one script, `v3/golive.sh`, run on the server **only after owner approval**.
It backs up to `/opt/bd_work/`, keeps today's page as `classic.html` (noindex), installs the
go-live file as `index.html` and points the sub-pages to `/`. `--rollback <backup>` undoes it.
It was run on 5 Dec 2026; backup in `/opt/bd_work/site_pre_v3_golive_20261205_193058`.

## Still open

1. **Generator.** Done: `gen_site.py` writes `classic.html` (noindex), the film patch scripts keep the
   name of the page they are given, the catalogue cron reads `classic.html`. `deploy_site.sh` is disabled:
   it swaps the whole site folder and would delete `/v3`.
2. **Without script** the header menu and footer are empty (they are built by `core.js`).
   Content and headings are there. Search engines that run script see everything.
3. **Admin.** The dashboard behind the login was not seen. Check it once with an admin account.
3b. **Classic sub-pages** redirect (301) to v3 since 5 Dec 2026: `/privacy.html`, `/slophunt.html`,
   `/account.html`, `/admin.html` (nginx, `site_nginx.conf`). v3 reads the classic privacy text and dashboard
   with `?bd3src=1`, which skips the redirect. `/v3/privacy.html` and `/v3/slophunt.html` are indexable and in the
   sitemap; account and admin stay noindex. Backup: `/opt/bd_work/site_pre_v3_redirect_20261205_1934`.
4. **404.** `v3/404.html` exists but nginx still serves the old one.
5. **Privacy** text exists in Macedonian and English only (as on the live site).
6. **Cloudflare cache.** Purge `/` after the switch; needs the owner's Cloudflare login.

## Dropped from v2 on purpose

The pinned horizontal strip and GSAP. Both cost more script than they gave, and the pinned
strip trapped scroll on phones.
