#!/usr/bin/env python3
"""Picture jobs for the two dashboards, from catalog.json.   dash_jobs.py <out.json>     run on the box with projects/vasilisa/box/run_kf.py base|settings|drawing_styles
settings: the same person, place in the frame and light in every world, one neutral hand.   drawing_styles: one picture repainted by every hand, so only the hand changes."""
import json, os, sys
D = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "catalog.json"))); SIZE = [1216, 704]
BASE = ("Wide film frame. A young woman with a long copper-red braid in a red embroidered dress and a cream shawl stands at the left on a forest path and holds up a small lantern. "
        "On the right an old crooked log cottage with a mossy roof and two glowing windows stands on two giant bird legs, a wooden fence in front, tall birch and fir trees behind, thin mist, evening. Natural realistic painting, clear shapes, balanced light and colour.")
WORLD = ("Wide film frame at eye level, late afternoon sun from the left. In the foreground at the left third one young woman in full local dress walks toward us and carries a basket. Behind her at the right the most typical street, houses and landmark of the place, "
         "a few townspeople in the distance. World: {p}. Finely detailed natural concept painting, true materials, clear daylight colour.")
dash = {"base": [{"id": "base", "src": [], "size": SIZE, "seed": 5100, "prompt": BASE}],
        "settings": [{"id": "set_" + s["id"], "src": [], "size": SIZE, "seed": 5200, "prompt": WORLD.format(p=s["prompt"])} for s in D["settings"]],
        "drawing_styles": [{"id": "sty_" + s["id"], "src": ["cand/dash/base.png"], "size": SIZE, "seed": 5300,
                            "prompt": f"Repaint the whole of image 1 by hand as {s['prompt']}. Every surface, the figure, the trees, the cottage and the sky are made in this technique, with its typical marks, colours and materials clearly visible. Keep the same scene and composition."} for s in D["drawing_styles"]]}
json.dump(dash, open(sys.argv[1], "w"), indent=1); print({k: len(v) for k, v in dash.items()})
