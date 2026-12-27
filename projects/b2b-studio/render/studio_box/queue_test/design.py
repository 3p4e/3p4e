#!/usr/bin/env python3
"""Dragon king from a blank page: text to picture with Qwen-Image-2512 (Apache 2.0), no 3D model and no earlier picture as input. Five designs that differ in kind, two tries each.
  design.py plan | design.py go [name]   -> qt/hero/NAME_SEED.png"""
import shutil, importlib.util as U, os, sys
args = sys.argv[1:]; sys.argv = [sys.argv[0], "plan"]
_s = U.spec_from_file_location("queue_run", os.path.join(os.path.dirname(os.path.abspath(__file__)), "run.py")); Q = U.module_from_spec(_s); _s.loader.exec_module(Q)
n, P = Q.n, f"{Q.G}/hero"; _get = Q.R.get
def first(path, body=None, *a): return _get(path, body | {"front": True}, *a) if path == "/prompt" else (_get(path, body, *a) if body is not None else _get(path, *a))
Q.R.get = first                                                    # the owner waits for these: ahead of the other tests
BODY = "It has four powerful legs with gripping clawed feet and one pair of huge wings that grow from massive shoulder muscles; the whole animal is inside the picture. "
SHOT = "It stands on the broken top of a round tower of pale old stone at first light, a wide valley city and dark mountains far below in blue haze. Low golden sun from the side. Real wildlife photograph of a living animal, long lens, natural colours, sharp on the eyes, every hair and scale clear."
KING = {  # "moth" (first version made, rejected by the owner 27 Dec: do not bring back)
 "pearl": "The ancient king of all dragons, a long graceful giant with the calm strength of a stag. His scales are mother of pearl: white and silver with green, rose and blue light sliding over them as he turns. Great antlers of living gold branch from his brow and close above his head into a crown, with small drops of dew on every point. A pale mane runs from the back of the skull down the arched neck. The wings are vast and thin like wet silk, and the sun shows every vein in them. His eyes are pale green and wise. ",
 "vulture": "The ancient king of all dragons, an immense feathered dragon built like a bearded vulture and a lion. Long slate black flight feathers with bright shafts, a thick mane of rust red and cream feathers around neck and chest, golden scales on the legs and the hard edges of the face. A strong hooked muzzle with teeth, fierce golden eyes inside a red ring, a black mask. High stiff golden quills rise from the back of his head in a full circle like a crown. The wings are half raised, each feather apart at the tips. ",
 "crystal": "The ancient king of all dragons, a massive dragon as old as the mountain. His hide is black volcanic stone and hard plates, cracked along the joints, and deep red light glows in the cracks with each breath. A crown of long clear ruby red crystals grows out of the bone of his skull, uneven and sharp, lit from inside by the sun. A broad heavy head with a scarred jaw, small burning orange eyes. The wings are dark smoky skin over thick bones, torn at the edges, and red light shines through them. ",
 "emperor": "The ancient king of all dragons, a colossal classic dragon with a huge muscular body. Deep midnight blue scales edged with worn gold, broad golden plates on throat and belly, a long heavy skull with strong jaws, high brow ridges and burning golden eyes. Eight dark horns sweep back from his head, bound together by a crown of old hammered gold with raw turquoise stones that sits deep between them. Great wings of dark violet skin are raised high, the sun glowing through them. "}


def picture(k, seed):
    return {"m": n("UNETLoader", unet_name="qwen_image_2512_fp8_e4m3fn.safetensors", weight_dtype="default"), "sh": n("ModelSamplingAuraFlow", model=["m", 0], shift=3.1), "c": n("CLIPLoader", clip_name="qwen_2.5_vl_7b_fp8_scaled.safetensors", type="qwen_image"), "v": n("VAELoader", vae_name="qwen_image_vae.safetensors"),
            "p": n("CLIPTextEncode", text=KING[k] + BODY + SHOT, clip=["c", 0]), "q": n("CLIPTextEncode", text="cartoon, toy, plastic, 3D render, painting, extra legs, extra wings, extra heads, deformed anatomy, text, watermark", clip=["c", 0]), "e": n("EmptySD3LatentImage", width=1664, height=928, batch_size=1),
            "s": n("KSampler", model=["sh", 0], positive=["p", 0], negative=["q", 0], latent_image=["e", 0], seed=seed, steps=40, cfg=4.0, sampler_name="euler", scheduler="simple", denoise=1.0), "d": n("VAEDecode", samples=["s", 0], vae=["v", 0]), "o": n("SaveImage", images=["d", 0], filename_prefix="qt/hero")}


# the hero (owner's choice, 27 Dec): the Emperor, improved. "fresh" = new picture from text; "same" / "whole" = repair of the approved picture emperor_41
FRESH = ("The ancient emperor of all dragons, a colossal living dragon, seen whole from the front left side, from the claws to the tip of the tail. He stands tall and still like a proud stag, neck long, thick and arched, head high and turned a little to the side, jaws closed, lips covering the teeth, stern and calm. "
         "Deep midnight blue scales, large and worn on neck and shoulders, small and fine on the face, with a thin natural golden sheen along their edges. Broad old-gold plates run from the throat down the chest and belly. A long heavy skull with strong jaws, a high brow ridge that shades burning golden eyes with narrow pupils. Eight dark ribbed horns sweep back from his head; a broad band of old hammered gold with one large turquoise stone on the brow and smaller ones beside it lies tight around the base of the horns. "
         "Two enormous wings of dark violet skin, half open and completely inside the picture, with long finger bones, fine veins and smooth whole edges, the sun glowing through them. Four powerful legs with strong tendons, dark curved claws gripping the stone, a long heavy tail that curves around the tower. "
         "He stands on the broken top of a round tower of pale old stone, far enough away that there is sky around him; a wide valley city and dark mountains far below in blue haze. Low golden sun from the side, soft shadow on the other side of his body. Real wildlife photograph of a living animal, long lens, natural colours, sharp on the eyes.")
LIVE = " Keep this same dragon: the same head shape, the same eight horns, the same gold band with turquoise stones around the base of the horns, the same midnight blue scales, golden chest plates and violet wings, the same tower, mountains and low sun. A real wildlife photograph."
SAME = "Edit the dragon in picture 1. His jaws are closed and his lips cover the teeth, his look is stern and calm like a ruler. The edges of the wings are smooth and whole. The gold on the blue scales is only a thin natural sheen along their edges. Keep the pose and the camera." + LIVE
WHOLE = "Photograph the dragon in picture 1 again from further away, so that the whole animal is inside the picture with sky around it: both wings half open from tip to tip, all four legs and the long heavy tail curving around the tower. He stands tall and still with a long arched neck, head high, jaws closed, lips covering the teeth, stern and calm like a ruler. The edges of the wings are smooth and whole." + LIVE


def hero(kind, seed):
    if kind == "fresh": g = picture("emperor", seed); g["p"]["inputs"]["text"] = FRESH; g["q"]["inputs"]["text"] += ", open mouth, visible teeth, grin, holes in wings, cropped wings"; return g
    g = Q.T.edit("p03", seed, False, True, 1.0, 4.0); g["i1"]["inputs"]["image"] = "hero_emperor.png"; g["p"]["inputs"]["prompt"] = {"same": SAME, "whole": WHOLE}[kind]; g["o"]["inputs"]["filename_prefix"] = "qt/hero"; return g


# second hero (owner, 27 Dec: "make them both"): the Pearl King, repaired from the approved picture pearl_41. "antlers" keeps his head; "horns" gives him a harder one
PLIVE = " Keep this same dragon: the same body, stance, legs, tail and wings, the same white mother-of-pearl scales with green, rose and blue light, the pale mane, the pale green eyes, the same tower, mountains and low sun. The air around him is clear. Keep the camera. A real wildlife photograph."
PEARL = {"antlers": "Edit the dragon in picture 1. The golden antlers themselves are his crown: a ring of short golden points grows out of the bone between them and joins both antlers, all one piece of living gold. His mouth is a straight closed line, his brow is heavy, his look is stern and wise like a ruler." + PLIVE,
         "horns": "Edit the dragon in picture 1. In place of the antlers and ears, six long smooth horns of pale gold sweep back from his brow and rise together as a natural crown growing out of the bone, the tallest in the middle. The skull is longer and heavier with a strong jaw and a high brow ridge. His mouth is a straight closed line, his look is stern and wise like a ruler." + PLIVE}


def pearl(kind, seed): g = hero("same", seed); g["i1"]["inputs"]["image"] = "hero_pearl.png"; g["p"]["inputs"]["prompt"] = PEARL[kind]; return g


# one repair at a time on a finished picture: design.py fix mouth hero_whole_51 -> hero_whole_51_mouth_SEED.png
# lesson 27 Dec: the word "crown" always gives a metal crown on top of the head; for a grown one describe only the horns
# owner, 27 Dec: Pearl King keeps his antlers (no metal, no other horns); the Emperor's gold band is good
FIX = {"antlers": "Remove the small gold ornament that stands on the head between the two antlers of the dragon in picture 1. In its place there is only his own head: smooth white mother-of-pearl scales and a little pale mane between the roots of the antlers. Remove the water drops hanging from the antlers. Keep both golden antlers exactly as they are, with every branch, and keep the face, eyes, ears, mane, neck, body, wings, legs, tail, tower, valley, light and camera exactly as they are.",
       "mouth": "Close the mouth of the dragon in picture 1 completely: the upper and lower jaw touch, scaly lips meet in one straight dark line and cover every tooth, the corners of the mouth point slightly down. His expression is stern, calm and proud. Keep everything else exactly as it is: the dragon, the crown, the wings, the tower, the sky, the light and the camera."}
# owner, 27 Dec: no human headwear on a dragon; the horns themselves are the crown
HEAD = "Close up of the head of a midnight blue dragon with a firmly closed mouth, looking to the right. Keep every horn of picture 1 exactly where it is, with the same shape, number and length. The forehead is natural dragon skin: dark blue scales and a bony ridge run from the nose up between the roots of the horns, and the horns grow straight out of the skull. "
TAIL_ = " Keep the head, the closed mouth, the burning golden eye, the spikes on the jaw, the golden throat, the sky and the light of picture 1. A real wildlife photograph, every scale sharp."
CROWN = {"rings": HEAD + "Each large horn wears two or three heavy rings of old hammered gold, forged tightly around the horn like bracelets on an arm, some broad and engraved, some narrow, a few set with raw turquoise, scratched and dented by age, with dark horn visible between the rings." + TAIL_,
         "veins": HEAD + "Molten gold has run into the grooves and cracks of the horns and hardened there: bright gold veins climb from the roots to the sharp tips, thick at the bottom and thin at the top." + TAIL_}
PEARL_ON = "A huge white dragon with mother-of-pearl scales, golden antlers and a pale mane stands on the broken top of an old round stone tower high above a city in a valley, low golden sun from the right. "
MOVE = {"alive": PEARL_ON + "He breathes slowly, his chest rises and falls. He turns his long neck and looks down at the city, his mane moves in the wind, his tail sways and his claws shift on the stone. Then he opens his wings wider and the thin skin tightens. The camera stands still. Real wildlife footage of a living animal, long lens, natural light.",
        "takeoff": PEARL_ON + "He bends his legs, his shoulders tighten and he lifts both wings high. He pushes off with all four legs and beats his wings down with heavy force; small stones and dust fly off the tower. He rises into the air to the left with deep, slow wing beats, his legs fold under his body and his tail swings behind him. The camera stands still. Real wildlife footage of a living animal, long lens, natural light."}
EMP_ON = "A colossal midnight blue dragon with a golden scaled chest, long dark horns ringed with gold sits on top of an old round stone tower at sunset, his long tail wrapped around the tower. "
EMOVE = {"alive": EMP_ON + "He breathes slowly and heavily, the golden chest plates spread and close. He turns his long neck and head slowly to the left and looks down into the valley, his mouth closed. The tail slides along the stone, the claws tighten on the edge and both wings sink a little and rise again, the thin skin trembling in the wind. The camera stands still. Real wildlife footage of a living animal, long lens, natural light.",
         "takeoff": EMP_ON + "He bends his legs, his shoulders tighten and he lifts both wings high. He pushes off with all four legs and beats his wings down with heavy force; stones break off the edge of the tower and dust flies. He rises into the sky with deep, slow wing beats, his mouth closed, his tail unwinding from the tower and swinging behind him. The camera stands still. Real wildlife footage of a living animal, long lens, natural light."}
if args[0] == "move":                                              # first movement: one picture, one short text, one action, no 3D guide
    import shutil
    who = args[1] if len(args) > 1 else "pearl"; shutil.copy(f"{P}/{who}_first.jpg", f"{Q.IN}/{who}_first.jpg"); M = {"pearl": MOVE, "king": EMOVE}[who]
    for s in (81, 82):
        for k in M:
            dst = f"{P}/{who}_{k}_{s}.mp4"
            if not os.path.exists(dst): Q.T.run(Q.still(f"{who}_first.jpg", M[k], s, 121), dst, f"move {who} {k} {s}")
    print("MOVE_DONE", flush=True)
elif args[0] == "portal":                                          # next shot: we stand behind the Emperor and look with him at the sky, so he always faces the portal
    LOOK = "Picture 1 shows a midnight blue dragon with violet wings, a golden chest and dark horns ringed with gold. Picture 2 shows the place: an old pale stone fortress with a round tower above a modern city with mountains at sunset. Make a new photograph: the same dragon stands on the round stone tower of the fortress, seen from behind and a little from the left, from a low camera close behind him. We see his broad scaled back, the row of spines, the folded wing bones, his long neck stretched up and the back of his head with the ringed horns; he looks up into the sky away from us. In front of him and far below lies the whole city between the mountains. The upper two thirds of the picture are sky. "
    SKY = {"calm": "The evening sky above the city is wide, clear and empty, with a few thin clouds.",
           "open": "High in the sky straight in front of him a gigantic round portal has opened: a deep black hole full of stars and violet mist, wider than the city, its edge a slowly turning ring of torn clouds, golden sparks and cold blue lightning. The light of the portal falls on the roofs of the city, on the mountains and on the edges of his horns and wings."}
    for s in (95, 96):
        for k in SKY:
            g = Q.T.edit("p03", s, True, True, 1.0, 4.0); g["i1"]["inputs"]["image"] = "king_look.jpg"; g["i2"]["inputs"]["image"] = "rep_place.png"; g["o"]["inputs"]["filename_prefix"] = "qt/hero"
            g["p"]["inputs"]["prompt"] = LOOK + SKY[k] + " One single real photograph, epic scale, sharp, natural grain."; g["q"]["inputs"]["prompt"] = "dragon looking at the camera, dragon face from the front, two dragons, tiara, cartoon, plastic, 3D render, low quality"; g["q"]["inputs"]["image2"] = ["i2", 0]
            Q.T.run(g, f"{P}/portal_{k}_{s}.png", f"portal {k} {s}")
    print("PORTAL_DONE", flush=True)
elif args[0] == "sky":                                             # sky PICTURE : clean the start picture, then open the portal in the SAME picture, so first and last frame line up
    SAME_ = " Keep the dragon, his head looking up, his horns with gold rings, his back, his wings, the tower under him, the mountains, the camera and the framing exactly as they are. One single real photograph, sharp, natural grain."
    def one(src, dst, text, neg, seed):
        if os.path.exists(f"{P}/{dst}.png"): return
        shutil.copy(f"{P}/{src}.png", f"{Q.IN}/{src}.png"); g = Q.T.edit("p03", seed, False, True, 1.0, 4.0); g["i1"]["inputs"]["image"] = f"{src}.png"; g["p"]["inputs"]["prompt"] = text + SAME_; g["q"]["inputs"]["prompt"] = neg + ", cartoon, plastic, 3D render, low quality"; g["o"]["inputs"]["filename_prefix"] = "qt/hero"; Q.T.run(g, f"{P}/{dst}.png", f"sky {dst}")
    import shutil
    one(args[1], "sky_first", "Replace the stone fortress with its walls and two round towers on the right side of the picture, and the grass inside it, with the continuing modern city: pale apartment blocks, red roofs, streets, a river with bridges and parks with trees, in the same evening light, reaching to the mountains.", "fortress on the right, castle walls, second tower", 97)
    for seed in (98, 99):
        one("sky_first", f"sky_last_{seed}", "In the sky above the city, in the empty space to the right of the dragon's head where he is looking, a gigantic round portal has opened: a deep black hole full of stars and violet mist, wider than the city below, its edge a turning ring of torn clouds, golden sparks and cold blue lightning. Its light falls on the roofs of the city, on the mountains and on the edges of his face, horns and wings.", "small portal, second dragon, neon sign, metal ring", seed)
    print("SKY_DONE", flush=True)
elif args[0] == "horde":                                           # last picture of the horde shot; its first picture is the open portal (sky_b)
    for s in (101, 102):
        g = Q.T.edit("p03", s, True, True, 1.0, 4.0); g["i1"]["inputs"]["image"] = "sky_b.png"; g["i2"]["inputs"]["image"] = "pearl_first.jpg"; g["o"]["inputs"]["filename_prefix"] = "qt/hero"
        g["p"]["inputs"]["prompt"] = "Picture 1 is a dragon sitting on a tower above a city, looking at a gigantic portal in the sky. Picture 2 shows another dragon: the white pearl dragon with golden antlers. Add to picture 1 a great horde of dragons pouring out of the black centre of the portal and spreading over the sky above the city. In front, large and clear, flies the white pearl dragon of picture 2 with golden antlers and wide rose coloured wings, coming toward the tower. Behind him come many other dragons of different kinds and sizes, black, dark red, bronze and grey green, with spread wings in different poses, the nearest ones large, the farther ones smaller and smaller, down to tiny dots deep inside the portal. Their shadows fall on the roofs of the city. Keep the dark blue dragon on the tower, his head, horns and wings, the portal, the city, the river, the mountains, the camera and the framing exactly as they are. One single real photograph, epic scale, sharp, natural grain."
        g["q"]["inputs"]["prompt"] = "birds, bats, identical copies, riders, dragon in front of the blue dragon, cartoon, plastic, 3D render, low quality"; g["q"]["inputs"]["image2"] = ["i2", 0]
        Q.T.run(g, f"{P}/horde_{s}.png", f"horde {s}")
    print("HORDE_DONE", flush=True)
elif args[0] == "pour":                                            # the horde from the open portal: one picture, short text, no end picture (the edited end picture looked like a collage)
    POUR = "Seen from behind, a colossal midnight blue dragon with violet wings and dark horns ringed with gold sits on a round stone tower high above a city with a river and mountains at dusk, and looks at a gigantic round portal in the sky, a black hole full of stars inside a turning ring of clouds and lightning. Deep in the black centre tiny dark shapes appear and grow quickly: a flock of living dragons flies out of the portal, first a few, then dozens, then hundreds, black, dark red and bronze, with heavy wing beats. They stream over the city in a long curve and spread over the whole sky, the far ones as small as birds; {} The blue dragon follows them with his head and slowly opens his wings. The camera stands still. Real film footage, epic scale, natural light."
    ONE = {"wide": "a few pass close to the tower and their shadows run over the roofs.", "pearl": "at their head flies a great white dragon with golden antlers and rose coloured wings, and he comes toward the tower."}
    for s in (111, 112):
        for k in ONE:
            dst = f"{P}/pour_{k}_{s}.mp4"
            if not os.path.exists(dst): Q.T.run(Q.still("sky_b.png", POUR.format(ONE[k]), s, 193), dst, f"pour {k} {s}")
    print("POUR_DONE", flush=True)
elif args[0] == "head":                                            # close shot between landing and portal: a sharp picture of his head first, then the clip from it
    for s, hold in ((121, .75), (122, .9)):
        g = Q.T.edit("p03", s, False, True, hold, 4.0); g["i1"]["inputs"]["image"] = "head_in.jpg"; g["o"]["inputs"]["filename_prefix"] = "qt/hero"
        g["p"]["inputs"]["prompt"] = "Make picture 1 a sharp close up photograph of a real living dragon taken with a long lens: every small scale of the midnight blue face has its own edge, wrinkles and tiny scars, the golden eye is wet and deep with a narrow pupil and a reflection of the evening sky, the horns are rough ribbed bone, and the gold rings around the horns are old hammered metal with scratches and dents. Fine gold veins run through the scales around the eye and down the neck into the golden throat. Warm low evening light from the right. Keep the shape and direction of the head, the firmly closed mouth, the number and shape of the horns, every gold ring on the horns and the bare scaled forehead exactly as they are. Soft evening sky behind."
        g["q"]["inputs"]["prompt"] = "headband, tiara, blurry, soft, painting, open mouth, teeth, cartoon, plastic, 3D render, low quality"
        Q.T.run(g, f"{P}/head_{s}.png", f"head {s}")
    print("HEAD_DONE", flush=True)
elif args[0] == "entrance":                                        # the Pearl King comes out of the portal: his own flying frame, only the background changes
    for s, hold in ((131, 1.0), (132, .9)):
        g = Q.T.edit("p03", s, True, True, hold, 4.0); g["i1"]["inputs"]["image"] = "pearl_fly.jpg"; g["i2"]["inputs"]["image"] = "portal_only.jpg"; g["o"]["inputs"]["filename_prefix"] = "qt/hero"
        g["p"]["inputs"]["prompt"] = "Replace the background of picture 1 with the sky of picture 2: directly behind the white dragon stands the gigantic round portal, a black hole full of stars and violet mist inside a turning ring of torn golden clouds and blue lightning, in a dark stormy evening sky above the roofs of a city far below. He has just flown out of it. The violet and golden light of the portal shines from behind on the edges of his wings, his antlers and his back, and warm evening light falls on his face and chest. Far behind him a few small dark dragons fly out of the portal. Keep the white dragon exactly as he is in picture 1: his pose, size and place, the face with green eyes and closed mouth, the golden antlers, every pearl scale, the wings, legs and tail. One single real photograph, sharp, natural grain."
        g["q"]["inputs"]["prompt"] = "day, blue sky, mountain valley, glowing body, smooth skin, cartoon, plastic, 3D render, cut out, low quality"; g["q"]["inputs"]["image2"] = ["i2", 0]
        Q.T.run(g, f"{P}/entrance_{s}.png", f"entrance {s}")
    print("ENTRANCE_DONE", flush=True)
elif args[0] == "pkclip":                                          # the placed Pearl King gets the light of the portal, then he flies from deep inside the portal toward us
    src = "/workspace/ComfyUI/input"
    g = Q.T.edit("p03", 141, False, True, .5, 4.0); g["i1"]["inputs"]["image"] = "pk_last.png"; g["o"]["inputs"]["filename_prefix"] = "qt/hero"
    g["p"]["inputs"]["prompt"] = "Make picture 1 one single real photograph: the white dragon really flies in front of the portal. The violet and golden light of the portal shines from behind through the thin skin of his wings and along the edges of his body, soft warm evening light falls on his chest and face, and the outline of the body melts naturally into the air. Keep the dragon, his pose, size and place, his closed mouth, the golden antlers, the pearl scales, the portal, the lightning and the city exactly as they are. Sharp, natural grain."
    g["q"]["inputs"]["prompt"] = "sticker, white outline, cut out, painting, cartoon, plastic, 3D render, low quality"
    if not os.path.exists(f"{P}/pk_blend2.png"): Q.T.run(g, f"{P}/pk_blend2.png", "pk blend")
    shutil.copy(f"{P}/pk_blend2.png", f"{src}/pk_blend2.png")
    for s in (151, 152):
        g = Q.length(Q.R.ltx("gear", s, False), 121); g["i0"]["inputs"]["image"] = "pk_first.png"; g["i1"]["inputs"]["image"] = "pk_blend2.png"
        g["p"]["inputs"]["text"] = "High above a city at dusk a gigantic round portal turns in the stormy sky, a black hole full of stars inside a ring of violet mist, golden clouds and blue lightning. A great white dragon with golden antlers, a white mane, pearl scales and rose coloured wings flies out of the deep black centre straight toward the camera. He beats his wide wings with slow, heavy strokes, his body rises and sinks with every beat, his tail swings behind him, and he grows larger until he fills the sky. The light of the portal shines through his wings. The clouds turn, the lightning flickers, sparks and mist stream past him. His mouth stays closed and his green eyes look ahead. The camera stands still. Real film footage, epic scale, natural motion blur."
        g["o"] = n("SaveVideo", video=["cv", 0], filename_prefix="qt/hero", format="mp4", codec="h264")
        Q.T.run(g, f"{P}/pk_entrance_{s}.mp4", f"pk clip {s}")
    print("PK_DONE", flush=True)
elif args[0] == "headclip":                                        # the gold begins to glow: bridge between the landing and the portal
    for s in (161, 162):
        Q.T.run(Q.still("head_first.png", "Close up of the head of a colossal midnight blue dragon with a golden eye and dark horns ringed with old gold, at dusk. He holds still like a king and breathes slowly, his nostrils widen, the skin of his throat moves. He blinks once, slowly, then lifts his eye and his head a little toward the sky. A warm golden light begins to glow in the fine veins around his eye, runs up through the scales and into the gold rings on his horns, one ring after the other, until all of them shine. The sky behind him slowly darkens to a deep stormy blue and the wind rises. His mouth stays closed. The camera moves in very slowly. Real film footage, long lens, natural light.", s, 121), f"{P}/head_glow_{s}.mp4", f"head glow {s}")
    print("GLOW_DONE", flush=True)
elif args[0] == "tail":                                            # the tail breaks the tower: chain of causes (section 15.1), first picture only
    T = "A colossal midnight blue dragon sits on the top of an old round stone tower at sunset, his thick spiked tail wrapped around the wall. The tail tightens around the stones, its muscles bulge under the scales. Cracks run through the mortar and thin dust trickles out of them. Then the tail pulls hard to the side: the top edge of the wall breaks open, heavy stone blocks tip outward, fall one after another and turn in the air, small rubble follows, and only then a pale cloud of dust rolls out from the tower into the low sun. The tail swings free through the dust. The dragon keeps his balance, his claws grip the remaining stones, and he looks ahead calmly with closed mouth. {} Real film footage, natural light, heavy weight."
    for k, s in (("wide", 171), ("near", 171), ("wide", 172), ("near", 172)):
        Q.T.run(Q.still(f"tail_{k}.png", T.format("The camera stands still."), s, 121), f"{P}/tail_{k}_{s}.mp4", f"tail {k} {s}")
    print("TAIL_DONE", flush=True)
elif args[0] == "bare_tower":                                      # the hero tower without the dragon: start of the sunset landing
    g = Q.T.edit("p03", 181, False, True, 1.0, 4.0); g["i1"]["inputs"]["image"] = "tail_wide.png"; g["o"]["inputs"]["filename_prefix"] = "qt/hero"
    g["p"]["inputs"]["prompt"] = "Remove the dragon with its wings, legs and tail from picture 1. The top of the old round stone tower is empty and complete, with its worn battlements, and the wall below shows its pale stones. Behind it only the evening sky, the low sun and the dark mountains. Keep the tower, its size and place, the sky, the sun, the mountains, the light and the framing exactly as they are. Real photograph."
    g["q"]["inputs"]["prompt"] = "dragon, animal, bird, person, flag, low quality"
    Q.T.run(g, f"{P}/bare_tower.png", "bare tower"); print("TOWER_DONE", flush=True)
elif args[0] == "sunset":                                          # the landing on the hero tower: our Emperor in the first and in the last picture
    for s in (191, 192):
        g = Q.length(Q.R.ltx("gear", s, False), 121); g["i0"]["inputs"]["image"] = "sunset_first.png"; g["i1"]["inputs"]["image"] = "tail_wide.png"
        g["p"]["inputs"]["text"] = "An old round stone tower stands against the evening sky with dark mountains far below. A colossal midnight blue dragon with violet wings, a golden throat and dark horns ringed with gold flies toward the tower with slow, heavy wing beats and grows larger. Close above the tower he throws his chest back, spreads his wings wide to brake, and swings his hind legs forward. His claws hit the battlements, his whole weight sinks into his legs, small stones break off and fall, and dust jumps up from the wall. He finds his balance, lowers his body, wraps his thick spiked tail around the tower, opens his wings and lifts his head like a king, with closed mouth. The camera stands still. Real film footage, natural light, heavy weight, natural motion blur."
        g["o"] = n("SaveVideo", video=["cv", 0], filename_prefix="qt/hero", format="mp4", codec="h264")
        Q.T.run(g, f"{P}/sunset_{s}.mp4", f"sunset {s}")
    print("SUNSET_DONE", flush=True)
elif args[0] == "kale":                                            # settle the pasted Emperor into the photo of the fortress; picture 2 shows him large
    for hold in (.5, .65):
        g = Q.T.edit("p03", 91, True, True, hold, 4.0); g["i1"]["inputs"]["image"] = "kale_paste.jpg"; g["i2"]["inputs"]["image"] = "king_look.jpg"; g["o"]["inputs"]["filename_prefix"] = "qt/hero"
        g["p"]["inputs"]["prompt"] = "Picture 1 is a drone photograph of an old stone fortress above a city at sunset with a huge midnight blue dragon on its front tower. Picture 2 shows the same dragon close up. Make the dragon truly stand in the place: his claws grip the stone edge of the tower and press into it, his weight rests on the wall, a soft dark contact shadow lies under his feet and body, his long tail lies over the wall and throws a shadow on the stones, and the low warm evening light of the photo touches the edges of his wings and horns. Keep his size, his pose, his face with the closed mouth, the dark horns with gold rings, the golden chest and the violet wings. Keep the fortress, the towers, the walls, the trees, the houses, the road, the city, the mountains and the camera exactly as they are. One single real photograph, sharp, natural grain."
        g["q"]["inputs"]["prompt"] = "pasted cut-out, floating, glowing outline, toy, statue, cartoon, plastic, 3D render, oversaturated, low quality"; g["p"]["inputs"].setdefault("image2", ["i2", 0]); g["q"]["inputs"]["image2"] = ["i2", 0]
        Q.T.run(g, f"{P}/kale_king_{int(hold * 100)}.png", f"kale {int(hold * 100)}")
    print("KALE_DONE", flush=True)
elif args[0] == "crop":                                              # crop PICTURE x y w h : repair an enlarged part and lay it back with a soft edge
    from PIL import Image, ImageFilter
    x, y, w, h = map(int, args[2:6]); im = Image.open(f"{P}/{args[1]}.png").convert("RGB"); im.crop((x, y, x + w, y + h)).resize((1280, 704), Image.LANCZOS).save(f"{Q.IN}/crop.png")
    for hold in (.8, .9):
        for k in CROWN:
            name = f"{args[1]}_{k}{int(hold * 100)}"; g = Q.T.edit("p03", 71, False, True, hold, 5.0); g["i1"]["inputs"]["image"] = "crop.png"; g["p"]["inputs"]["prompt"] = CROWN[k]; g["q"]["inputs"]["prompt"] = "headband, tiara, diadem, metal band across the forehead, jewellery on the forehead, hanging chains, pendants, fin, sail, crest, teeth, open mouth, grin, cartoon, plastic, 3D render, low quality"; g["o"]["inputs"]["filename_prefix"] = "qt/hero"
            Q.T.run(g, f"{P}/{name}_part.png", f"crown {k} {int(hold * 100)}")
            if os.path.exists(f"{P}/{name}_part.png"):
                part = Image.open(f"{P}/{name}_part.png").convert("RGB").resize((w, h), Image.LANCZOS); m = Image.new("L", (w, h), 0); m.paste(255, (24, 0 if y == 0 else 24, w - 24, h - 24)); m = m.filter(ImageFilter.GaussianBlur(9)); out = im.copy(); out.paste(part, (x, y), m); out.save(f"{P}/{name}.png")
    print("CROP_DONE", flush=True)
elif args[0] == "fix":
    import shutil
    shutil.copy(f"{P}/{args[2]}.png", f"{Q.IN}/fix_{args[2]}.png")
    for s in (61, 62):
        g = hero("same", s); g["i1"]["inputs"]["image"] = f"fix_{args[2]}.png"; g["p"]["inputs"]["prompt"] = FIX[args[1]]; Q.T.run(g, f"{P}/{args[2]}_{args[1]}_{s}.png", f"fix {args[1]} {s}")
    print("FIX_DONE", flush=True)
elif args[0] == "pearlhero":
    import shutil
    shutil.copy(f"{P}/pearl_41.png", f"{Q.IN}/hero_pearl.png")
    for s in (51, 52):
        for k in PEARL:
            dst = f"{P}/hero_{k}_{s}.png"
            if not os.path.exists(dst): Q.T.run(pearl(k, s), dst, f"hero {k} {s}")
    print("HERO_DONE", flush=True)
elif args[0] == "hero":
    import shutil
    shutil.copy(f"{P}/emperor_41.png", f"{Q.IN}/hero_emperor.png")
    for s in (51, 52):
        for k in ("whole", "fresh", "same"):
            dst = f"{P}/hero_{k}_{s}.png"
            if not os.path.exists(dst): Q.T.run(hero(k, s), dst, f"hero {k} {s}")
    print("HERO_DONE", flush=True)
elif args[0] == "plan":
    for k in KING: print(k, len(picture(k, 1)["p"]["inputs"]["text"].split()), "words")
    for k in PEARL: print("pearl", k, len(pearl(k, 1)["p"]["inputs"]["prompt"].split()), "words")
    for k in ("whole", "fresh", "same"): g = hero(k, 1)["p"]["inputs"]; print("hero", k, len((g.get("text") or g["prompt"]).split()), "words")
else:
    os.makedirs(P, exist_ok=True)
    for s in (41, 42):
        for k in KING:
            dst = f"{P}/{k}_{s}.png"
            if (len(args) < 2 or args[1] == k) and not os.path.exists(dst): Q.T.run(picture(k, s), dst, f"{k} {s}")
    print("DESIGN_DONE", flush=True)
