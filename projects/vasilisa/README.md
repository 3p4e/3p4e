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

## Voices (owner decision, 2026-12-25)
Speech is allowed for this film (exception to film rule 3, this film only); a music-and-effects version is kept beside it.
Narrator: **Brielle** (owner's choice; `elevenlabs_v4` through Higgsfield). Proposed, waiting for the owner's ear: Vasilisa = Daisy, Baba Yaga = Opal or
Gemini Gacrux, tsar = Desmond (Higgsfield); mother = Vindemiatrix, stepmother = Kore (Gemini TTS). Samples are in `work/sound/samples/` (not in git).
Higgsfield stopped after 5 jobs on 2026-12-25 with a daily limit for an account in its "grace period": check the plan before the full recording.
