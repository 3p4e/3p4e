# "AI could never…" → "AI could." Vertical trend videos (owner 2026-11-29)

## Reference analysed (owner's screen recording of an Instagram Reel, 19.6 s, 9:16)
> Corrected 30 Nov: the Reel is a raw → lit transformation (real moves with a plain stick, then the same moves in a dark room with glowing
> blades and light-wedge trails). Full analysis of all blade references, what AI can/cannot do and the light-pass method: `ENERGY_BLADES_REFERENCE.md`.
- Phone locked off at chest height, ordinary living room (grey walls, carpet, wooden chest of drawers), natural light.
- 0–10 s: a woman holds a long decorated staff horizontally at arm's length toward the lens, dead still, deadpan stare (the tension).
- 10–19 s: sudden fast one-hand spin of the staff in front of her body (propeller blur), then a clean catch; face stays unimpressed.
- Caption "AI could never…", trending audio. The joke: fast spinning objects and hands are what AI video gets wrong.
- Our answer: the same beat, made entirely with AI, with **original characters** (never the creator's likeness, room or caption design),
  an AI label from frame 1 (studio rule) and the BIG DOGMA end card.

## Format
9:16, 704×1280, LTX-2.5 (studio default), 3 shots × 5 s chained (shot 2 starts from the last frame of shot 1, shot 3 from shot 2),
two seed chains per variant (A/B), best chain kept after 5-frame strips. Edit: ~13 s + 2.5 s end card; caption "AI could never…" on the
hold, switching to "AI could." on the spin; small "AI-generated" corner label from frame 1; music bed or trending-style beat (own ACE-Step bed).
Risk to watch in review (VIDEO_STANDARD_PRACTICE.md §3): hands on the staff and the staff bending/duplicating during the spin.

## Shot templates (owner 2026-11-29: energy blades, sci-fi setting)
1. **Hold** (no start image): `Vertical smartphone video, static camera at chest height. {who} stands in {room}. They hold {prop} horizontally at arm's length toward the camera with both hands, completely still; the two energy beams glow and hum softly. They stare straight into the lens with a deadpan, unimpressed expression; only the eyes blink. The gold glow of the beams lights the face, realistic smartphone video look, sharp focus on the face. The still, staring pose holds on the final frame.`
2. **Spin** (start = last frame of 1): `Static vertical smartphone video. In one sudden move the left hand lets go and the right hand spins {prop} in front of the body; the two glowing beams draw one bright, clean circle of golden light around the steady right hand at the centre, sparks of light trailing. The face stays calm and unimpressed, lit by the spinning glow. Realistic motion blur, one rigid straight {propname}. The bright spinning circle holds on the final frame.`
3. **Catch** (start = last frame of 2): `Static vertical smartphone video. The spin slows and both hands catch {prop} cleanly and bring it back to horizontal toward the camera, exactly like the opening pose, the beams still glowing; then a tiny smug smile at the lens. The calm final pose with the small smile holds on the final frame.`

## Variants (sci-fi, BIG DOGMA palette: near-black + warm gold light; no readable text on any screen)
| id | who | room | prop |
|---|---|---|---|
| v1_bridge | a woman in her thirties with dark curly hair tied back, wearing a fitted dark grey flight suit, | the dark bridge of a starship, consoles glowing with warm gold light and abstract displays, stars drifting past a wide window behind her | a double-ended energy staff, a short black metal grip with a glowing warm-gold energy beam at each end, |
| v2_hangar | a man in his late twenties with a short beard, wearing a black flight jacket, | a vast hangar bay with soft haze, a sleek dark spacecraft behind him and rows of warm gold landing lights | a double-ended energy staff, a short black metal grip with a glowing warm-gold energy beam at each end, |
| v3_corridor | a woman in her fifties with a silver bob, wearing a black officer's uniform, | a futuristic corridor of dark hexagonal panels lined with warm gold light strips | a double-ended energy staff, a short black metal grip with a glowing warm-gold energy beam at each end, |
| v4_outpost | a young man with short dark hair, wearing a dark armoured exploration suit without a helmet, | the edge of an outpost on a red desert planet at dusk, a glowing dome behind him and two moons in the sky | a double-ended energy staff, a short black metal grip with a glowing warm-gold energy beam at each end, |

## AZ stunt show-off (owner 2026-11-29: "with the LoRA AZ face, an energy-blade stunt / posture show-off like the reference video")
Character from the trained LTX-2.5 LoRA `az_paladin_lora.safetensors` (trigger `az_demon_hunter`, strength 0.95; copied from the Agent Zero
container on KVM4, SHA256 2f3021ba…9bdad) plus the Azulon canon line. Four chained shots: hold → spin → flourish (figure-eight around the body
and behind the back, ribbons of gold light) → pose (low ready stance, staff diagonal, beam to camera, small smug smile). Scenes: starship bridge
(dormant tattoo) and hangar (Radiant: tattoo blazing white/blue, eyes glowing). Variants file: `variants_azlora.json`.
