#!/usr/bin/env python3
"""More takes on a running box, once magi.py has finished its list (ALLDONE) or after the clip named in AFTER (AFTER=L2_540): magi_more.py END_EPOCH NAME[:1080] ... A file /workspace/SKIP_<clip> leaves that clip out."""
import os, shutil, sys, time
import magi, magi_l2
from magi import cap, W, run, graph
CAM = "Wide shot from the wall. The camera turns smoothly to the left with him and keeps both him and the flag tower in frame."
BG = "The storm clouds drift steadily to the right, the flag flutters hard, dry grass bends in the wind, the city lies clear and sharp below."
magi.SHOTS["T2"] = ("bank.jpg", 1202, cap(
    "Starting from the first frame, the dragon banks at speed past the fortress wall, passes behind the flag tower in a wide circle over the city and comes back towards the wall, now flying to the right.",
    "The king circles his fortress before he lands: speed, weight, control.",
    [("0.0-2.0", "He drives forward to the left at high speed in a steep bank. The raised wing comes down in one deep stroke, he levels out, neck stretched forward, hind legs trailing, tail following late. The wings are thick opaque leather, deep dark red from both sides in sun and in shade. A thin veil of dust lifts from the top of the wall and is gone.", BG, CAM),
     ("2.0-4.5", "Two powerful wing beats with a wide reach to both sides, his head always clear in front of the wings. He passes the flag tower on its far side, over the city, moving forward the whole time.", BG, CAM),
     ("4.5-7.0", "Above the city he leans into a wide turn to the right, one wing low and one wing high, the neck bending into the curve and the body following in one long arc.", BG, CAM),
     ("7.0-10.0", "He comes out of the turn flying to the right, back towards the fortress wall, growing larger, wings open in a fast glide, head forward, eyes on the wall.", BG, CAM)],
    "The dragon in mid-air in a banked turn above the wall, seen from the side, heading left."))
for new, old, seed in (("L3", "L2", 1303), ("T3", "T2", 1203)): magi.SHOTS[new] = (magi.SHOTS[old][0], seed, magi.SHOTS[old][2])   # same shot, other seed
magi.SHOTS["N"] = ("nye.jpg", 2701, "")   # New Year film, text comes from magi_nye.py
def swap(text, *pairs):
    for x, y in pairs: assert text.count(x) == 1, x; text = text.replace(x, y)
    return text
# after take 1: broken paving that stays broken, many small stones, and something to do at the end
magi.SHOTS["L3"] = ("f_flare2.jpg", 1303, swap(magi.SHOTS["L2"][2],
    ("the stones crack under the claws, dust bursts outward, broken stones fly off the edge and fall.", "the paving under the claws shatters and sinks into a shallow crater with long cracks, dust bursts outward, many small and fist-sized pieces of stone spray low to the sides and rain over the edge."),
    ("the last stones roll over the edge.", "the last pieces roll over the edge; the crater and the cracks stay in the wall."),
    ("lifts his head and turns his gaze over the city. His neck keeps its length.", "looks over the city, then slowly raises his head and looks up into the dark clouds above it, the jaw opening slightly. His neck keeps its length.")))
if __name__ == "__main__":
    end = float(sys.argv[1])
    wait = f"clips/{os.environ['AFTER']}.mp4" if os.environ.get("AFTER") else "ALLDONE"
    while wait not in open(W + "/q.log").read(): time.sleep(2)
    for a in sys.argv[2:]:
        name, _, big = a.partition(":"); n = f"{name}_{'1080' if big else '540'}"; t = time.time()
        if os.path.exists(f"{W}/SKIP_{n}"): print(f"FAIL clips/{n}.mp4 left out on purpose", flush=True); continue
        if end - t < 18 * 60: print(f"FAIL clips/{n}.mp4 no time left", flush=True); continue
        g = graph(name, bool(big))
        if name == "N": import magi_nye; g = magi_nye.change(g)
        h = run("127.0.0.1:8188", g)
        f = [x for o in h["outputs"].values() for v in o.values() if isinstance(v, list) for x in v if isinstance(x, dict) and str(x.get("filename", "")).endswith(".mp4")]
        if h["status"]["status_str"] == "success" and f: shutil.copy(f"{W}/ComfyUI/output/{f[0]['subfolder']}/{f[0]['filename']}", f"{W}/clips/{n}.mp4"); print(f"OK clips/{n}.mp4 {int(time.time() - t)} s", flush=True)
        else: print(f"FAIL clips/{n}.mp4", str([m[1].get("exception_message") for m in h["status"]["messages"] if m[0] == "execution_error"])[:400], flush=True)
