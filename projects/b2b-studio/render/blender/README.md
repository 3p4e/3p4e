# Blender route for exact mechanics and molecules (25 Dec 2026)

Real 3D instead of AI video, for shots where every part must keep its shape. Blender runs as a Python package on the processor; no GPU box, no cost per clip.

```bash
uv venv --python 3.13 .venv && uv pip install --python .venv/bin/python bpy==5.3.1 biotite shapely scipy
```

| File | What it does |
|---|---|
| `gearbox.py strip\|preview\|final OUT [first last]` | Test shot: a planetary gearbox assembles itself, then runs. Own model, no client data. The three modes are our three gates |
| `check_mesh.py` | Proves in numbers that the gear teeth never cut into each other |
| `atp_synthase.py check\|strip\|preview\|final DATA_DIR OUT [first last]` | ATP synthase turning once, built from its three measured positions; 8 s, loops; membrane and ATP included |
| `protein_still.py FILE.cif.gz OUT.png` | Proof still: a measured protein structure from the Protein Data Bank |

Measured on 4 processor cores: final frame 1280x720 about 19 s, so 5 s of film takes about 40 minutes. Measured later on a rented box (`render/studio_box/README.md`): ATP film 0.8 s a frame; gearbox about 2.2 s a frame, but on that box's processor (`gearbox.py`), so its graphics-card time is still not measured.

## Rules
- **Client product:** only from the client's CAD file or official photos; no invented parts. Downloaded models: read the licence of each one.
- **Molecules:** use measured structures and write the PDB ID and the authors in the credits. The archive is free for commercial use (CC0).
- **Say what is measured and what is staged.** A structure file is a still. Movement between measured states, speed, colours and the empty space around a molecule are our choices and need the line "Illustration based on PDB <ID>".
- **Pharma:** a mechanism film can become a medical claim. Claims need the client's approved wording and their regulatory check. Our rule stays: no efficacy claims.
- The Blender add-on Molecular Nodes (GPL) can also play simulation data. Not installed or tested here.

## Source of the test structure
PDB 6N2Y, Bacillus PS3 ATP synthase, state 1, 3.0 A (states 2 and 3: 6N2Z, 6N30). Guo H, Suzuki T, Rubinstein JL. Structure of a bacterial ATP synthase. eLife 2019;8:e43128. https://doi.org/10.7554/eLife.43128

## ATP synthase film: what is measured, what is ours
- **Measured:** every protein atom at the three rest points, and where ADP sits in the closed pocket. Shaft and ring turn about 108, 141 and 111 degrees between them, seen from the membrane: close to 3, 4 and 3 ring segments, as the paper reports.
- **Calculated by others:** height, tilt and thickness of the membrane (OPM database, entry 6n2y).
- **Published:** direction for making ATP (anticlockwise seen from the head), and the pocket cycle: ADP and phosphate enter the open pocket, closing makes ATP, the next opening releases it.
- **Ours:** the path between rest points, speed, colours, glow, one red ring segment, how molecules fly in and out, the shape of single lipids, and the front of head and membrane removed.
- **Left out:** three permanently bound ATP, magnesium, water, protons, and the third pocket (it sits in the part cut away, so the film shows two of the three ATP made per turn).
- **Known limit:** between rest points up to 2% of the rotor atoms, and the nucleotides while a pocket moves, overlap neighbours for a moment. Fine for an explainer, not for a scientific claim.

```bash
bash fetch_data.sh DATA_DIR && python atp_synthase.py check DATA_DIR && python atp_synthase.py final DATA_DIR OUT_DIR
```

## Guides for AI video and the shape check
`passes.py OUT MODE` writes one picture per frame (121 frames, 1280x704) for `clay`, `depth`, `normal`, `id`, `object`; then `passes.py OUT edges`. On 4 processor cores: about 0.5 to 4 s per frame, `clay` 14 s, `object` 36 s.
`ffmpeg -framerate 24 -i OUT/clay/%04d.png -pix_fmt yuv420p -crf 12 clay.mp4` makes the guide clip. Wan needs 81 frames at 16 per second: add `-vf fps=16`.
`geometry_check.py CLIP OUT --truth BLENDER_CLIP --sheet sheet.jpg`. Tested on four cases: true film passes, true film regraded with noise passes (0.90 of 0.93), LTX from first + last frame fails (0.48), true film 8 frames late fails (0.54).
Both scenes are connected (gearbox and ATP synthase); `render/studio_box/exact_test/plates.json` holds the settings for laying the object over an AI background (wall for the gearbox, plate for the molecule). How to use all this: `docs/EXACT_3D_TO_AI_VIDEO_2026-12-25.md`.
