# Park God — MK comedy short (~25 s)

Two adult men kiss on a Skopje park bench. A drunk redneck (Skopsko in hand) scolds them; God appears,
DD defends him, God smites the redneck with lightning; AZ: "Well… now he knows."

## Pipeline (no paid video APIs)
- **Keyframes**: gpt-image (Higgsfield), continuity-locked to kf1 + redneck ref (`keyframes/`).
- **Voices**: ElevenLabs v4 (MK). Redneck: voice `GVG6vCY93b4R39IDNNer`.
- **Video + lip-sync**: LTX-2.5 audio-to-video on a rented Vast.ai box (`pipeline/batch_a2v.py`, `run.sh`):
  audio VAE encodes each line, tokens frozen via noise mask, int8 distilled transformer, 8 steps, CFG 1, 1280×704.
  `autorent8.py` rents the cheapest A6000/L40S, proof clip first, self-destroys; ~$0.25–0.45 per run.
- **Music**: MusicGen-small on CPU (`pipeline/gen.py`) — non-commercial weights licence.
- **Edit**: `pipeline/assemble12.sh` — kiss (slowed first 1 s), 5 lip-sync shots, strike flashes/shake,
  SFX, music ducked under dialogue, loudnorm −20 LUFS, animated BD mark (64 px, 70 %) top-left.

## Continuity rules learned
- Scolder stays LEFT beside the bench in every shot (no teleporting).
- Cap/clothes/beer constant; men always seated; storm sky from God's arrival.
- Never reuse old footage that contains a replaced character.
