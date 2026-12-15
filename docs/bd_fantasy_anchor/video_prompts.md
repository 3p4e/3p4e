# BD Fantasy Worlds — Reviewed Modal Video Prompts

**Status:** reviewed and authorized for offline Modal rendering by the user on 2026-12-15. No deployment is authorized by this document.

## Review decisions

- Six films, three start-to-end shots per film: KF1→KF2, KF2→KF3, KF3→KF4.
- 49 frames at 24 fps per shot (2.04 seconds); assembled duration approximately 6.1 seconds before the exact final hold.
- Full keyframe resolution: 1536 × 864. LTX-2.5 dev model, 30 steps, CFG 3.5, fresh deterministic seeds.
- One principal action per shot, explicit camera movement, real translation and parallax, no multi-event battle prompts.
- The last 0.5 seconds of each assembled film will be an exact final-keyframe hold added during post, not generated motion.
- Technical completion is not visual approval. Every film requires representative-frame and motion review before deployment.

## Shared negative prompt

```text
blurry, low detail, flicker, jitter, warped geometry, morphing objects, melting hulls, changing ship design, extra spacecraft, missing spacecraft, duplicate spacecraft, merged spacecraft, non-triangular hulls, altered branding, unintended text, letters, runes, subtitles, watermark, cartoon, oversaturated, blown highlights, static image interpolation, slideshow
```

## BD 01 — Caldera Vault

### Shot 1: KF1 → KF2

```text
The large triangular D spacecraft advances out of the obsidian passage while the two smaller B hulls skim the lava channel at separate depths. The camera dollies forward through the basalt columns, producing strong parallax between near rock, ships, and the distant magma river. Embers stream backward and heat shimmer bends only the background. The ships translate and bank as rigid engineered objects, preserving exactly three unchanged hulls, and the movement resolves naturally into the second keyframe composition.
```

### Shot 2: KF2 → KF3

```text
The D hull passes laterally in front of the great lavafall while the two B hulls separate along different depths below it. The camera makes a controlled rightward arc around the D hull, keeping all three craft visible as the lava light sweeps across their fixed panel geometry. Sparks and small volcanic fragments trail downward without striking or obscuring the ships. The motion remains continuous and spatially legible, ending on the third keyframe with no morphing or additional craft.
```

### Shot 3: KF3 → KF4

```text
The D hull climbs clear of the lavafall as the two B hulls rise from below and move into their final positions beneath it. The camera pulls back gently and decelerates while smoke opens around the three silhouettes. The ships slow into the exact large-D-above-two-B emblem shown in the final keyframe, with no destruction or transformation. Lava and embers become subdued ambient motion for the ending.
```

## BD 02 — Geode Abyss

### Shot 1: KF1 → KF2

```text
The D spacecraft glides forward above the black underground lake while the two B hulls skim the water at different distances. The camera tracks low across the lake, making near crystal stems move quickly against the slower distant cavern. Thin wakes and reflections follow the ships, and loose mineral mist drifts through their lights. Exactly three rigid hulls retain their reference geometry as the shot settles into the second keyframe view.
```

### Shot 2: KF2 → KF3

```text
The D hull passes before the largest crystal geode while the two B hulls traverse separate crystal openings. The camera arcs smoothly around a foreground column, revealing the ships through changing occlusion and depth. A restrained wave of violet and cyan illumination travels through mineral facets and across the lake, never altering the ships themselves. The action resolves into the third keyframe without morphing, duplication, or new objects.
```

### Shot 3: KF3 → KF4

```text
The D hull rises slightly above the illuminated lake as the two B hulls move outward and then slow beneath it. The camera pulls back to reveal the final emblem while crystal light falls to a soft rim and ripples spread gently below. The three unchanged spacecraft finish in the exact D-above-two-B arrangement of the final keyframe. Only sparse crystal dust and water movement remain at the end.
```

## BD 03 — Orrery Spire

### Shot 1: KF1 → KF2

```text
The D spacecraft ascends through the central tower void while the two B hulls enter from separate galleries. The camera cranes upward with the D hull, letting spiral balconies and suspended rings pass at different speeds for clear vertical parallax. Blank loose sheets and dust drift in the updraft, and the astronomical rings rotate slowly. Exactly three unchanged ships remain readable as the ascent resolves into the second keyframe.
```

### Shot 2: KF2 → KF3

```text
The D hull banks through the orrery rings while the B hulls follow separate orbital paths above and below it. The camera makes a measured orbit around the central shaft, maintaining clean separation between the moving ships and the brass mechanisms. A narrow shaft of cool light sweeps across fixed hull panels as the rings align. The single continuous manoeuvre ends on the third keyframe with stable geometry and no glyphs or text.
```

### Shot 3: KF3 → KF4

```text
The D hull moves into the upper emblem position while the two B hulls settle beneath it on opposite sides. The camera pulls back and slows as the concentric rings gently decelerate around, but never touch, the formation. The three craft finish exactly as the final keyframe shows, large D above two smaller B hulls. Floating dust and a restrained ring drift provide the only residual motion.
```

## BD 04 — Rainforest Afterlight

### Shot 1: KF1 → KF2

```text
The D spacecraft descends through the rainforest canopy opening while the two B hulls skim between wet leaves and along the gorge at separate depths. The camera tracks forward beneath the canopy, creating strong parallax through foreground foliage, ships, and distant waterfalls. Droplets scatter from the wakes and broad leaves flex subtly in the moving air. All three rigid hulls remain unchanged as the shot reaches the second keyframe.
```

### Shot 2: KF2 → KF3

```text
The D hull climbs out of the waterfall mist while the two B hulls fan outward across the gorge. The camera pans upward and follows the ascent, with spray and rain streaming past the lens and sunlight gradually crossing the hull surfaces. Waterfalls and foliage provide continuous layered movement without covering the ships. The manoeuvre resolves into the third keyframe with exactly three stable craft and no morphing.
```

### Shot 3: KF3 → KF4

```text
The D hull levels above the dark lagoon as the two B hulls glide into their final lower positions. The camera pulls back through light rain and then slows, allowing mist to open around the emblem. The unchanged ships settle into the exact D-above-two-B composition of the final keyframe. Rain becomes sparse, lagoon ripples soften, and only a few fireflies continue to drift.
```

## BD 05 — Wyrm's Hoard

### Shot 1: KF1 → KF2

```text
The D spacecraft advances into the treasure cavern while the two B hulls skim low over separate dunes of dark coins. The camera dollies forward just above the hoard, making foreground treasure rush beneath the distant stone vaults. Narrow trails of gold dust and loose coins follow the B hulls without engulfing them. Exactly three rigid reference ships persist as the movement resolves into the second keyframe.
```

### Shot 2: KF2 → KF3

```text
The D hull crosses the cavern as the shadow of an enormous offscreen winged reptile passes independently across the far wall. The camera pans with the D hull while the two B hulls break outward at different depths and small coin cascades slip downhill. Warm firelight travels across the unchanged hull panels and smoke streams behind the action. The ships remain fully physical and separate as they reach the third keyframe.
```

### Shot 3: KF3 → KF4

```text
The D hull rises into the upper emblem position while the two B hulls climb from the hoard and slow beneath it. The camera pulls back gently as smoke opens around the three silhouettes and the distant cavern darkens. The ships finish in the exact large-D-above-two-B formation shown in the final keyframe. Coin dust settles and the warm background glow becomes quiet, with no creature entering the foreground.
```

## BD 06 — Triad Window

### Shot 1: KF1 → KF2

```text
The D spacecraft glides forward between cathedral columns while the two B hulls cross separate shafts of coloured light at different heights. The camera dollies down the nave, producing strong parallax between near stone arches, the ships, and the distant abstract stained glass. Dust drifts slowly through sapphire, ruby, and amber beams. Exactly three unchanged hulls remain readable as the shot resolves into the second keyframe.
```

### Shot 2: KF2 → KF3

```text
The D hull rises before the great stained-glass window while the two B hulls sweep outward through the nave below it. The camera arcs gently toward the window as three original triangular glass regions brighten and coloured rays shift across the fixed hull panels. Dust and light provide the environmental motion; the ships never become glass or merge with the window. The continuous movement ends on the third keyframe without text or symbols.
```

### Shot 3: KF3 → KF4

```text
The D hull settles into the upper emblem position as the two B hulls move beneath it and decelerate on opposite sides. The camera pulls back slightly and becomes nearly still while the stained-glass illumination softens around the silhouettes. The three unchanged ships finish in the exact D-above-two-B arrangement of the final keyframe. Only slow dust and subtle coloured-light drift remain for the ending.
```
