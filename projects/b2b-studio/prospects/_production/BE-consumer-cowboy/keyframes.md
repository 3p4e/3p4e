# Keyframe pack — Cowboy "The City, Unplugged" (BE-consumer-cowboy)

> Source dossier: `prospects/consumer/BE-consumer-cowboy.md` §7. Director approval required before any video render.
> Rules: no invented products, no readable generated text, no faces in close-up. Motion prompts are CONTINUATION-form (anti-slop standard): describe only what moves next, one paragraph, never re-describe the scene the start keyframe carries.

## Reference sourcing (before keyframe gen)

| Asset | Source | Feeds shots |
|---|---|---|
| Frame side-profile (graphite) | cowboy.com product page / press kit | 1, 2, 4, 5 |
| Cockpit / handlebar display close-up | cowboy.com press kit | 3 |
| Brand accent hex (green/teal) | cowboy.com CSS / press kit — **verify, do not guess** | all (accent only) |

## Shots

### Shot 1 — low tracking, wet cobblestones, dawn (5 s, LTX-2.5 dev)
- **Keyframe prompt (image):** Low tracking angle, a graphite-black Cowboy e-bike rolling over wet cobblestones at dawn, city asleep, soft morning haze, warm white streetlight reflections on wet stone, minimalist Belgian street, no rider face visible, cinematic photoreal, 16:9.
- **Motion prompt (continuation):** The bike rolls steadily forward over the wet cobblestones, the front wheel kicks up a fine spray that catches the streetlight, haze drifts slowly across the empty street, the camera tracks low alongside keeping the frame centred, and the wheel splash rises and freezes at the top of its arc.
- **Held ending → next keyframe:** wheel splash frozen → street opens into shot 2's tram-line boulevard.

### Shot 2 — side dolly, rider accelerates past tram line (5 s, LTX-2.5 dev)
- **Keyframe prompt (image):** Side dolly view, the same graphite Cowboy e-bike with a rider in a flowing dark coat accelerating past a tram line, dawn light, wet asphalt reflections, motion implied in the coat, city street with tram wires overhead, no readable signage, cinematic photoreal, 16:9.
- **Motion prompt (continuation):** The rider accelerates smoothly past the tram line, the coat flows back in the wind, the camera dollies alongside at matching speed, lampposts slide past in the foreground, and the bike passes the last lamp post as the bridge approach rises ahead.
- **Held ending → next keyframe:** bike passes lamp post → bridge approach (shot 4 crest).

### Shot 3 — cockpit POV, display glow (5 s, distilled)
- **Keyframe prompt (image):** Cockpit POV from the rider's position on a Cowboy e-bike, handlebar display glowing with a soft app interface (abstract shapes, no readable text), city lights streaking in the background bokeh at dawn, graphite handlebar in foreground, cinematic photoreal, 16:9.
- **Motion prompt (continuation):** The handlebar display pulses gently with soft light, the city lights streak past in the background as the bike moves forward, the bokeh shifts and stretches, and the glow intensifies into a tunnel of light.
- **Held ending → next keyframe:** display pulse → tunnel of light (transition into shot 4 crane up).

### Shot 4 — crane up over bridge crest, skyline (5 s, LTX-2.5 dev)
- **Keyframe prompt (image):** Crane-up angle, the graphite Cowboy e-bike lifting over a bridge crest, city skyline revealed behind at dawn, soft haze, warm white and graphite palette with one teal accent, the rider silhouetted, cinematic photoreal, 16:9.
- **Motion prompt (continuation):** The camera cranes up as the bike crests the bridge, the skyline reveals itself behind the rider, haze drifts over the rooftops, the bike holds its line, and the skyline holds in the frame before the plaza opens below.
- **Held ending → next keyframe:** skyline hold → plaza landing (shot 5 café).

### Shot 5 — static lock-off, bike parked, rider into café (5 s, distilled)
- **Keyframe prompt (image):** Static lock-off, the graphite Cowboy e-bike parked at the edge of a quiet plaza at dawn, the rider walking away toward warm café light, the bike's frame catching a soft glow, minimalist Belgian square, no readable text, cinematic photoreal, 16:9.
- **Motion prompt (continuation):** The rider walks away from the parked bike toward the warm café light, the bike's frame glows softly in the dawn, the camera holds static, steam rises faintly from a café vent, and the glow holds as the frame settles for the end card.
- **Held ending → end card.**

## Render gate
- [ ] Director approves keyframes (5 start frames) before video render
- [ ] Brand accent hex verified from cowboy.com (not guessed)
- [ ] No readable text / faces in close-up in any keyframe
- [ ] Motion prompts rendered as continuation-form (no scene re-description)
