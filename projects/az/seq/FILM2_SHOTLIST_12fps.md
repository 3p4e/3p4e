# Film 2 (owner 30 Nov): analysis at 12 fps, about 1,150 frames read
Two screen recordings of one 16:9 film (content area 1214×558 inside the recording; the app UI around it is ignored).
Part A 0–46.6 s, part B 0–50.5 s (B 50.5–53.4 is the paused player and is not part of the film). B starts where A ends
(the screaming-skull shot), so the film runs about 97 s. The lead talks or sings to camera in many shots (lip-sync performance).
Remake rule (owner approved 30 Nov, "your call on the details"): same structure, timing and camera; AZ as the lead; our own
creature and effect designs. No copy of the original lead's face, thorn crown or robe.

## Owner decisions (30 Nov)
- Costume: a long robe similar in spirit (pale, flowing) but our own design, with armour plates; unique, not a copy.
- Head: no crown. A semicircular halo floating behind his head, radial in shape, its pattern and style matching the robe plates.
- Lip sync only in shots with actual speech/singing (A8, A12, A14, A20, B10, B18), each reframed as a face close-up.
  First a test to see whether LTX-2.5 audio-to-video lip sync holds up on AZ.
- Soundtrack: an original score and song made by us for this film, cleared for commercial use. Tool: ACE-Step 1.5
  (MIT licence, open weights, runs on the GPU box); lyrics written by us; the film's cut points set the musical sections.
  Not YuE2 (non-commercial licence). The original film's audio is not used.

## Build order
1. Look development: robe + plates + radial halo (3 options as stills of AZ, Qwen-Image on the box) -> owner picks one.
2. Soundtrack: lyrics + structure on the 97 s cut, ACE-Step 1.5 takes -> owner picks one.
3. Lip-sync test: one close-up (A8) with LTX-2.5 audio-to-video on the picked song -> owner decides.
4. Creatures and effects: our own designs (stills first).
5. Full render of the 60 shots, edit to the new soundtrack, 16:9 (+ 9:16 cut-down).

| # | Time | Shot | Action |
|---|---|---|---|
| A1 | A 0.00–0.62 | Low CU face, red dust-storm sky | Lead in a white high-collar robe with a thorn crown, glowing blue chest light; looks into the lens |
| A2 | A 0.62–2.80 | Low wide, red desert | Full figure walks toward camera, robe blowing; raises his right palm; the chest light flares |
| A3 | A 2.80–3.30 | CU | Points a finger to the lens; a blue glint flares on the fingertip (flash transition) |
| A4 | A 3.30–3.66 | Extreme wide | The red planet fades in a blue lens flare; a tiny figure on the horizon |
| A5 | A 3.66–7.30 | Extreme wide, dark void | Tiny glowing figure on black, small light pool at his feet, slow push-in |
| A6 | A 7.30–9.20 | Low CU, robe hem | Bottom of the glowing robe; blue light ripples on a wet floor |
| A7 | A 9.20–11.30 | Wide, dark | A giant skeletal clawed creature crawls through the dark, concentric rings behind it |
| A8 | A 11.30–13.90 | CU face, front | Lead speaks or sings to camera, cold blue light |
| A9 | A 13.90–14.10 | Wide | Creature in front of a huge glowing blue ring, figure to the right |
| A10 | A 14.10–16.60 | Wide, dark | The creature disintegrates, its limbs scattering into dust |
| A11 | A 16.60–19.60 | Wide | Lead stands small in the dark; fiery orbs or suns appear one by one in an arc above him (5 orbs) |
| A12 | A 19.60–22.05 | Medium | Lead between two big suns, his right palm raised with a glowing chest sigil; speaks |
| A13 | A 22.05–24.70 | Wide | An orb fires: a fire jet streams to the left and hits the ground in a fireball explosion |
| A14 | A 24.70–27.05 | MCU | Lead speaks, his right hand pushing toward the lens |
| A15 | A 27.05–28.70 | CU | A grinning demon face with glowing eyes in flames |
| A16 | A 28.70–30.70 | Wide | Lightning fans across the black from one point on the horizon |
| A17 | A 30.70–32.50 | Wide | Lead at the right edge, glowing, the creature's remains on the left |
| A18 | A 32.50–34.40 | CU | The creature's textured skull, one eye open |
| A19 | A 34.40–35.90 | Low CU, robe hem | The glowing robe with hanging ribbons, back-lit |
| A20 | A 35.90–36.80 | CU face | Spiked luminous crown, speaking |
| A21 | A 36.80–38.45 | Wide | Lead beside the lying creature; a storm of white petals or snow blows across |
| A22 | A 38.45–39.40 | Macro | White flowers on thorny stems (shallow focus) |
| A23 | A 39.40–40.55 | Wide | A mound of white flowers beside the lead |
| A24 | A 40.55–43.00 | Medium, low | Lead raises his right arm to the sky; a glowing wall of water and sparks rises behind him |
| A25 | A 43.00–43.60 | Wide | A giant wave curls over the flower mound |
| A26 | A 43.60–45.20 | Wide | The wave crashes; spray fills the frame |
| A27 | A 45.20–46.60 | CU | A grey screaming skull face in spray and flying leaves |
| B1 | B 0.08–1.70 | Wide | Spray clears: the lead glowing on the right, a giant ringed creature lying on the left |
| B2 | B 1.70–5.15 | Extreme wide | Floating lanterns rise around the small figure (hundreds of warm lights) |
| B3 | B 5.15–6.80 | CU | A big candle flame in the foreground, the lead's face behind it, out of focus |
| B4 | B 6.80–7.88 | Medium | Lead among floating candles; raises his arm |
| B5 | B 7.88–9.10 | Wide | The lanterns swirl into a golden vortex and sweep away |
| B6 | B 9.10–16.45 | Wide (long hold) | Lead glowing beside the lying creature, ribbons drifting; a brown dust-light pulse at 12.4 |
| B7 | B 16.45–17.55 | Black | Pause |
| B8 | B 17.55–19.10 | Extreme wide | The creature's long body on the left, the tiny glowing figure on the right |
| B9 | B 19.10–20.10 | CU | The creature's scaly head |
| B10 | B 20.10–21.66 | ECU | The lead's mouth and stubble, singing, white embroidered collar |
| B11 | B 21.66–22.40 | Medium | Lead in white with a gold sigil, gesturing |
| B12 | B 22.40–22.70 | Medium | Warp-speed purple star streaks burst around him |
| B13 | B 22.70–23.45 | Wide | The ringed creature in purple cosmic light |
| B14 | B 23.45–26.20 | Wide | A tall purple ghost creature rises over the small figure |
| B15 | B 26.20–29.55 | CU | The ghost's hooded grinning face, many teeth, slow push-in |
| B16 | B 29.55–31.65 | Wide | Ghost and figure |
| B17 | B 31.65–33.40 | CU | Lead looks up, star field behind, spiked crown |
| B18 | B 33.40–35.85 | CU | Lead reaches his right hand toward the lens, speaking |
| B19 | B 35.85–36.05 | CU | Fist pushes toward the lens (flash cut) |
| B20 | B 36.05–36.45 | Wide | A purple energy burst |
| B21 | B 36.45–37.05 | Wide | Ghost creature with purple sparks, figure |
| B22 | B 37.05–37.48 | CU | A dark creature in front of carved wall text |
| B23 | B 37.48–38.65 | Wide | A purple light pillar from the ground |
| B24 | B 38.65–39.97 | Medium | A tentacled creature rises in the light pillar, purple rings |
| B25 | B 39.97–41.02 | CU | An engraved stone plate cracks with glowing orange fissures |
| B26 | B 41.02–42.35 | CU | Lead looks up, fist clenched in the foreground |
| B27 | B 42.35–42.85 | Wide | Light pillar with a tiny figure |
| B28 | B 42.85–44.70 | Wide | The pillar explodes into a purple shock wave and fades |
| B29 | B 44.70–47.00 | CU | Lead, calm stare into the lens, star field |
| B30 | B 47.00–48.10 | Wide | Full figure in white, glowing, symmetrical |
| B31 | B 48.10–48.40 | ECU | Chest jewel on the embroidered robe |
| B32 | B 48.40–49.00 | CU | Lead with eyes closed in a light glow, crown |
| B33 | B 49.00–50.50 | CU | Face dissolves through a star field into a man in red with a white collar; slow fade to black |

Total: 27 + 33 = 60 shots, about 97 s. Many are CU/medium shots of the lead speaking; the rest are VFX shots (creatures,
fire, water, lanterns, light pillars) that do not need AZ.
