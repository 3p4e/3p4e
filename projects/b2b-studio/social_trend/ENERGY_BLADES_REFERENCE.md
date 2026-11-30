# Energy-blade videos: reference analysis and studio method (owner 2026-11-30)

Four reference recordings from the owner, analysed frame by frame (1–1.5 fps sheets), with brightness, colour and blade-area
measurements. They are references for **choreography, pacing and look only**: never copy a creator's likeness, captions/graphics,
music, or any franchise character (e.g. Darth Maul / "Sith" footage). Our versions use original characters (AZ) and the studio palette.

## 1. The references

| # | What it is | Length | Format | Look |
|---|---|---|---|---|
| R1 | "AI could never…" Reel (creator Michelle C. Smith) | 19.6 s | **Before/after transformation**: ordinary staff (a wrapped stick) in a bright living room, real moves (spin, behind the back, overhead), then hard cuts to the *same moves* with the room dark, magenta/green ambient light and glowing green blades with light-wedge trails; alternates raw/lit for the punchline | lit part: green blades, coloured room light; mean brightness 88/255 |
| R2 | "9 Lightsaber Moves Every Jedi MUST…" (@OmarZaki) | 28 s | **Moves list**: one performer, full body, locked-off camera at dusk on a bridge; one move per 2–3 s with a numbered title (360 helicopter, around the world, double, butterfly switch, figure 8s, butterflies, pinwheel, palm spin, front spin) | blue-white blades (glow hue ≈ 240°), purple rim light; white-hot blade/trail area 4.5 % of frame on average, 12 % peak |
| R3 | "I became Maul Shadow Lord" part 1 (@OmarZaki) | 21 s | **Split-screen recreation**: top = him in a park with a red double-bladed staff, bottom = the matching game scene; cut on each pose/swing (≈ every 1–1.5 s) | red blades in daylight; trail area 5.9 % average, **35 % peak** |
| R4 | same, part 2 | 22 s | continues R3: fast double-staff spins with solid wedges, a **full-screen face close-up with the blade glow on the face** (emotional peak), and a **loop**: it ends on the ignition close-up it opened with | trail area 10 % average, 25 % peak |

## 2. The shared visual grammar
1. **The light wedge is the signature.** Fast moves do not show a thin blade but a *solid fan of light* between the blade's previous and
   current position (a long-exposure look). In R2–R4 the wedges fill up to a quarter or a third of the frame at the peak of a spin.
2. **White-hot core, coloured edge.** The blade and wedge centres are near white (low saturation, max brightness); the colour (blue, red,
   green) lives in the outer glow and the light spill on the body/floor. Studio colour: **gold** core-to-edge (red/blue variants are one parameter).
3. **Real prop, VFX light.** Every reference is a real person moving a real, unlit prop with the light added in post. That is also what
   works for AI: the model makes the motion, we add the light (§4).
4. **Camera:** mostly locked-off, full body, phone-vertical; R3/R4 add a few dynamic shots (ignition close-up in front of the face,
   low angle, hand-to-camera "come at me", face close-up).
5. **Light environment:** dusk/night or a darkened room with one coloured ambient light (R1 magenta/green, R2 purple) so the blades read;
   R3/R4 work even in daylight because the wedges are huge and white-hot.
6. **Pacing:** a new beat every 1–3 s (moves list 2–3 s; recreation cuts ≈ 1–1.5 s), cut on the music beat.
7. **Structure hooks:** R1 = setup/punchline (raw → lit); R2 = numbered list (retention: "what's move 9?"); R3/R4 = side-by-side match
   and a loop ending (rewatch).
8. **Move vocabulary** (for prompts and titles): front spin, palm spin, helicopter (overhead), pinwheel, figure 8, butterfly / butterfly
   switch, around the world (behind the back), double (two blades crossed), ignition (blade lights up vertically in front of the face).

## 3. What AI video can and cannot do here (our tests, 29–30 Nov, LTX-2.5 + AZ LoRA)
- **Real rotation is possible** when the prompt describes hand/object physics only: "twirls the staff with his right hand: the staff rotates
  end over end around his fist, two full turns per second…" (4/4 takes rotated).
- **A lit blade and a real spin do not coexist in one clip:** as soon as it spins, the glow disappears and the staff can turn into a dark
  metal sword. Describing the light ("spinning disc of light", "sparks") instead produces a painted disc/spark burst over a static staff (fake spin).
- Baton/hand-to-hand spins and overhead whips fail (duplicated staffs, smeared face). Static poses with a lit blade work well.
- `cfg 1.0` (distilled model) ignores the negative prompt; "X holds on the final frame" freezes action clips (use it only for holds/poses);
  never chain a spin clip from a glow-filled last frame; LoRA 0.8 for action, 0.95 only for still faces.
- Conclusion: **render motion without light, add the light in post** (as the references do).

## 4. Studio pipeline (tools in `social_trend/blade_fx/`)
1. Render: full-body vertical (704×1280), locked camera, one move per clip, physics wording, no light words; 3–4 seeds per move.
2. Track (`track_spin.py`): median background → motion; the fist by skin colour (temporal median); the staff angle from a radius-weighted
   motion histogram around the fist; a dynamic-programming path that prefers steady rotation (12–45°/frame) rejects the free hand's twitches;
   blade length per side measured along the motion. Check with the debug sheet before rendering.
3. Light pass (`blade_glow.py`): per frame, both blades from just outside the fist; **wedge** = 32 sub-steps from the previous angle
   (weights 0.62→0.82, current blade 1.0); white core + gold halo (σ 7 and 22) + soft body spill; screen blend. Colour is one constant.
4. Edit (`cut_trend.py`): beat cuts, AI label from frame 1, end card; optional split screen "AI motion / + BIG DOGMA light".

## 5. Formats we can sell / post
- **Transformation (R1 logic):** raw AI motion → hard cut → lit version; ends with the studio card. Also a client-facing "what we add" demo.
- **Moves list (R2):** "AZ: 6 energy-staff moves", numbered titles, 15–20 s.
- **Split-screen before/after (R3 adapted, original material only):** top raw clip, bottom lit; never pair with third-party footage.
- Always: loop the last shot into the first; face close-up with glow as the peak; gold by default, colour variants on request.
