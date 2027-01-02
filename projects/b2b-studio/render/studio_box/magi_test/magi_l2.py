#!/usr/bin/env python3
"""Second landing take, one single impact. Waits until magi.py has finished its list (ALLDONE), then uses the time left before the box destroys itself: magi_l2.py END_MIN (minutes after T0)."""
import shutil, sys, time
import magi
from magi import cap, FIX, BG, W, run, graph
magi.SHOTS["L2"] = ("f_flare2.jpg", 1302, cap(
    "Starting from the first frame, the dragon glides in, brakes with open wings and lands on top of the fortress wall in one single heavy impact that breaks the stones under him, stays planted, folds his wings and looks out over the city.",
    "One violent blow, then the calm of a king.",
    [("0.0-0.7", "He glides in over the wall and loses speed, wings spread wide and held open against the air, hind legs stretched forward to the stones.", BG, FIX),
     ("0.7-1.5", "One single impact: all four feet hit the wall together. In the same instant the stones crack under the claws, dust bursts outward, broken stones fly off the edge and fall. The knees bend deeply, the chest sinks low, the head stays high above the shoulders.", BG, FIX),
     ("1.5-4.5", "The feet stay planted in the same place, gripping the stone. The open wings sink forward with the momentum and fold straight in against the sides, finger bones closing one after another. The tail sinks and settles along the wall. The dust drifts off to the right, the last stones roll over the edge.", BG, FIX),
     ("4.5-10.0", "He stands still and heavy on all four legs with folded wings, breathes with slowly moving ribs, lifts his head and turns his gaze over the city. His neck keeps its length.", BG, FIX)],
    "The dragon in mid-air just above the top of the wall, wings spread, heading right."))
if __name__ == "__main__":
    end = float(open(W + "/T0").read()) + float(sys.argv[1]) * 60
    while "ALLDONE" not in open(W + "/q.log").read(): time.sleep(2)
    magi.STEPS = min(50, int((end - time.time() - 75) / 20.2))   # 75 s for reading the prompt, decoding and the way home
    if magi.STEPS < 30: print("FAIL clips/L2_540.mp4 only", magi.STEPS, "steps possible", flush=True); sys.exit()
    print("L2 steps", magi.STEPS, flush=True); t = time.time(); h = run("127.0.0.1:8188", graph("L2", False))
    f = [x for o in h["outputs"].values() for v in o.values() if isinstance(v, list) for x in v if isinstance(x, dict) and str(x.get("filename", "")).endswith(".mp4")]
    if h["status"]["status_str"] == "success" and f: shutil.copy(f"{W}/ComfyUI/output/{f[0]['subfolder']}/{f[0]['filename']}", W + "/clips/L2_540.mp4"); print(f"OK clips/L2_540.mp4 {int(time.time() - t)} s", flush=True)
    else: print("FAIL clips/L2_540.mp4", str([m[1].get("exception_message") for m in h["status"]["messages"] if m[0] == "execution_error"])[:400], flush=True)
