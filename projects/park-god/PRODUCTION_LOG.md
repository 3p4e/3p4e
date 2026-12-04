# Park God — production log (MK cut, v10 → v12)

Date: 3–4 Dec 2026. Language: Macedonian only (EN dropped at the director's request to halve render cost).

## Story (final)
1. 0.0–3.0 s — Two adult men (AZ: bald, mustard cardigan; DD: short dark hair, light stubble, denim jacket) kiss on a Skopje park bench, golden hour.
2. 3.0–6.4 s — Drunk redneck (trucker cap, flannel over stained tank top, camo pants, rubber boots, green **Skopsko** bottle) stands LEFT of the bench and yells „Срам да ви е! Бог гледа сѐ!“ (lip-synced).
3. 6.4–12.1 s — Storm; God in a glowing cloud: „Gays!!! I mean… guys! Does this man bother you?!“ (MK, lip-synced).
4. 12.1–16.5 s — DD defends the redneck (lip-synced); redneck cowers left of the bench.
5. 16.5–21.2 s — God bellows the verdict while lightning strikes the redneck where he stands (lip-synced, fully animated, + flash/shake in post).
6. 21.2–25.5 s — AZ punchline „…now he knows“ (lip-synced); scorched redneck smoking behind the left end of the bench; 1.2 s hold, fade.

## Versions
| Ver | What changed | Why |
|---|---|---|
| v8 | Still-image strike + pasted bolt, old man | Director: "still image + stupid lightning", continuity breaks |
| v9 | MusicGen music under v8 | Music request |
| v10 | Full LTX-2.5 A2V lip-sync re-render, scolder recast as redneck | "Fix everything, lip-sync, use Vast + LTX-2.5, no paid video API" |
| v11 | Kiss shot: only first 1.0 s used, slowed 3× | Old man was still walking into the reused v3 kiss footage |
| v12 | Strike + punchline re-rendered with redneck LEFT by the bench; storm sky in punchline; animated BD mark 64 px, 70 %, 2 s loop | Redneck "teleported" to mid-park; logo requested minuscule, mark only, animated |

## Technical pipeline
- **Keyframes** (Higgsfield `gpt_image_2_6`, images only): references = kf1 (canonical faces), AZ face crop, redneck job `570f21c9…`, God from strike job `15012715…`. Final: `rn2_man` (Skopsko fix), `rn_god1`, `rn_dd`, `rn_strike2`, `rn_az2`.
- **Voices**: ElevenLabs eleven_v4. Redneck = library voice `GVG6vCY93b4R39IDNNer` (coarse German "Hessian" voice speaking MK — accent unverified). Others = approved MK v3 voices. Each line padded +0.3 s lead, shot length = 1 + 8·ceil((dur+0.6)·24/8) frames.
- **Lip-sync video**: `pipeline/batch_a2v.py` — LTX-2.5 A2V flattened to API graph: LoadAudio → TrimAudioDuration → LTXVAudioVAEEncode (audio VAE bf16) → SolidMask(0) + SetLatentNoiseMask (audio frozen) → LTXVConcatAVLatent with LTXVImgToVideoInplace(0.8) video latent → SamplerCustomAdvanced (euler_ancestral, CFGGuider 1, ManualSigmas 1.0…0.0 8 steps) → LTXVSeparateAVLatent → VAEDecodeTiled → CreateVideo with the original waveform. Int8 distilled transformer + int8 gemma4 TE (substituted for bf16 — worked). Single stage, no upscaler. ~1 min per clip on A6000 after ~10 min weight download.
- **Vast**: `pipeline/run.sh` (template ComfyUI, proof clip first, per-clip upload to presigned slots, write-once beacons, 90-min hard stop, self-destroy via CONTAINER_API_KEY; never `set -x`) + `pipeline/autorent8.py` (rank offers by dph·0.6 + download cost, auto-replace dead boxes, max 4 attempts).
- **Music**: MusicGen-small on CPU in-session (`pipeline/gen.py`), "comic" Balkan folk + "epic" choir cues. **Weights are CC-BY-NC — not for commercial use.**
- **Edit**: `pipeline/assemble12.sh` — concat, strike flashes (every 13 frames) + 8 px shake, SFX at 6.2 s / 16.4 s, zap loop under strike, music sidechain-ducked under dialogue, loudnorm −20 LUFS / −2 dBTP, animated BD mark (`brand/mark` via `fx/render_logo_anim.js`, mark layout, transparent, sped 6× → 2 s loop).

## Costs
- Vast: render 1 (5 clips) ≈ $0.43; render 2 (2 clips, one box went offline and was auto-replaced) ≈ $0.30; aborted old-man box ≈ $0.02. Credit after: $22.14.
- ElevenLabs: redneck line 94 credits.
- Higgsfield: keyframe images only (no video).

## Continuity rules (learned the hard way)
1. A character's screen position is fixed for the scene: the scolder is LEFT, beside the bench, in every shot.
2. Never reuse earlier footage after a recast — check every frame of reused material.
3. Generate every keyframe with the canonical references and review all shots side by side BEFORE renting a GPU.
4. Sky state is a continuity prop: golden before God, storm after (clearing at most).
5. Check rendered clips for model drift at the tail (faces change in the last ~1 s).

## Known open issues in v12
- Strike: AZ falls off the bench, then both are seated in the punchline (needs a climb-back shot or a re-render where they only flinch).
- Punchline: redneck's face drifts (long white hair/beard) in the last ~1 s — trim the shot ~1 s earlier.
- Redneck MK accent from a German library voice is unverified by a native listener.
- MusicGen music is non-commercial.
