# blade_fx: add energy-blade light to an AI spin clip (see ../ENERGY_BLADES_REFERENCE.md)
Run in a work dir holding `fr/%04d.png` (frames of the clip: `ffmpeg -i clip.mp4 fr/%04d.png`):
0. median background: `python3 -c "import cv2,numpy as np,glob;F=np.stack([cv2.imread(f).astype(np.float32) for f in sorted(glob.glob('fr/*.png'))]);np.save('med.npy',np.median(F[10:],axis=0))"`
1. `1_fist.py` (fist track -> fist.json; tune the skin box if the hand is elsewhere)  then the track3 step inside `track_spin.py` expects track3.json:
   it is produced by the fist median + per-frame histogram (see history in the session notes; S = first spin frame).
2. `track_spin.py` -> track4.json + dbg4.jpg (check the red/green lines sit on the staff)
3. `blade_glow.py` -> glow_w/%04d.png (wedge trails); colour constants GOLD/CORE at the top.
