# Blender route for exact mechanics and molecules (25 Dec 2026)

Real 3D instead of AI video, for shots where every part must keep its shape. Blender runs as a Python package on the processor; no GPU box, no cost per clip.

```bash
uv venv --python 3.13 .venv && uv pip install --python .venv/bin/python bpy==5.3.1 biotite shapely scipy
```

| File | What it does |
|---|---|
| `gearbox.py strip\|preview\|final OUT [first last]` | Test shot: a planetary gearbox assembles itself, then runs. Own model, no client data. The three modes are our three gates |
| `check_mesh.py` | Proves in numbers that the gear teeth never cut into each other |
| `atp_synthase.py check\|strip\|preview\|final CIF_DIR OUT [first last]` | ATP synthase turning once, built from its three measured positions; 6 s, loops |
| `protein_still.py FILE.cif.gz OUT.png` | Proof still: a measured protein structure from the Protein Data Bank |

Measured on 4 processor cores: final frame 1280x720 about 19 s, so 5 s of film takes about 40 minutes. A GPU box should be much faster (not measured).

## Rules
- **Client product:** only from the client's CAD file or official photos; no invented parts. Downloaded models: read the licence of each one.
- **Molecules:** use measured structures and write the PDB ID and the authors in the credits. The archive is free for commercial use (CC0).
- **Say what is measured and what is staged.** A structure file is a still. Movement between measured states, speed, colours and the empty space around a molecule are our choices and need the line "Illustration based on PDB <ID>".
- **Pharma:** a mechanism film can become a medical claim. Claims need the client's approved wording and their regulatory check. Our rule stays: no efficacy claims.
- The Blender add-on Molecular Nodes (GPL) can also play simulation data. Not installed or tested here.

## Source of the test structure
PDB 6N2Y, Bacillus PS3 ATP synthase, state 1, 3.0 A (states 2 and 3: 6N2Z, 6N30). Guo H, Suzuki T, Rubinstein JL. Structure of a bacterial ATP synthase. eLife 2019;8:e43128. https://doi.org/10.7554/eLife.43128

## ATP synthase film: what is measured, what is ours
- **Measured:** all atom positions at the three rest points. The shaft and ring turn 118.6, 125.8 and 115.7 degrees between them (our calculation from the files, 360 in total).
- **Direction:** the way that makes ATP. Rotation that burns ATP is anticlockwise seen from the membrane (Noji et al. 1997, https://doi.org/10.1038/386299a0); making ATP is the reverse (Itoh et al. 2004, https://doi.org/10.1038/nature02212).
- **Ours:** the path between the rest points, speed, colours, one red ring segment as a marker, and the front of the head removed so the shaft shows. ATP and the surrounding membrane are not shown.
- **Known limit:** between rest points up to 2% of the rotor atoms overlap their neighbours for a moment, because real side chains bend and ours follow a direct path. Fine for an explainer, not for a scientific claim.
