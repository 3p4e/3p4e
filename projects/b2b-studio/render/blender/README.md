# Blender route for exact mechanics and molecules (25 Dec 2026)

Real 3D instead of AI video, for shots where every part must keep its shape. Blender runs as a Python package on the processor; no GPU box, no cost per clip.

```bash
uv venv --python 3.13 .venv && uv pip install --python .venv/bin/python bpy==5.3.1 biotite shapely
```

| File | What it does |
|---|---|
| `gearbox.py strip\|preview\|final OUT [first last]` | Test shot: a planetary gearbox assembles itself, then runs. Own model, no client data. The three modes are our three gates |
| `check_mesh.py` | Proves in numbers that the gear teeth never cut into each other |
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
