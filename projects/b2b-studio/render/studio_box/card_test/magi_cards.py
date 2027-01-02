#!/usr/bin/env python3
"""Six New Year greeting cards on the MAGI-2 preview (Apache 2.0): one 10 s take each, 512x896, played forwards from ONE start picture. NOT RUN YET (written 2 Jan 2027).
Everything that must be exact (numbers, main figure) is already in the start picture; the greeting is lettered in the edit. PROMPTS.md has the picture prompts.
On the box, in /workspace beside magi.py: magi_cards.py sun leap dragon train space whale | `magi_cards.py graph` prints the graphs without a box."""
import json, os, shutil, sys, time
import magi
from magi import W, run, graph
STILL = "The camera stands completely still on a tripod; the framing of the first frame stays."
def cap(core, feel, look, keep, bank, first, beats, words, need):
    return json.dumps({"global_caption": {"core_caption": "Starting from the first frame, " + core, "format_and_structure": "10-second live-action shot, one continuous take, chronological.", "narrative_and_emotional_design": feel,
        "visual_design": "Realistic live-action cinematography at 25 frames per second, " + look, "audio_design": "Quiet room tone only.", "continuity_requirements": keep + ["One continuous take with constant light and colour."]},
      "reference_bank": [{"id": i, "appearance_or_design": a} for i, a in bank] + [{"id": "first_frame", "appearance_or_design": first}],
      "shot_timeline": [{"time": t, "action_and_physics": a, "background_motion": b, "camera": c} for t, a, b, c in beats],
      "audio_event_timeline": [], "visible_text": words, "generation_requirements": ["The action is in motion from the first second and fills the whole take.", *need]}, ensure_ascii=False)
PUSH = "The camera glides very slowly forward, level, everything important stays in frame."
Y = '"2027"'
SHOTS = {
 "sun": ("card_sun.jpg", 2901, cap(
    "a man in a long brown coat hauls a thick rope over his shoulder, step by heavy step towards the camera, and with every pull the enormous sun tied to the other end rises higher behind the giant dark numbers 2027 until it is full day.",
    "One person drags the morning up by hand, as a present for a friend.",
    "deep blue night turning to golden sunrise, long shadows running towards the camera over the snow, real wool and rope fibres, natural motion blur, deep focus.",
    [f"The four giant numbers {Y} stand still on the hill and keep their exact shape and place.", "One man, one rope, one sun. The rope stays over his right shoulder and runs back over the hill to the sun.", "He faces the camera and walks towards it through the whole take."],
    [("man", "a strong man in his forties, red knitted cap, short beard, long brown wool coat, heavy boots, thick rope over the right shoulder held with both hands"), ("numbers", f"four dark stone numbers {Y}, as tall as towers, standing in a row on the hill"), ("sun", "an enormous glowing orange sun disc, wider than the numbers, tied to the rope")],
    f"The man at the start of the pull in blue night snow, the dark numbers {Y} on the hill behind him, the rope tight over the hill, a first orange glow behind it.",
    [("0.0-2.5", "He leans his whole weight forward and pulls; the rope tightens and trembles; his boot sinks into the snow and pushes off. The edge of the sun appears behind the base of the numbers.", "Loose snow blows low across the ground to the right.", PUSH),
     ("2.5-5.0", "Step, pull, step, pull, always towards the camera. Each pull lifts the sun by a clear jump. Orange light floods the snow and his shadow stretches towards us.", "The sky turns from blue to orange, the stars fade.", PUSH),
     ("5.0-7.5", "Two more strong pulls. The sun stands half above the numbers, its light shines through the openings of the numbers.", "Golden snow dust drifts through the light.", PUSH),
     ("7.5-10.0", "He stops, straightens his back, breathes out and smiles at the camera with closed lips, the rope still over his shoulder. The whole sun hangs high above the numbers.", "His coat hem moves in the wind.", STILL)],
    [f"{Y} as four dark stone numbers from 0 s to the end"], ["Real weight: the body leans, the boots dig in, the rope is tight.", "The sun moves only when he pulls."])),
 "leap": ("card_leap.jpg", 2902, cap(
    "a rider in red gallops a black horse off the cliff carved 2026, which collapses behind them, flies across the gap in front of the full moon and lands on the cliff carved 2027.",
    "Leave the old year at the last moment and land safely in the new one.",
    "side view, silver-blue moonlight turning to warm dawn after the landing, real horse muscles, dust and broken rock, natural motion blur, deep focus.",
    ["The side view stays: the horse always moves from left to right.", "One horse with four legs, one rider in red who stays in the saddle.", f"The right cliff keeps its carved numbers {Y}, whole and standing, through the whole take."],
    [("rider", "a rider in a deep red coat and dark cap with a short red cape on a strong black horse"), ("old_cliff", 'a tall stone pillar on the left, carved "2026"'), ("new_cliff", f"a tall stone pillar on the right, carved {Y}")],
    f'Two stone pillars with a gap between them, "2026" on the left and {Y} on the right, a huge full moon behind the gap, horse and rider on the left pillar facing right.',
    [("0.0-2.0", "The horse springs into a gallop to the right, hooves throwing up snow, the rider bends low over its neck. Cracks run down the left pillar.", "Small stones break off the left pillar and fall.", STILL),
     ("2.0-4.5", "The horse pushes off with both hind legs and flies in one high arc across the gap, front legs tucked, then reaching forward. At the same time the whole left pillar breaks into blocks and falls straight down.", "Dust rises from below, the cape streams out behind.", STILL),
     ("4.5-7.0", "The front hooves land on the right pillar, then the hind hooves; the horse takes the weight, runs out two short steps and stops. The carved numbers on this pillar begin to glow gold.", "The last dust sinks, the sky warms to dawn.", STILL),
     ("7.0-10.0", "The horse stands and shakes its mane. The rider sits up and raises one arm high in greeting.", "The sky glows orange, the moon turns golden.", STILL)],
    ['"2026" on the left pillar until it breaks at about 3 s', f"{Y} on the right pillar from 0 s to the end"], ["One single jump.", "Natural horse joints; the legs keep their length.", "The blocks fall with real weight, downwards."])),
 "dragon": ("card_dragon.jpg", 2903, cap(
    "a blue dragon breathes one long stream of fire at a wall of ice, the ice melts away and sets free the giant bronze numbers 2027 that were frozen inside, and the numbers glow.",
    "Somebody has thawed the new year out for you.",
    "cold blue ice cave light against strong orange fire, real melting ice with running water and steam, wet scales, glowing metal, deep focus.",
    ["The dragon stays in the lower left part of the picture and keeps its head, horns, wings, colours and size.", f"The bronze numbers {Y}, 20 above 27, keep their exact shape and place behind the ice and after it.", "Two wings, four legs, one tail, one head."],
    [("dragon", "a large dragon with midnight blue scales, golden belly plates, violet wing skin and slim golden horns, seen from behind and the side, facing the ice"), ("numbers", "four huge bronze numbers, 20 in the upper row and 27 below"), ("ice_wall", "a wall of clear blue ice as high as a building, with icicles at the top")],
    "The dragon low on the left in front of the ice wall, the bronze numbers 20 above 27 visible as dark shapes inside the clear ice.",
    [("0.0-1.5", "The dragon lifts its head, its chest swells with a deep breath and a glow rises in its throat.", "Cold mist creeps over the snow.", STILL),
     ("1.5-4.5", "It opens its jaws and sends one long, steady stream of fire up at the ice. The ice glows, cracks, and a wide hole opens from the middle outwards. Water runs down.", "Steam rises, pieces of ice slide down and break on the ground.", STILL),
     ("4.5-7.0", f"The fire sweeps slowly across. The remaining ice falls away and the bronze numbers {Y} stand free, heating up to a bright orange glow.", "Water drips from the numbers, sparks drift up.", STILL),
     ("7.0-10.0", "The fire ends. The dragon closes its jaws, lowers its wings and looks up at the glowing numbers, a thin curl of smoke at its nose.", "Steam thins out, light snow falls.", STILL)],
    [f"{Y}, 20 above 27, dark inside the ice at 0 s, glowing and clear from 5 s to the end"], ["One single stream of fire.", "The ice melts because the fire touches it."])),
 "train": ("card_train.jpg", 2904, cap(
    "a red and black steam locomotive with the number 2027 on its front races towards the camera at night, smashes through a bank of snow lying on the track in one huge burst and brakes to a stop close in front of us.",
    "Whatever lies on the track, your year arrives.",
    "moonlit winter night, warm headlight beam in the snow dust, black steel and brass with real reflections, heavy snow spray, natural motion blur, deep focus.",
    [f"The locomotive carries one red plate with the golden number {Y} on its round front, exact and readable whenever it is visible.", "One straight track in the middle of the picture, one locomotive coming straight at us.", "The snow walls and the fir trees stay in place."],
    [("locomotive", f"an old black steam locomotive with a round brass-edged front, one bright headlight above a red plate with the golden number {Y}, red buffer beam, red snow plough"), ("snow_bank", "a chest-high bank of packed snow lying across the track in the middle distance")],
    "Low view along the rails in a snow cutting between fir trees, the snow bank across the track, the headlight of the locomotive shining behind it.",
    [("0.0-3.0", "The locomotive comes straight at us at high speed, its headlight grows, white steam streams back from the chimney.", "The rails gleam, light snow shakes off the trees.", STILL),
     ("3.0-4.5", "It hits the snow bank at full speed. The bank bursts open in one huge cloud, lumps of snow fly up and to both sides, and the locomotive comes out through the middle.", "Snow dust fills the whole cutting and glows in the headlight.", STILL),
     ("4.5-7.5", f"It brakes hard, sparks at the wheels, slows evenly and stops about ten metres in front of us. The plate {Y} fills half of the picture width.", "The snow dust sinks and clears.", STILL),
     ("7.5-10.0", "It stands still and lets out two soft puffs of steam at the sides. Snow slides off the plough.", "Steam rises straight up from the chimney, small flakes fall.", STILL)],
    [f"{Y} on the red plate, clear from 5 s to the end"], ["One single impact.", "The train keeps its full size and weight; it slows down before it stops."])),
 "space": ("card_space.jpg", 2905, cap(
    "an astronaut floating above the Earth pushes the 6 out of the giant metal numbers 2026, brings in a golden 7, sets it into the empty place, and the finished 2027 lights up as the sun rises over the Earth.",
    "Someone went all the way up there to change the year by hand for you.",
    "real orbital photography look, hard sunlight and deep black, brushed metal numbers, white space suit with fine fabric detail, blue Earth below, deep focus.",
    ["The three numbers 2, 0 and lower 2 stay exactly in place through the whole take.", "One astronaut in a white suit with red arm bands.", "One grey 6 and one golden 7; after the change the 7 stands exactly where the 6 was."],
    [("astronaut", "an astronaut in a white space suit with a gold visor, back pack and red arm bands"), ("numbers", "giant grey metal numbers, 20 in the upper row and 26 below, floating upright"), ("seven", "a single golden metal number 7 of the same size, floating at the lower right")],
    "The numbers 20 above 26 over the curved Earth, the astronaut at the 6, the golden 7 floating at the lower right.",
    [("0.0-2.5", "The astronaut sets both hands against the 6 and pushes. The 6 comes loose, tips and drifts slowly away backwards towards the Earth.", "The Earth turns very slowly, city lights glimmer.", STILL),
     ("2.5-5.0", "The astronaut turns to the right, takes the golden 7 with both hands and steadies it upright.", "The 6 grows small in the distance.", STILL),
     ("5.0-7.5", "The astronaut guides the 7 into the empty place at the lower right. It stops there, straight and level, and all four numbers begin to glow gold.", "A bright line of sunrise appears on the edge of the Earth.", STILL),
     ("7.5-10.0", "The astronaut drifts up in front of the opening of the 0, turns to the camera and waves with one hand.", "The sun rises behind the numbers.", STILL)],
    ['"2026", 20 above 26, until 2 s', f"{Y}, 20 above 27, from 7 s to the end"], ["Slow weightless movement, every push has a small push back.", "The numbers are solid metal and keep their shape."])),
 "whale": ("card_whale.jpg", 2906, cap(
    "a humpback whale bursts out of the dark winter sea behind the giant ice numbers 2027, rises with its whole body above them, turns in the air and falls back with an enormous splash, and the sun comes up through the falling water.",
    "May the year be this big.",
    "blue winter dusk turning to golden sunrise, clear carved ice with light inside, real water weight and spray, wet whale skin, natural motion blur, deep focus.",
    [f"The four ice numbers {Y} stand in one row on their ice floe in front and keep their exact shape and place.", "The whale stays behind the numbers.", "One whale, two long white fins, one tail."],
    [("whale", "an adult humpback whale, dark grey back, white grooved throat, two very long white fins, as long as a bus"), ("numbers", f"four carved ice numbers {Y}, each about four metres high, on a flat ice floe")],
    f"The ice numbers {Y} in the lower half on a floe in a calm dark sea, wide empty evening sky above, a swirl in the water behind them.",
    [("0.0-1.5", "The water behind the numbers bulges up and the whale's head breaks the surface, straight up.", "Small floes rock on the first waves.", STILL),
     ("1.5-4.5", "The whale rises high above the numbers with two thirds of its body in the air, water streaming off it. It spreads its long fins, turns its white belly to us and tips to the right.", "Water runs from the fins in long curtains.", STILL),
     ("4.5-7.0", "It falls onto its back behind the numbers. An enormous splash shoots up higher than the numbers and hangs in the air.", "Waves roll out, the floe with the numbers rocks gently.", STILL),
     ("7.0-10.0", "The spray sinks like golden rain in front of the rising sun and the numbers begin to glow from inside. The tail of the whale lifts once out of the water in the distance and slides under.", "The sea calms, the sky turns gold.", STILL)],
    [f"{Y} as four ice numbers from 0 s to the end"], ["One single jump.", "Huge weight: the whale rises slowly at the top and falls hard."]))}
magi.SHOTS.update(SHOTS)
def card(name):
    g = graph(name, False)
    for k in ("2", "4"): g[k]["inputs"].update(width=512, height=896)   # upright
    return g
if __name__ == "__main__":
    names = sys.argv[1:]
    if names == ["graph"]: print(json.dumps({n: card(n) for n in SHOTS}, ensure_ascii=False)); sys.exit()
    assert names and all(n in SHOTS for n in names), "give shot names: " + " ".join(SHOTS)
    for n in names:
        p = f"{W}/ComfyUI/input/{SHOTS[n][0]}"; assert os.path.exists(p), "no start picture " + p
    for n in names:
        t = time.time(); h = run("127.0.0.1:8188", card(n))
        f = [x for o in h["outputs"].values() for v in o.values() if isinstance(v, list) for x in v if isinstance(x, dict) and str(x.get("filename", "")).endswith(".mp4")]
        if h["status"]["status_str"] == "success" and f: shutil.copy(f"{W}/ComfyUI/output/{f[0]['subfolder']}/{f[0]['filename']}", f"{W}/clips/card_{n}.mp4"); print(f"OK clips/card_{n}.mp4 {int(time.time() - t)} s", flush=True)
        else: print(f"FAIL {n}", str([m[1].get("exception_message") for m in h["status"]["messages"] if m[0] == "execution_error"])[:400], flush=True)
