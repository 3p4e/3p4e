# Story 32: Vasilisa and Baba Yaga

Film pair (film rule 9, `film_style.json`): **Russian folk countryside + Rembrandt**, chosen by the owner on 25 Dec 2026. 50 shots, 171.7 s, music only.

## How the film is made
1. **Low-poly 3D film (free, on our machine).** `previz/` builds every shot in JavaScript (three.js): sets, characters, poses, camera. It gives two things per shot: a colour picture of frame 0 and a depth film (near = white).
2. **Painted first frames (GPU box).** Qwen-Image-Edit-2511 repaints frame 0 in the film's look, with the character sheets as reference.
3. **Final clips (GPU box).** LTX-2.5 starts from the painted frame and follows the depth film (`run_ltx.py`, Lightricks' Union Control workflow). The low-poly picture never appears in the film.
4. **Cut.** `tools/assemble.py`: trim, one music bed, studio outro, one 720p file; then the QA gate.

## Commands
```bash
cd previz && node render.mjs stills all 4 && node render.mjs sheets all 4 && node render.mjs depth all 4 && node export.mjs   # once before: npm ci in projects/b2b-studio/render/previz
python3 tools/preflight.py --net
bash tools/make_onstart.sh 200 225 > /tmp/on.sh; python3 ../b2b-studio/tools/vast_box.py create OFFER /tmp/on.sh 140          # 48 GB card; destroys itself after 225 min
python3 tools/boxio.py key ID; export BOX="IP PORT"      # SSH goes through our relay: a cloud session can only send HTTPS
python3 tools/boxio.py put box/setup.sh /workspace/setup.sh; python3 tools/boxio.py run 'cd /workspace; setsid nohup bash setup.sh kf > setup.log 2>&1 < /dev/null &'
# pictures: run_kf.py sheets | keyframes    then `setup.sh ltx` (deletes the image models, installs LTX)    then run_ltx.py --check, proof, full
python3 tools/boxio.py pull /workspace/vas/cand work/cand; python3 tools/approve.py status
```
Choices are recorded in `work/approvals.json` (`tools/approve.py`); nothing downstream runs without them. `box/`: scripts for the box. `style_gallery.html`: the style comparison that led to the choice.

The gated Layout-To-Render adapter is not used: the Hugging Face token has expired. Union Control is open, but its card says it was trained on LTX-2.3; Lightricks ships an official workflow for it with LTX-2.5.


## What we learned making the film (25 Dec 2026)
- **Two routes.** 8 of 50 shots follow the low-poly depth film; for the other shots the painting had left the 3D layout, so the clip starts from the painting alone (`--route free`, or `approve.py kf ID SEED free`).
- **Camera moves that uncover new space invent people.** Pull-backs and pans filled S16, S26, S33, S40, S41, S46 and S50 with strangers. Push in, hold, or travel beside the figure, and say that the place is empty. Retake wordings are in `MOV2` in `previz/export.mjs`.
- **Check the heroine's age in every shot.** The first S48 made her look far too young for a love scene; the shot is now the tsar's reaction.
- **Decode with the plain VAE node** (18 s instead of 170 s for a clip on 48 GB).
- **Music.** ACE-Step leaves holes: 4 of 5 takes had silent gaps. `tools/extend_bed.py` lengthens a clean take by repeating whole bars.
- **Same object, two shots.** The cloth in S47 and S48 came out with a different pattern than the golden bird of S45. `tools/bird_cloth.py` tracks the cloth and lays the painted bird on it (no GPU). Run it after `fix_cap.py`.
- **End on people, not on the ceiling.** The wedding shot (S49) tilted up and ended on the vault. `tools/wedding_turn.py` runs the move the other way, removes the petals (they would rise) and adds new falling ones.
- **One music bed is not a soundtrack.** The current bed keeps one mood for the whole film. `sound/plan.py` holds the scene-by-scene plan for voices, music and effects (plan only, nothing generated yet).
- `tools/fix_cap.py` repaints the bare model head in S47. S48 loses its first 9 frames so that the smile plays out.
- Final picks: `takes.txt`.

## Sound (owner decisions, 2026-12-25)
Speech is allowed for this film (exception to film rule 3, recorded in `projects/b2b-studio/qa/SPEECH_ALLOWED.json` for `vasilisa_32_mk` only). No Higgsfield:
only the Gemini API or free/open sources. The earlier Higgsfield samples (Brielle, Daisy, Opal, Desmond) are not used.

| Part | Source | Script |
|---|---|---|
| Voices | Gemini TTS: narrator Sulafat, mother Vindemiatrix, stepmother Kore, Vasilisa Leda, Baba Yaga **Gacrux (owner's pick)**, tsar Charon | `sound/voices.py` |
| Music | Lyria 4, the whole film in one timed request, take 3 (about $0.10 a take; carries Google's SynthID watermark) | `sound/score.py` |
| Effects | BigSoundBank.com recordings (CC0), numbers in the `FX` list; doll shimmer made in code | `sound/mix.py` |

Order: `plan.py`, `voices.py`, `score.py 1 2 3`, then `mix.py out/vasilisa_32.mp4`. It copies the picture and writes `out/vasilisa_32_mk.mp4` (voices) and
`out/vasilisa_32_me.mp4` (music and effects only, for other markets). Recordings live in `work/sound/` (not in git).
Lesson: a model asked to describe a 3-minute score reported silences and hits that are not there; trust measured levels.

**English version (26 Dec 2026, approved by the owner as final; not yet approved for publishing):** `vasilisa_32_en`, 21 lines by VoxCPM2 with invented voices, made on a rented RTX 3090 (about 35 minutes, $0.21, box destroyed). Kit: `box/voice/` (descriptions and lines in `en.json`, `go.sh`, `vox_en.py`).
Baba Yaga is version C (owner's choice, 26 Dec 2026). Storyteller, mother and stepmother use C, Vasilisa and the tsar B (machine comparison). Rebuild:
`python3 sound/pick_en.py work/sound/vox_en work/sound/en_pick B=C 1=act0 6=act0 10=act1 12=act2 15=act2` and `python3 sound/mix.py out/vasilisa_32.mp4 --voices $PWD/work/sound/en_pick --name en`.
All storyteller and Baba Yaga lines exist in versions A, B and C, so another choice needs no new rental. The voice files stay out of this public repository; the owner has them as a ZIP.

## YouTube (27 Dec 2026)
One video with two audio languages: https://youtu.be/45o3ZkHVVOk , **private** until the Macedonian audio track is added. Owner approved both versions for the studio channel; publish gate passed for both files.
- Done through Zapier: film with English sound, thumbnail (frame at 90 s), titles and descriptions in English and Macedonian, AI label, not made for kids, subtitles in both languages. Texts and subtitles: `youtube/`.
- By hand, because YouTube's API cannot add an audio track: YouTube Studio on a computer, Languages, this video, Macedonian, Dub, Add, `vasilisa_audio_macedonian.m4a` (same length as the film). Needs "Advanced features" on the channel. Then set the video to public.
- Lessons: descriptions may not contain `<` or `>`; `dl.bigdogma.tech` serves only `/_dl_<20+ hex>/file`; subtitles go up as a raw `multipart/related` body to `upload/youtube/v3/captions` (the answer comes back empty, so list the captions to check).
