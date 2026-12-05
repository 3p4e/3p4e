# Visual and motion upgrade: studio site and company pages (proposal, 5 Dec 2026)

Owner: "start thinking on greatly upgrading the visual looks of the studio website and the deployed pages, and make the live websites
filled with animations and motion."

## Starting point

**What we have:**
- A dark theme with a gold accent.
- Static card grids that fade in.
- A video hero.
- The logo particle effect (`logo_fx`), the build-up viewer (keyframe → clip), the lightbox and the offer ladder.

**The gap.** Motion is there, but it is decoration. Nothing reacts to scrolling, the cards are flat, and pages snap between sections.

**The aim.** An AI *film* studio's site should itself feel like a film: camera moves, cuts, reveals and depth. Every effect must also stay fast on a phone in Skopje on 4G.

## Principles (non-negotiable)

1. **Films first.** Motion frames the films and never competes with them. There is no motion over a playing film.
2. **Performance budget.**
   - LCP < 2.5 s on mid phones.
   - Animation JS < 60 KB gzip.
   - Only `transform` and `opacity` are animated.
   - Videos load as they near the viewport, as today.
   - "Save-Data" or 2G/3G gets posters only.
3. **`prefers-reduced-motion`.** Every effect has a still version, as `newest.js` and `huntfab.js` already do.
4. **One motion language.** Shared easing (`expo.out` / `power3`), timings (0.6–1.2 s reveals, 0.25 s micro) and gold accent. This is the "camera grammar" for both the studio site and the 900+ company pages.

## Studio site (bigdogma.tech)

| # | Idea | What the visitor sees | How |
|---|---|---|---|
| S1 | **Cinematic hero** | The headline assembles word by word over the showreel. As you scroll, the reel scales down into a framed screen, like a camera dolly out, and the next section slides up from behind. | Scroll-scrubbed timeline (GSAP ScrollTrigger, or native CSS scroll-driven animations where supported); split-text reveal |
| S2 | **"From prompt to film" pinned story** | The page pins while scrolling. The prompt types itself, the keyframe develops like a photo, the clip plays, and a counter shows "0 days of shooting". | Pinned ScrollTrigger section reusing the build-up viewer assets |
| S3 | **Living gallery** | Hovering or long-pressing a card plays a 3 s muted preview. Cards tilt a little toward the cursor with a light sheen. Category changes animate cards into their new places instead of jumping. | Preview clips (lite 480p loops exist); FLIP animation (GSAP Flip or the View Transitions API) on filter; 3D tilt ≤ 6° |
| S4 | **Lightbox that grows from the card** | The poster expands from its card into the player, and closes back into it. | View Transitions API (shared element), with the current dialog as fallback |
| S5 | **Kinetic numbers and sector marquee** | Counts up for "305 films · 38 industries · 8 languages", and a slow marquee of industry chips with the newest-film thumbnails we just added. | IntersectionObserver plus a CSS marquee |
| S6 | **Ambient depth** | A soft, dark, slow-moving gradient field behind sections that responds to scroll position and cursor, like light on film grain. | One small WebGL fragment shader (≈ 3 KB), paused off-screen, CSS gradient fallback |
| S7 | **Section cuts** | Moving between sections feels like film cuts: masked wipes and a letterbox bar that opens. | Clip-path reveals on scroll |
| S8 | **Slop Hunt** | A floating button (done today). Later: the button "scans" the page with a red reticle, and finds are celebrated with a burst (the `#burst` canvas exists on the pitch pages). | Reuse the burst canvas |

## Company pitch pages (904 + zh)

| # | Idea | What the company sees | How |
|---|---|---|---|
| P1 | **Personal title sequence** | The splash becomes an opening title: "Prepared for **{Company}**" masks in over their own film, then a light sweep. It reads as a film made for them. | Split-text and mask reveal on the existing splash |
| P2 | **Scroll-scrubbed hero film** | Scrolling the hero scrubs their main film frame by frame, like a jog wheel, then lets it play. | Bound to `video.currentTime` (short, all-keyframe hero encode, ~2 MB) |
| P3 | **Device stage for 16:9 / 9:16** | The format switch rotates a device mockup between a screen and a phone, with the film inside. | CSS 3D transform, no new media |
| P4 | **Offer ladder with presence** | Package cards rise in sequence, prices count up, and the recommended package has a slow gold edge-glow. Configure opens with a spring. | IntersectionObserver plus CSS; configurator unchanged |
| P5 | **Sticky decision bar** | After the films, a slim bar follows the scroll: "Your 3 films · from €X · Configure". | Fixed bar, hidden near the offer section |
| P6 | **Progress rail** | A thin gold line on the side fills as you read: Films → Offer → Studio. | Scroll-linked `scaleY` |
| P7 | **"More from the studio" (done today)** | Same card motion as the studio gallery (S3). | Shared module |

## Delivery plan

1. **Shared motion module** `bd-motion.js` (+ CSS). Loaded on both sites, feature-detected, all switches in one place. GSAP core plus ScrollTrigger, Flip and SplitText from cdnjs. The GSAP docs list these plugins on the public CDN, but confirm the licence wording before relying on it for commercial use. Native CSS scroll-driven animations are used where they cover the case.
2. **Prototype first:** S1 + S3 + P1 + P4 on a staging copy (`/staging/`). Check with Lighthouse and on phone, then the owner decides from the live prototype.
3. **Roll out:**
   - Studio site: one page.
   - Pitch pages: patched like `patch_more.py`, idempotent, with backups.
   - New pages get it from `deploy_pitch.sh`.
4. **Measure:** time on page and offer-section reach (the admin dashboard already counts page opens), before and after.

## Estimate

| Step | Time |
|---|---|
| Prototype | ≈ 1 working session |
| Studio rollout | ≈ 1 session |
| Pitch rollout | ≈ 1 session (one patch script, 936 files) |

No new paid services. No change to the films or the offer logic.
