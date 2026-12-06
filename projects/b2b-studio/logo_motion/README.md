# logo_motion: code-rendered BD logo films
`node render.js <projector|sheen> <out.mp4> [W=1280 H=704 T=12 fps=24 frames]` draws each frame in Chromium (Playwright) from `scenes.js` using the real vector
mark `../brand/mark.svg`, then encodes with ffmpeg (H.264, yuv420p, faststart). T = 12 s periodic animation = seamless loop. Judge the result with
`../tools/vqa/bd_qa2.py run bg <dir> <out>` (median of ≥ 3 runs, A/B only). 480p phone copy: `ffmpeg -i in.mp4 -vf scale=854:-2 out.mp4`. See VIDEO_STANDARD_PRACTICE.md §12.
