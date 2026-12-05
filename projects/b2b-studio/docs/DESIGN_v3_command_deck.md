# bigdogma.tech v3: "command deck"

Status: preview, noindex, built next to the live site. Nothing live was changed.
Preview: https://bigdogma.tech/v3.html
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

## Before go-live (owner decisions)

1. **Content source.** v3 reads its content from `index.html`. If v3 replaces `index.html`,
   the old page must stay reachable (for example as `/classic.html`) or the content must
   move to a JSON file. Until that is done v3 cannot be the home page.
2. **Search engines.** The film list, prices and FAQ are drawn by script. The current page
   has them in the HTML. Going live without a pre-rendered version would be a step back
   for search. Pre-render in `gen_site.py` (or a new generator) first.
3. **Admin.** The dashboard behind the login was not seen: there is no admin login in the
   build session. Only the gate was tested. Check it once with an admin account.
4. **404.** `v3/404.html` exists but nginx still serves the old one.
5. **Privacy** text exists in Macedonian and English only (as on the live site).
6. **Cloudflare cache.** CSS and JS are cached for 7 days; bump `?v=` on each change.
   A full purge needs the owner's Cloudflare login.
7. Add `og:image` and descriptions to sub-pages, remove `noindex`.

## Dropped from v2 on purpose

The pinned horizontal strip and GSAP. Both cost more script than they gave, and the pinned
strip trapped scroll on phones.
