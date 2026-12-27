#!/usr/bin/env python3
"""Dragon king from a blank page: text to picture with Qwen-Image-2512 (Apache 2.0), no 3D model and no earlier picture as input. Five designs that differ in kind, two tries each.
  design.py plan | design.py go [name]   -> qt/hero/NAME_SEED.png"""
import importlib.util as U, os, sys
args = sys.argv[1:]; sys.argv = [sys.argv[0], "plan"]
_s = U.spec_from_file_location("queue_run", os.path.join(os.path.dirname(os.path.abspath(__file__)), "run.py")); Q = U.module_from_spec(_s); _s.loader.exec_module(Q)
n, P = Q.n, f"{Q.G}/hero"; _get = Q.R.get
def first(path, body=None, *a): return _get(path, body | {"front": True}, *a) if path == "/prompt" else (_get(path, body, *a) if body is not None else _get(path, *a))
Q.R.get = first                                                    # the owner waits for these: ahead of the other tests
BODY = "It has four powerful legs with gripping clawed feet and one pair of huge wings that grow from massive shoulder muscles; the whole animal is inside the picture. "
SHOT = "It stands on the broken top of a round tower of pale old stone at first light, a wide valley city and dark mountains far below in blue haze. Low golden sun from the side. Real wildlife photograph of a living animal, long lens, natural colours, sharp on the eyes, every hair and scale clear."
KING = {
 "moth": "The ancient king of all dragons, a majestic giant with the wings of a giant peacock moth. The enormous rounded wings are spread wide: velvet bands of ash brown, plum and cream, and on each wing one great eye mark, black with a ring of glowing turquoise and gold. Thick silver-brown fur covers his chest and neck like a royal mantle; below it smooth dark bronze scales. The head is long and noble like a wolfhound with a dragon's jaws, deep amber eyes, and two broad feathered antennae sweep back from the brow. Between them slender golden horns grow together into a natural crown. ",
 "moth2": "The ancient king of all dragons, a majestic giant seen from the front left side, his long neck arched and his head turned toward the light, mouth closed, calm and stern. The skin of his enormous wings is patterned like the wings of a great night moth: dark smoky brown and deep plum melting softly into each other, fine powdery scales, branching veins running through the pattern, and in the middle of each wing one large round eye mark that grows in the skin, black in the centre with a thin turquoise ring that glows faintly. A thick mantle of silver-brown fur covers neck, chest and shoulders; below it dark bronze scales. The head is long and noble with strong jaws, deep amber eyes under a heavy brow. From the brow seven curved golden horns grow out of the bone side by side and rise together as a natural crown, the tallest in the middle. Two long fern-shaped moth antennae, thin and bronze coloured, sweep back behind the horns. ",
 "pearl": "The ancient king of all dragons, a long graceful giant with the calm strength of a stag. His scales are mother of pearl: white and silver with green, rose and blue light sliding over them as he turns. Great antlers of living gold branch from his brow and close above his head into a crown, with small drops of dew on every point. A pale mane runs from the back of the skull down the arched neck. The wings are vast and thin like wet silk, and the sun shows every vein in them. His eyes are pale green and wise. ",
 "vulture": "The ancient king of all dragons, an immense feathered dragon built like a bearded vulture and a lion. Long slate black flight feathers with bright shafts, a thick mane of rust red and cream feathers around neck and chest, golden scales on the legs and the hard edges of the face. A strong hooked muzzle with teeth, fierce golden eyes inside a red ring, a black mask. High stiff golden quills rise from the back of his head in a full circle like a crown. The wings are half raised, each feather apart at the tips. ",
 "crystal": "The ancient king of all dragons, a massive dragon as old as the mountain. His hide is black volcanic stone and hard plates, cracked along the joints, and deep red light glows in the cracks with each breath. A crown of long clear ruby red crystals grows out of the bone of his skull, uneven and sharp, lit from inside by the sun. A broad heavy head with a scarred jaw, small burning orange eyes. The wings are dark smoky skin over thick bones, torn at the edges, and red light shines through them. ",
 "emperor": "The ancient king of all dragons, a colossal classic dragon with a huge muscular body. Deep midnight blue scales edged with worn gold, broad golden plates on throat and belly, a long heavy skull with strong jaws, high brow ridges and burning golden eyes. Eight dark horns sweep back from his head, bound together by a crown of old hammered gold with raw turquoise stones that sits deep between them. Great wings of dark violet skin are raised high, the sun glowing through them. "}


def picture(k, seed):
    return {"m": n("UNETLoader", unet_name="qwen_image_2512_fp8_e4m3fn.safetensors", weight_dtype="default"), "sh": n("ModelSamplingAuraFlow", model=["m", 0], shift=3.1), "c": n("CLIPLoader", clip_name="qwen_2.5_vl_7b_fp8_scaled.safetensors", type="qwen_image"), "v": n("VAELoader", vae_name="qwen_image_vae.safetensors"),
            "p": n("CLIPTextEncode", text=KING[k] + BODY + SHOT, clip=["c", 0]), "q": n("CLIPTextEncode", text="cartoon, toy, plastic, 3D render, painting, extra legs, extra wings, extra heads, deformed anatomy, text, watermark", clip=["c", 0]), "e": n("EmptySD3LatentImage", width=1664, height=928, batch_size=1),
            "s": n("KSampler", model=["sh", 0], positive=["p", 0], negative=["q", 0], latent_image=["e", 0], seed=seed, steps=40, cfg=4.0, sampler_name="euler", scheduler="simple", denoise=1.0), "d": n("VAEDecode", samples=["s", 0], vae=["v", 0]), "o": n("SaveImage", images=["d", 0], filename_prefix="qt/hero")}


if args[0] == "plan":
    for k in KING: print(k, len(picture(k, 1)["p"]["inputs"]["text"].split()), "words")
else:
    os.makedirs(P, exist_ok=True)
    for s in (41, 42):
        for k in KING:
            dst = f"{P}/{k}_{s}.png"
            if (len(args) < 2 or args[1] == k) and not os.path.exists(dst): Q.T.run(picture(k, s), dst, f"{k} {s}")
    print("DESIGN_DONE", flush=True)
