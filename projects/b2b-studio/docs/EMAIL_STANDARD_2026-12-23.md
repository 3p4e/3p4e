# BIG DOGMA email standard ("v3 motion"), from 23 Dec 2026

Owner decision: every reply and every pitch email uses this design. The plain-text/v1/v2 look is retired.

## What the email looks like
- **Animated banner (GIF, 600x264, about 1.6 MB, 8.6 s).** Four BIG DOGMA logo clips from the studio site (gold, frost_fire, plasma, chrome) crossfade behind a 3D title. Email cannot play video, CSS animation or JS, so a GIF is the only moving picture that works. Outlook desktop shows frame 1 only, so frame 1 is a finished still with the title.
- **3D gold headings** in the site's DogmaRusso face (Russo One), rendered as PNG with real alt text, plus a light-mode twin so they stay readable on white. All other text is real text.
- Film cards (16:10 thumbnails), a facts row, a button, the signature, the AI-disclosure and opt-out lines. Dark and light mode, phone width 390 px checked.

## Two delivery modes (`bd_email_v3.render(content, assets=...)`)
| Mode | Use | How |
|---|---|---|
| `hosted` | bulk pitches | images served from `https://bigdogma.tech/email/motion/` (upload `motion/dist/*` there first; backup, then purge Cloudflare) |
| `cid` | replies to careful recipients | everything embedded, films attached as mp4 (540p, CRF 27) so no link has to be opened |

## Build a reply
1. Copy `examples/reply_spec.example.json` to the scratchpad (never into the repo with real addresses), fill in text, recipients, films and thumbnails.
2. `python3 build_email.py <spec.json> <outdir> --assets cid [--media DIR_WITH_LOGO_MP4S]` produces `email.eml`, `email.html`, `email.txt` and previews (desktop 760, phone 390, light).
3. Show the owner the previews. **Send only after the owner approves that exact message.**
4. `python3 send_eml.py <email.eml>` is a dry run; `--check` tests the SMTP login; `--send` sends over SMTP (smtp.hostinger.com:465) and files a copy in INBOX.Sent. Needs BD_EMAIL_USER/BD_EMAIL_PASS in the environment (never printed). SMTP is blocked from the cloud container; run it on the Mumbai server (upload the .eml with tools/remote.py).

## Pitch templates
`rebuild_drafts.py` now renders with `bd_email_v3` in hosted mode. Per-language banners and headings come from `motion/make_standard_assets.py` (kinds: sector, concept; languages: en, mk, sr, sq, hr, sl; others fall back to en/sr). Output goes to `motion/dist/` (git-ignored, about 20 MB). Deploy to `/email/motion/` on the site before any pitch is sent.

## Standing checks for every email
Studio line "BIG DOGMA · AI STUDIO | MK"; no "AZ"; no secrets or private data in the repo; recipients only from the company's own site; AI-disclosure and opt-out lines present; positive wording; premium, non-slop look.

## Not yet tested
Real Gmail, Outlook and Apple Mail rendering (only local Chromium previews). Run a seed test to the studio's own inboxes before the first bulk wave.
