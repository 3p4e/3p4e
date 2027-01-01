# Studio box: one Vast box for the whole generation workflow (25 Dec 2026)

**Status: every stage ran on a real box on 25 Dec 2026** (RTX 6000 Ada, Taiwan, $0.72 per hour).

| Stage | Engine | When |
|---|---|---|
| Exact 3D | Blender 5.3.1 | mechanics, molecules, client CAD: every part must keep its shape. Its frames are the keyframes |
| Keyframes | HiDream-O1-Image (MIT), full model | photoreal scenes from text |
| Keyframe edits | Qwen-Image-Edit-2511 (official product photo into a new scene), `showcase/kf_showcase.py` | products; not part of this first setup |
| Motion | LTX-2.5 distilled (`clean_box`) | everything that needs people, nature, atmosphere |

**Box:** 48 GB RTX 6000 Ada, L40S or similar, driver 560+, 180 GB disk, 700+ Mbit/s, allowed territory. Not the RTX PRO 5000/6000 generation: our pinned PyTorch is built for CUDA 12.6.
**Access:** SSH to the box works, but a cloud session cannot open it directly, so `box.py` runs it from our relay (table in `tools/VAST_SSH.md`). The relay dropped connections often during the run; downloads resume in 1 MB pieces. Not for H3 material.

```bash
python3 tools/vast_box.py credit && python3 tools/vast_box.py scan 46
python3 tools/vast_box.py create OFFER_ID render/studio_box/onstart.sh 180
python3 render/studio_box/box.py key BOX_ID
tar czf /tmp/render.tgz render/blender render/studio_box render/clean_box render/ltx_batch.py && python3 render/studio_box/box.py put IP PORT /tmp/render.tgz /workspace/render.tgz
python3 render/studio_box/box.py run IP PORT 'cd /workspace && tar xzf render.tgz && bash render/studio_box/first_run.sh && bash render/studio_box/rest.sh'
python3 render/studio_box/box.py get IP PORT /workspace/pack.tgz pack.tgz
python3 tools/vast_box.py destroy BOX_ID
```

| Measured on this box | Time |
|---|---|
| Blender ATP film, final, 192 frames | 0.8 s per frame (about 40 s on our 4 processor cores) |
| Blender gearbox, final, 120 frames | about 2.2 s per frame |
| HiDream keyframe, 2560x1440, 50 steps | about 80 s with loading |
| LTX-2.5 distilled, 1280x704, 121 frames | 88 to 112 s per clip |
| Setup of all three stages | about 15 minutes |

## Exact objects and 3D-guided films: `exact_test/` (run 25 Dec 2026 on an L40S, 48 GB, $0.83 per hour)
| File | Does |
|---|---|
| `go.sh` | fresh box to ready box: Blender guides, models by checksum (`models.lock`, `models_portal.lock`), then the tests |
| `run.py [ids]` | gearbox and ATP clips T0 to T3; skips finished ones |
| `portal.py kf`, `fix`, `ltx` | low-poly frame to photo, one-instruction repair, guided clip |
| `music.py` | our own instrumental bed with ACE-Step 1.5 |
| `cut_portal.sh` | ten shots, one music bed, outro, 1280x720 |

| Measured with two or three jobs sharing the card | Time |
|---|---|
| Qwen-Image-Edit picture, 1280x704, 30 steps | 170 to 220 s |
| LTX-2.5 + clay guide, 1280x704, 73 frames | about 200 s |
| LTX-2.5 + clay guide, 1280x704, 121 frames | about 225 s |
| Wan 2.2 VACE-Fun, 81 frames | about 420 s |
| ACE-Step, 50 s of music | about 260 s |

Stopping `portal.py` or `run.py` leaves the finished file only in ComfyUI's own `output/` folder: copy it by hand.

## Six small tests: `guide_test/` (run 26 Dec 2026, 63 clips, 2 h 53 min, about $1.90)
How much detail a guide needs, picture or text repair, night version, style words, cut-out, night add-on. Plan and price: `docs/AI_FILM_TUTORIALS_LEARNINGS_PART3_2026-12-26.md`, section 12; results: section 13. Use its own `onstart.sh` (4 hours).
Inputs in `/workspace/gt`: `start/*.png`, guide clips `p03|p04_full|blocky|box.mp4` and `stop_A|B_layout.png` from `render/previz` (`portal2 clay 3|4 [1|2]`, `stopline`). Also `p03_film.mp4` (finished shot) and `logo.png` for the cut-out.
`go.sh` runs A, D (and E, F when their files are there); B and C wait for `run.py choose`. The two add-ons are gated: list them in `gt/addons.txt` as `file short-lived-link`, made outside the box; no account key goes on the box.

## Second queue: `queue_test/` (prepared 27 Dec 2026)
50 clips from the open points of the tutorials, the dragon first. Questions and reasons: `docs/AI_FILM_TUTORIALS_LEARNINGS_PART3_2026-12-26.md`, section 15. `inputs.sh` builds `/workspace/qt`, `go.sh` runs everything, own `onstart.sh` (4.5 hours). The dragon waits for two looks by eye: `run.py choose 0=SEED`, then `choose 96=SEED 192=SEED 288=SEED`; `touch SKIP_DRAGON` ends the wait. Wan 2.2 runs only if `qt/wan` exists.

## Voices and speaking close-ups: `voice_test/` (run 25 Dec 2026, 40 minutes, $0.62)
`go.sh` installs VoxCPM2 and LTX; `vox.py` makes and scores the voices; `lips.py` makes a person speak a voice file; `baseline.py` compares Macedonian with Gemini; `page.py` builds the listening page. Results: `docs/SYNTHETIC_VOICES_VOXCPM_2026-12-25.md`, section 7.

**Repeat test:** the same LTX job rendered twice gave 121 identical frames on this box. A second box is not tested.
**LTX against Blender, gearbox:** LTX got the exact first and last frame, still added a fourth planet gear and melted teeth in between. 
**LTX on ATP synthase (first frame only):** the shaft became a gold wheel and the head came apart.
**HiDream on the gearbox prompt:** handsome picture, impossible machine (loose collar, no planet gears), faint square blocks on the plain wall. Look for those blocks on every plain background.
Mechanics and molecules stay in Blender.
**Rules:** pre-rent checklist from `VIDEO_STANDARD_PRACTICE.md`, section 7. The box destroys itself after 3 hours. No account keys on the box.
