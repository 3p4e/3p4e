#!/usr/bin/env python3
"""The dragon example of tutorial S14 [1:05-3:21] with our own models: a place, ONE picture of the dragon sitting on that place, ONE short text, one action, 10 seconds, the same request several times.
No 3D guide for the dragon: the video model makes the movement. (docs part 3, section 17)
  replica.py place            photo of the empty fortress, two seeds   -> qt/rep/place_SEED.png     look, then: replica.py use place=SEED
  replica.py dragon           the 3D dragon laid into that photo, made real  -> qt/rep/dragon_SEED.png    look, then: replica.py use dragon=SEED
  replica.py start            the same place from the drone's starting point -> qt/rep/start_SEED.png     look, then: replica.py use start=SEED
  replica.py clips [prefix]   RH = drone hovers (first and last picture from one point), RC = drone moves in (first picture from the starting point)
Inputs in qt/rep: empty_far.jpg empty_near.jpg dragon_near.jpg mask_near.png"""
import os, shutil, sys
sys.argv, args = [sys.argv[0], "plan"], sys.argv[1:]
import importlib.util as U
_s = U.spec_from_file_location("queue_run", os.path.join(os.path.dirname(os.path.abspath(__file__)), "run.py")); Q = U.module_from_spec(_s); _s.loader.exec_module(Q)
n, IN, P = Q.n, Q.IN, f"{Q.G}/rep"; os.makedirs(P, exist_ok=True)
SCENE = "A drone view of a medieval hilltop fortress of pale beige limestone: a long curved wall with battlements, a round open stone tower in the foreground where the walls meet, a straight wall running back to the right, grass and footpaths inside the walls, dense dark green trees on the right, a curved asphalt road below, a wide modern city of pale apartment blocks and red roofs behind, a dark green mountain on the left, pale blue sky, low morning sun. "
DRAGON = "a colossal midnight blue dragon with a golden scaled chest, broad violet bat wings and long dark horns ringed with gold"
TEXT = "A drone view of a medieval hilltop fortress of pale beige limestone with a round stone tower in the foreground, dark green trees on the right, a modern city and mountains behind, low warm evening sun. The fortress is empty and quiet. At about two seconds " + DRAGON + " flies in over the city from the upper right with deep, heavy wing beats, his mouth closed, his neck curved and his long tail swinging behind him. The wind of his wings bends the trees. He spreads his wings wide, brakes in the air and drops onto the round stone tower with his full weight; stones break off the edge and fall, and dust bursts from the wall. He settles, holds his wings open and lifts his head. "
FLY = "A drone view of a medieval hilltop fortress of pale beige limestone with a round stone tower in the foreground, dark green trees on the right, a modern city and mountains behind, low warm evening sun. " + DRAGON.replace("a colossal", "A colossal") + " is in the air behind the fortress and flies toward us and down to the tower with deep, heavy wing beats, his mouth closed, his long tail swinging behind him. The wind of his wings bends the trees. Above the tower he spreads his wings wide, brakes in the air and drops onto the round stone tower with his full weight; stones break off the edge and fall, and dust bursts from the wall. He settles, holds his wings open and stands still like a king. "
PORTAL = "Seen from behind, a colossal midnight blue dragon with violet wings and dark horns ringed with gold sits on a round stone tower high above a modern city with a river and mountains, at dusk. He looks up into the wide empty sky. He breathes in, his back and shoulders rise, his spines lift and the gold on his horns begins to glow. The clouds above the city begin to turn. A small point of light tears open in the sky in front of him and grows quickly into a gigantic round portal: a black hole full of stars and violet mist inside a turning ring of torn clouds, golden sparks and blue lightning. The wind pulls at his wings, dust and leaves fly past him toward the portal, and its light runs over the roofs of the city and along his neck. He keeps his eyes on it and holds still. "
END = {"RP": "The camera stands still. ", "RF": "The drone hovers in place. ", "RH": "The drone hovers in place. ", "RC": "The drone moves slowly forward and down toward the tower. "}
FILM = "Real drone footage of a real animal, natural light."


def picture(kind, seed):
    g = Q.T.edit("p03", seed, False, kind != "dragon", .9 if kind != "dragon" else .62, 4.0); g["o"]["inputs"]["filename_prefix"] = "qt/rep"
    if kind == "dragon": g = Q.T.edit("p03", seed, False, True, .72, 4.0); g["o"]["inputs"]["filename_prefix"] = "qt/rep"
    g["i1"]["inputs"]["image"] = {"place": "rep_empty_near.jpg", "start": "rep_empty_far.jpg", "dragon": "rep_paste.png"}[kind]
    t = {"place": "Turn picture 1 into a real photograph. " + SCENE + "Every flat surface becomes a natural one: weathered limestone blocks with worn edges, real grass, real trees with fine leaves, real buildings with windows and balconies, real asphalt. Trace picture 1 exactly: the same camera angle, walls, tower, roads and houses. A real drone photograph with natural muted colours.",
         "dragon": "Make the dragon in picture 1 a real living animal photographed on this tower: thick wrinkled hide with fine irregular scales, folds of skin at the joints, strong muscles under the skin, thin leathery wing skin with veins, a heavy skull with brow ridges and wet eyes, worn claws that grip the stones, a real crown of scratched gold with turquoise stones. Its tail lies over the top of the wall. It casts a soft shadow on the stones. Keep its size, pose and place, and keep the fortress, trees, road, city, sky and camera exactly as they are. A real drone photograph with natural muted colours."}
    t["start"] = t["place"] + " Picture 2 is a photograph of the same place from closer: take from it the stone, the trees, the houses, the light and the haze."
    if kind == "start": g["i2"] = n("LoadImage", image="rep_place.png")
    for k in ("p", "q"):
        if kind == "start" and "image1" in g[k]["inputs"]: g[k]["inputs"]["image2"] = ["i2", 0]
    g["p"]["inputs"]["prompt"] = t[kind]; return g


KEEP = " Keep every scale, fold and muscle, the golden crown, the two feelers, the pose of head, body, legs and tail, and keep the fortress, trees, road, city, sky, light and camera exactly as they are. A real drone photograph with natural muted colours."
HIDE = "Change only the skin colour of the dragon in picture 1: deep sapphire blue hide like the skin of a real blue lizard, with darker blue on the back and small natural differences in tone, dull gold scales on the throat and belly, dark purple wing skin with visible veins and gold-brown wing bones."
COLOUR = {"skin": HIDE + KEEP, "wings": HIDE + " Open both wings half way, so that the broad thin wing skin stretched between the long finger bones is clearly visible on both sides of the body." + KEEP}


def colour(kind, seed):                                            # normal edit of the most lifelike dragon picture: one repair in the picture, not in the clip text
    g = Q.T.edit("p03", seed, False, True, 1.0, 4.0); g["i1"]["inputs"]["image"] = "rep_dragon_raw.png"; g["p"]["inputs"]["prompt"] = COLOUR[kind]; g["o"]["inputs"]["filename_prefix"] = "qt/rep"; return g


LORD = {"sovereign": "The head is long, heavy and noble: a broad wedge-shaped skull with strong jaw muscles, a high brow ridge that shades deep-set amber eyes with narrow pupils, fine lips over the teeth. Two long ivory horns sweep back from the brow in one smooth curve. A crown of old hand-forged gold with seven tall points and turquoise stones sits low on the forehead, fitted around the base of the horns. ",
        "elder": "The head is long and narrow like a noble horse with the jaws of a monitor lizard, with high cheekbones and calm, wise golden eyes under a sharp brow. Behind the skull rises a crest of long overlapping sapphire plates edged with gold, like the ruff of a king. A slim crown of old hand-forged gold with seven tall points and turquoise stones rests in front of the crest and follows the shape of the skull. "}


def hero(kind, seed):                                              # the design itself, large in the picture; the wide shot takes its look from here
    g = Q.T.edit("p03", seed, False, True, 1.0, 4.0); g["i1"]["inputs"]["image"] = "rep_hero_base.jpg"; g["o"]["inputs"]["filename_prefix"] = "qt/rep"
    g["p"]["inputs"]["prompt"] = ("Redesign the dragon in picture 1 as the king of all dragons, an old and powerful living animal, photographed from close by. " + LORD[kind] + "Two long thin feelers grow from the brow beside the crown. The neck is thick and arched like a stallion's, the chest deep and broad, the shoulders heavy with muscle that carries the wings. "
        "It has four strong legs, each foot with four toes and dark curved claws that grip the stone, and two great wings held half open: long finger bones, thin violet skin between them with branching veins, low sun shining through the skin. "
        "The hide is deep sapphire blue: small round scales on the face, larger overlapping scales on neck and flanks, broad gold plates down the throat and belly, a row of blue spines along the back, small scars and worn edges, a soft sheen where the light meets the scales. He stands upright and still on the round stone tower, head high, looking into the distance. "
        "Low warm sun from the left, soft shadows on the right side, green park and city out of focus behind. The whole dragon is inside the picture. A real wildlife photograph taken with a long lens, sharp on the eye."); return g


def clip(arm, seed, frames):                                       # first and last picture, text, no guide
    g = Q.length(Q.R.ltx("gear", seed, False), frames); g["i0"]["inputs"]["image"] = {"RP": "sky_a.png", "RF": "rep_fly.png", "RH": "rep_place.png", "RC": "rep_start.png"}[arm]; g["i1"]["inputs"]["image"] = "sky_b.png" if arm == "RP" else "rep_dragon.png"; g["p"]["inputs"]["text"] = {"RF": FLY, "RP": PORTAL}.get(arm, TEXT) + END[arm] + (FILM if arm != "RP" else "Real film footage, epic scale, natural light.")
    return g | {"o": n("SaveVideo", video=["cv", 0], filename_prefix="qt/r", format="mp4", codec="h264")}


JOBS = [(f"{a}_{f}_s{k + 1}", a, 9101 + k, f) for k in range(4) for a, f in (("RP", 193), ("RF", 193), ("RH", 241))]
if __name__ == "__main__":
    c, a = args[0], args[1:]
    if c == "plan":
        for i, m, s, f in JOBS: g = clip(m, s, f); print(i, f, "frames", len(g["p"]["inputs"]["text"].split()), "words")
        for k in ("place", "dragon", "start"): picture(k, 1)
        for k in COLOUR: colour(k, 1)
        for k in LORD: print("hero", k, len(hero(k, 1)["p"]["inputs"]["prompt"].split()), "words")
    if c in ("place", "dragon", "start"):
        for f in ("empty_near", "empty_far"): shutil.copy(f"{P}/{f}.jpg", f"{IN}/rep_{f}.jpg")
        if c == "dragon":                                          # paste the 3D dragon and its shadow into the chosen photo
            import numpy as np; from PIL import Image, ImageFilter
            L = lambda p: np.asarray(Image.open(p).convert("RGB"), float); ph, e, d = L(f"{IN}/rep_place.png"), L(f"{P}/empty_near.jpg"), L(f"{P}/dragon_near.jpg"); m = np.asarray(Image.open(f"{P}/mask_near.png").convert("L").filter(ImageFilter.GaussianBlur(.8)), float)[..., None] / 255
            sh = np.clip(((d + 8) / (e + 8)).mean(2), .35, 1); sh = np.asarray(Image.fromarray((sh * 255).astype("uint8")).filter(ImageFilter.MedianFilter(5)).filter(ImageFilter.GaussianBlur(2)), float)[..., None] / 255
            Image.fromarray(np.clip(ph * sh * (1 - m) + d * m, 0, 255).astype("uint8")).save(f"{IN}/rep_paste.png"); shutil.copy(f"{IN}/rep_paste.png", P)
        for s in (9001, 9002):
            dst = f"{P}/{c}_{s}.png"
            if not os.path.exists(dst): Q.T.run(picture(c, s), dst, f"{c} {s}")
    if c == "colour":                                              # colour SEED of the dragon picture to repair -> qt/rep/dragon_skin1.png ...
        shutil.copy(f"{P}/dragon_{a[0]}.png", f"{IN}/rep_dragon_raw.png")
        for s in (1, 2):
            for k in COLOUR:
                dst = f"{P}/dragon_{k}{s}.png"
                if not os.path.exists(dst): Q.T.run(colour(k, 9200 + s), dst, f"colour {k} {s}")
    if c == "hero":
        shutil.copy(f"{P}/hero_base.jpg", f"{IN}/rep_hero_base.jpg")
        for s in (1, 2):
            for k in LORD:
                dst = f"{P}/hero_{k}{s}.png"
                if not os.path.exists(dst): Q.T.run(hero(k, 9300 + s), dst, f"hero {k} {s}")
    if c == "use":
        for x in a: k, s = x.split("="); shutil.copy(f"{P}/{k}_{s}.png", f"{IN}/rep_{k}.png"); print("chosen", k, s)
    if c == "clips":
        for i, m, s, f in JOBS:
            dst = f"{P}/{i}.mp4"
            if (a and not i.startswith(tuple(a))) or os.path.exists(dst): continue
            Q.T.run(clip(m, s, f), dst, i)
