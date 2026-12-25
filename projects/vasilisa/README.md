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
