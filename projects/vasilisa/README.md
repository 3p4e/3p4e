# Story 32: Vasilisa and Baba Yaga

Status 25 Dec 2026: design stage. The style is not chosen yet; nothing has been rendered on a GPU and nothing has been spent.

- `style_gallery.html`: open in a browser. Six design styles (Russian, Chinese, Greek, Roman, Indian, Tokyo) in colour, clay and wireframe, the prince-and-eagle frames, and the written looks.
- Painting styles (Van Gogh, Rembrandt, Leonardo) come first in the gallery. Make them: `cd previz && node render.mjs paint all 3`, then `python3 painter.py` (needs `opencv-python-headless`), then `python3 gallery.py`.
- `previz/styles.html`: the scene behind the six styles, one story moment (S22). Render: `cd previz && node render.mjs styles all 3`, then `python3 gallery.py`. First run `npm ci` in `projects/b2b-studio/render/previz`.
- `previz/shots.js`, `cast.js`, `sets.js`, `film.html`: blocking and cameras for all 50 shots. These still use the OLD plain design and must be rebuilt in the chosen style.
- `render/jobs.json`: draft jobs from the old design; re-export with `previz/export.mjs` once the style is chosen.
- `box/`, `tools/`: GPU box and assembly scripts. Syntax-checked only; never run on a box.

The local renders are guides for camera, layout and design. The final film look comes from approved keyframes.
Blocked: the Hugging Face token has expired, so the gated LTX Layout-To-Render adapter cannot be downloaded.
