# Static / slow staff light pass + beat-cut reel (AZ energy staff reel, 30 Nov)

- `ign.py` → `ign_glow.py`: ignition close-up. RANSAC vertical staff line + skin fist band per frame; blades grow from the fist
  (ease-out, frame 20 over 8 frames, short flicker); width 0.24 × fist band.
- `track.py` → `solve.py` → `glow_low.py`: diagonal staff held in a stance. Hough segments near the previous line (±5°, ±14 px)
  give the line; skin samples along it give the lower fist; staff length fist→tip is interpolated where the tip is occluded.
  Upper blade = 240 px from the tip inward, lower blade = from the fist outward. Start the tracker on a hand-picked tip point and angle.
  `python3 glow_low.py dbg` writes 5 check frames first. Skip frames where the AI staff doubles or jumps (here 0–29).
- `reel_cut.py <clips dir> <music.wav> <out.mp4>`: full-screen beat cut (shot lengths in beats; 146 BPM → 0.41 s), 
  music trimmed to the beat phase. No split screen. (The version that used captions and a studio card was retired 30 Nov: AZ is its own project.)
