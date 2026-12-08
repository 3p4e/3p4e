# Keyframe pack — Baunat "Antwerp Light" (BE-jewellery-baunat)

> Source dossier: `prospects/jewellery/BE-jewellery-baunat.md` §7. Director approval required before any video render.
> Rules: no invented products, no certificate text, no price claims, hands only (no faces). Motion prompts are CONTINUATION-form (anti-slop standard).
> **Note:** baunat.com is Cloudflare-bot-protected — pull reference images via manual browser session, not automated fetch.

## Reference sourcing (before keyframe gen)

| Asset | Source | Feeds shots |
|---|---|---|
| Engagement ring macro (solitaire, round brilliant) | baunat.com collection page (manual browser) | 1, 2, 3, 4 |
| Brand accent hex | baunat.com (manual browser) — **verify, do not guess** | all (accent only) |
| Antwerp skyline reference | public skyline photo (rooftops, cathedral spire silhouette) | 3 |

## Shots

### Shot 1 — macro orbit, ring on velvet, light beam (5 s, LTX-2.5 dev)
- **Keyframe prompt (image):** Extreme macro, a solitaire engagement ring on dark charcoal velvet, a single beam of light circling the diamond like a lighthouse, deep black background, champagne-gold band catching the beam, diamond white sparkle, reverent and slow, cinematic photoreal, 16:9.
- **Motion prompt (continuation):** The beam of light circles slowly around the diamond, facets flare one by one as the light passes, the camera orbits in macro keeping the stone centred, the velvet absorbs all spill, and the beam catches the crown as the flare blooms.
- **Held ending → next keyframe:** beam catches crown → flare (shot 2 facet flares).

### Shot 2 — slow push-in, facets flare one by one (5 s, distilled)
- **Keyframe prompt (image):** Slow push-in macro on the diamond, individual facets flaring in sequence, deep charcoal background, the stone's internal fire visible, champagne and white light, reverent macro, cinematic photoreal, 16:9.
- **Motion prompt (continuation):** The camera pushes in slowly as the facets flare one after another, each flare blooming and fading, the light builds inside the stone, and the last flare blooms into a ghost of a skyline inside the diamond.
- **Held ending → next keyframe:** last flare blooms → skyline ghost (shot 3 dissolve).

### Shot 3 — match dissolve, skyline inside the stone → Antwerp rooftops (5 s, LTX-2.5 dev)
- **Keyframe prompt (image):** Match dissolve midpoint, the diamond's internal reflection sharpening into Antwerp rooftops and a cathedral spire silhouette at golden hour, the stone's facets still visible as the city emerges, champagne-gold light, cinematic photoreal, 16:9.
- **Motion prompt (continuation):** The skyline reflection inside the stone sharpens and resolves into real Antwerp rooftops, the camera holds as the city takes over the frame, golden-hour light moves across the rooftops, and the rooftops hold before hands enter the frame.
- **Held ending → next keyframe:** rooftops hold → hands enter (shot 4).

### Shot 4 — close-up, hand lifts ring to window light (5 s, distilled)
- **Keyframe prompt (image):** Close-up, a hand lifting the engagement ring toward window light, soft morning glow through the glass, the diamond catching a bloom of light, dark interior background, hands only no face, cinematic photoreal, 16:9.
- **Motion prompt (continuation):** The hand lifts the ring slowly toward the window light, the diamond catches a bloom of light and sparkles, the camera holds close, the light flares gently through the stone, and the bloom holds as the frame settles for the end card.
- **Held ending → end card.**

## Render gate
- [ ] Director approves keyframes (4 start frames) before video render
- [ ] Reference ring images pulled via manual browser (Cloudflare on baunat.com)
- [ ] Brand accent hex verified (not guessed)
- [ ] Hands only — no faces, no certificate text, no price claims
