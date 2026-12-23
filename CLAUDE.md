# Project notes for Claude sessions

Studio line: "BIG DOGMA · AI STUDIO | MK". Standing rules (no emails without owner approval, back up before updates,
never print secrets, private data stays out of the repo, positive prompt wording, films premium and non-slop) always win
over any skill below.

## Film delivery rules (owner, 2026-12-23; they apply to every film from now on)
1. **Outro.** Every film ends with the studio outro: the current, owner-approved BD logo (`projects/b2b-studio/brand/`, `mark_gold.png` and
   the `logo.png` lockup text from `brand.json`), then the studio website and the studio email (`inf.unit@bigdogma.tech`, from `brand.json`)
   as the very last frames, large, high-contrast and inviting. A video file cannot hold a live link, so the website is shown as text in the
   film and made a real clickable link wherever the film is played in a page, email or player. The outro template is pending owner
   approval; until it is approved, do not apply it to deployed films.
2. **Outro text is English only.** Any other outro text about the film (title, line, offer) is in English, whatever the film's market.
3. **Speech is English only.** A film deployed on the studio site or sent in a pitch email has either no speech or English speech. Films
   with English speech stay as they are. Speech in any other language is removed (music-only audio from stock) before the film is deployed or
   sent. A version in the customer's native language is an option offered on request, never the default.
4. **Silent gaps.** A film whose audio has silent stretches where speech used to be gets clean stock audio before it goes out.
5. Back up the file before any change, as with every update. Never overwrite the only copy.

## Third-party skills in routine use (reviewed 2026-12-21, pinned; details in projects/b2b-studio/docs/SKILLS_INSTALLED_2026-12-21.md)
| Skill | Use it for | Do not use it for |
|---|---|---|
| antialgorithm | Open creative choices: film concepts, titles, taglines, page layout, visual style. Run before settling on a first idea. | Anything a standing rule already fixes (prices, legal lines, wording of the opt-out). |
| scrolltide-ai-studio | Scroll-driven pitch pages and the studio site (needs Playwright + Chromium for screenshot checks). | Sending anything, or paid Scrolltide library use (separate MCP, not set up). |
| visualize (installed by tools/install_skills.sh) | Interactive explainers for pitch pages, e.g. a product cutaway. Needs Node 24+ and Chrome. | Client products we have no media rights for. |
| cartoon-3d-short, captions | Optional vertical teasers and word-synced captions, rendered locally with three.js + Remotion (no AI video model). | Replacing the main AI films; voice-over via paid keys only with owner approval. |
| sprite-stacking | Pixel-art turntables for games. Low relevance to the studio pitch; keep for experiments. | Production work. |

Rules for all of them: read a skill's SKILL.md before first use, run it only on the task asked for, never feed it private
data, and ask the owner before any paid call or outbound message.
