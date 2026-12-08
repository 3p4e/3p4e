#!/usr/bin/env python3
"""Materialise batch v2 — ghost fix + per-item magic style variety.

DEFECT (director, 2026-11-19): a white 'Casper ghost' appears alongside the
wand. Root cause: the prompt described 'its own two small white cartoon gloves'
as a separate-sounding entity, so K6 rendered a detached white cartoon figure.

FIX 1 — GHOST GUARD: the only character is the single wand. Explicit negatives:
no ghost, no second character, no floating white figure, no separate mascot.
Gloves described as tiny and fused to the wand's sides.

FIX 2 — MAGIC STYLE VARIETY (director request): the opening magic animation
must differ per item. 10 distinct summon styles are assigned across the 35
items so no two adjacent items summon the same way.
"""
import json
from pathlib import Path

PROJ = Path("/a0/usr/projects/vast")
SRC = PROJ / "tools/vast/jobfiles/abra_k6_jobs_v3.json"
OUT = PROJ / "tools/vast/jobfiles/abra_k6_materialise_v2.json"

SUMMON = {
    "Ember Stamp": "the bottom bun condenses first, then the patty slams down, melted cheese pours over it, lettuce and tomato drop into place, and the top bun settles on last as embers race across the bread",
    "Gold Cascade": "the bottom bun condenses, then a molten river of gold cheese cascades down in overlapping sheets folding itself over the patty, and the top bun settles last",
    "Signature Ignition": "the bun halves spin together, the patty ignites with a signature sauce flare, cheese melts in a fast wave, and the top bun lands with a spark",
    "Yolk Sunburst": "the bun condenses, then a bright egg yolk bursts open like a sun and floods over the patty, cheese folds down, and the top bun settles last",
    "Feather Fry": "the bun condenses, a crispy golden chicken fillet drops in with a feather of steam, lettuce and sauce splash into place, and the top bun lands last",
    "Ember & Feather": "the bun condenses, a crispy chicken fillet drops in trailing ember feathers, melted cheese pours over it, and the top bun settles with a shimmer",
    "Pull-Apart Shred": "the bun condenses, then bright strands of pulled beef spiral down into fluffy shreds, sauce glazes over, and the top bun folds on last",
    "Press of the Palm": "the bun condenses, a palm of light presses down and smashes the patty flat with a sizzle, cheese melts outward, and the top bun crowns it",
    "Alchemist Seal": "two slices of bread rise, ham and melted cheese fly in between, and a glowing alchemist sigil seals the sandwich shut",
    "Smoke Ring Press": "bread rises, sliced pork neck and cheese stack in, and a smoke ring presses the sandwich together",
    "Spice Spark": "bread rises, rings of kulen sausage and cheese assemble, and a cloud of spice sparks settles over them",
    "Hearth Fold": "bread rises, pork ham and cheese fold in like a hearth blanket, and the sandwich closes with a warm glow",
    "Rune Skewer": "a rune-etched skewer appears upright, the soft bun and sausage thread onto it, mustard zigzags down, and the skewer settles on the plate",
    "Golden Crust Lace": "a golden spiral of corn crust laces upward around the sausage stick and crisps into a corndog",
    "Grid Brand": "bread rises and the grill bars brand glowing lines onto it as ham and cheese assemble inside",
    "Toast Levitation": "two slices of toast levitate apart, the filling floats between them, and they press together with melted cheese",
    "Curing Glow": "rings of kulen glow with a curing light as they assemble, cheese melts on, and the sandwich closes",
    "Butter Gleam": "bread rises, pork ham and cheese assemble, and a gleam of melting butter sweeps across the top",
    "Spiral Bind": "bright strands of pulled beef spiral down into a bound stack, sauce glazes over in rings",
    "Feather Spiral": "bright strands of pulled chicken spiral down in a feathering column onto the plate",
    "Skewer Flame Lick": "a skewer rises, pieces of chicken liver thread on and a lick of flame sears it from end to end",
    "Coal Breath": "a row of kebabche rolls leaps onto the plate and a breath of glowing coal dust toasts them",
    "Chocolate Lattice": "the waffle grid condenses, nutella weaves a chocolate lattice over it, and banana slices drop into the squares",
    "Jewel Drops": "the waffle grid forms, then bright jewel-drops of jam rain into every square and glaze over",
    "Pistachio Dust Storm": "the waffle grid forms, a storm of ground pistachio dust sweeps over it, and cream fills the centre",
    "Signature Snow": "the waffle grid forms and a flurry of powdered-sugar snow settles over it in a signature swirl",
    "Cinnamon Sigil": "a bowl condenses, creamy rice pudding pours in, and a cinnamon sigil draws itself on top",
    "Dough Rise": "a round of dough swells and rises upward out of the heat, browning into lepche bread",
    "Arc Cut": "a potato gives a flash and an arc of light slices it into a small pile of fries",
    "Arc Storm": "a storm of golden arcs rains down and stacks into a large pile of fries",
    "Crisp Snap": "a wave of chips fans out and a crisp snap sends seasoning dust across the pile",
    "Dark Brew Conjure": "a glass condenses, dark coffee pours itself in from a ribbon of light, and crema swirls on top",
    "Frost Vortex": "a tall glass condenses, a vortex of frost spins up inside it, and iced frappe fills it to the top",
    "Cream Cyclone": "a tall glass condenses, a cyclone of cream whips up inside it and curls into a milkshake dome",
    "Citrus Bloom": "a glass condenses, orange slices bloom outward, and fresh juice pours in with a citrus flash",
}

# 10 distinct magic-opening styles; assigned per item so neighbours differ.
def magic_opening(i, night):
    styles = [
        "a ring of glowing runes spins open above the empty plate and projects a column of light down onto it",
        "a burst of sparks showers from the crystal and spirals down onto the empty plate in a tightening coil",
        "a small portal of rotating light-rings opens flat above the empty plate and pours radiance onto it",
        "a ribbon of light unspools from the crystal tip and weaves itself into a glowing cradle over the empty plate",
        "a constellation of bright points connects itself into a sigil hovering over the empty plate and ignites",
        "a coil of luminous mist rises from the empty plate and twists into a tight spinning spire of light",
        "the crystal tip splits the light into a fan of beams that sweep across the empty plate and ignite it",
        "orbiting shards of light circle the empty plate faster and faster until they blur into a single bright disc",
        "a ring of elemental flame writes a burning sigil in the air above the empty plate, then collapses into it",
        "a levitation beam lifts a cloud of golden motes above the empty plate and rains them down in a spiral",
    ]
    return styles[i % 10]


def prompt(name, effect, variant, i):
    seq = SUMMON.get(effect, "the dish materialises out of the light in a fast layered sequence")
    opening = magic_opening(i, variant)
    if variant == "night":
        light = "cool neon rim light, magenta sparks, violet vapour, electric hum"
        audio = "a rising magical shimmer then a soft glass chime and a low electric hum"
    else:
        light = "warm practical lighting, ember rim light"
        audio = "a rising magical shimmer then a soft glass chime and a faint sizzle"
    return (
        "Continuation from the start frame. The plate is EMPTY at the start. "
        "The living magic wand is the ONLY character in the frame: a single glossy black wand with gold rune bands, "
        "a clever face with monocle near its top, and two tiny white gloves fused to its sides as small parts of the wand itself. "
        "The wand floats at the left and casts its spell: "
        f"{opening}. "
        f"Then the {name} materialises out of the light in a fast sequence: {seq}. "
        "The wand guides the assembly, bobbing and leaning toward the dish on every layer, its crystal pulsing with each piece that appears. "
        "The camera is locked off on a tripod and does not move at all, framing the wand on the left and the plate on the right, both fully in shot. "
        "The wand moves entirely on its own magic, floating unsupported. "
        "No human hand, no arm, no fingers, no wrist, no sleeve, no person and no silhouette of a person ever appears in frame; "
        "the wand is never held or gripped by anyone. "
        "There is no second character, no ghost, no white floating figure, no separate mascot, no blob and no extra creature anywhere in frame; "
        "the wand's gloves are tiny fixed parts of the wand and never appear as a separate figure. "
        f"At the last frame the {name} is fully assembled and gently steaming on the plate, "
        "and the wand is still hovering upright at the left, off the plate, never cropped by the frame edge, its face, monocle and crystal tip fully visible. "
        f"Audio: {audio}, no music, no speech. Magical realism, {light}, shallow depth of field, soft film grain."
    )


def main():
    jobs = json.load(open(SRC))
    out = []
    for j in jobs:
        n = int(j["n"])
        variant = j["variant"]
        i = n if variant == "day" else n - 35
        out.append({
            "n": n,
            "variant": variant,
            "name": j["name"],
            "effect": j["effect"] + " SUMMON",
            "kf": f"/workspace/k6_keyframes_empty/k6kf_empty_{variant}_{n:02d}.png",
            "prompt": prompt(j["name"], j["effect"], variant, i),
            "seed": j["seed"],
            "frames": 97,
        })
    OUT.write_text(json.dumps(out, ensure_ascii=False, indent=1))
    lens = [len(j["prompt"]) for j in out]
    print(f"wrote {len(out)} jobs -> {OUT}; prompt chars {min(lens)}-{max(lens)}")
    ghost = sum(1 for j in out if "no ghost" in j["prompt"].lower())
    print(f"ghost-guard present in {ghost}/70")
    styles = set()
    for j in out[:35]:
        for s in ["ring of glowing runes","burst of sparks","portal of rotating","ribbon of light","constellation of bright","coil of luminous mist","fan of beams","orbiting shards","elemental flame","levitation beam"]:
            if s in j["prompt"]:
                styles.add(s)
    print(f"distinct magic styles across day set: {len(styles)}")


if __name__ == "__main__":
    main()