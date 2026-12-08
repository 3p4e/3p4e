# BOSS-FORWARD PLAN — Hollow Bloom on-screen fight

*Zero-training fix for the director's "where is the boss?" call (2026-11-22).*
*Grounding: doc 53 production package (creature canon text), doc 62B 60s-cut table, 5 approved monster design sheets
(`media/dhpf_ext_designs/monster/`, canonical IDs 9a6983ad = Hollow Bloom, d4244058 = abilities), recorded MK/EN dialogue
(`media/hb_audio/tts_{mk,en}/D1_bloom, D2_bloom, D4_bloom.wav`).*

## 0. THE CONCESSION (why the boss was invisible)

The 62B cut is self-described as a *proof-of-pipeline* and wrote the Bloom as **silhouette-in-mist (s01) + one maw CU
(s15/sCU3)** — 291 of 2083 fight frames (~14%). The creature's identity material (5 design sheets, abilities sheet,
recorded dialogue) existed in the repo all along and was never wired into the fight prompts. **No LoRA is needed:**
project LoRAs exist only for human face identity (SFace-gated); a monster's identity is *design elements*, held by a
verbatim canon block + keyframes generated from the approved sheets, then I2V start-frame anchoring — the exact
method that just passed on the 121f fill batch with zero LoRAs.

## 1. THE BLOOM CANON BLOCK (repeat verbatim in every boss shot)

> Distilled from doc 53 line 83 + the canonical monster sheet. Attribute phrasing; prohibited reads as guards.
> Sheet-derived specifics marked **[verify-on-approval]** — confirm against the 5 sheets before first render.

```
THE HOLLOW BLOOM — canon block v1
A colossal plant-vine aberration: a corpse-flower maw at the crown of a braided black-green vine column,
pale spore-sacs clustered along the braid, heavy root-feet braced in the corrupted glacial ground.
Teal-slate glacial palette (the Glacial Colour System); the maw's interior glows faint amber against the cold.
Motion signature: slow vegetative heave, then a fast lunge; spore-sacs puff on impact; the braid creaks and sways.
Prohibited reads: no human face, no humanoid body, no eyes, no mouth-with-teeth (the maw is a flower, not a jaw),
no warm fleshy tones, no fire.
```

## 2. BOSS-FORWARD SHOT LIST (12 shots × 121f @ 24fps, 1280×704)

*Continuation-form per 67 §2: Camera → Scene → ONE action → held ending → style anchors. Positive-only.
Heroes appear only where the shot needs scale contrast. Naming: b01–b12 (boss-forward block).*

| # | Shot | Camera | Scene (start frame shows) | ONE action | Held ending | Anchors |
|---|------|--------|---------------------------|------------|-------------|---------|
| b01 | Wide | slow push-in | corrupted patch at the causeway's end, teal mist | the ground heaves; the Bloom's braid-column rises, maw still folded | braid swaying, spore-sacs inflating | glacial palette, volumetric mist |
| b02 | Low wide | locked | Bloom risen full-height against the sky, heroes small in frame | root-feet grind forward; the whole column advances one pace | ground tremor dust settles | scale contrast, wide lens |
| b03 | Medium | tilt up | Bloom mid-column filling frame, braid texture | spore-sacs pulse in sequence from base to crown | crown still, maw beginning to open | macro texture detail |
| b04 | CU | slow orbit | the folded corpse-flower maw, petal-fronds tight | the fronds unfurl; the maw opens in layers to the amber glow | maw held open, amber breathing light | flower anatomy, shallow DOF |
| b05 | Wide | fast dolly back | heroes in foreground, Bloom rearing behind | the Bloom lunges; the braid whips forward, maw first | braid extended, mist blasted aside | speed ramp, motion blur |
| b06 | Medium | handheld shake | impact zone, debris and spores | spore-sacs burst along the braid; a spore cloud rolls out | cloud drifting, braid recoiling | practical dust, backlit |
| b07 | CU | locked | hero weapon point (crossbow bolt / rune) vs maw | the strike lands on the maw lip; the amber light flares | flare decaying, maw shuddering | impact frame, light bloom |
| b08 | Medium | slow push | Bloom column, crown low for the first time | the braid buckles; the crown dips toward the ground | crown held low, fronds drooping | defeat silhouette |
| b09 | Wide | rising crane | Bloom rooted in place, mist returning | root-feet drag; the column sinks, spore-sacs deflating | ground level again, spore-dust settling | denouement, silence palette |
| b10 | Close | locked | the maw, fronds curling inward | the fronds fold shut; the amber glow fades to ember | maw sealed, last ember light | final anatomy beat |
| b11 | Wide | locked | aftermath field, heroes standing distant | residual spore-mist drifts; a single petal-frond settles on the ice | stillness, breath fog | epilogue |
| b12 | CU | slow pull-out | sealed maw macro | frost creeps over the sealed fronds, locking them | frost pattern complete, frame holds | closing image |

## 3. KEYFRAME PLAN

- **b04, b10** (maw anatomy): derive from canonical sheet `9a6983ad` (Hollow Bloom) — flower-maw reads.
- **b06, b07** (abilities — spore burst, strike): derive from abilities sheet `d4244058` (Hollow Bloom abilities).
- **b01, b02, b05, b08, b09** (full-column scale): need 1–2 new keyframe generations from the canon block; start
  from the BossFight_Setting sheets for the corrupted-patch environment (`media/dhpf_ext_designs/setting/`).
- **b03, b11, b12**: texture/denouement keyframes, composable from sheet crops + setting plates.
- Route: director's external generator (Grok) with the canon block, **or** local SD — director's pick. Zero-cost until
  generation starts.

## 4. NOT DOING (and why)

- **No Bloom LoRA** — design-element identity, not face identity; keyframe anchoring carries it. Revisit only if
  multi-shot keyframe generation drifts.
- **No hero dialogue sync in this block** — the 3 recorded Bloom lines belong to the 4.5-min film's dialogue scenes,
  not this fight cut.
- **No re-render of the existing 27-clip masters** — this block is additive; final assembly interleaves b01–b12 with
  the accepted hero shots.

## 5. OPEN QUESTION (director)

Single canonical Bloom look: approve the canon block v1 as written (one re-read pass against the 5 sheets), or
regenerate one master Bloom sheet from it first? Everything else is render-ready.