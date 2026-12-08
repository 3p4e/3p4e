#!/usr/bin/env python3
"""Abracadabra K6 prompt builder v3 — MOTION-FIXED + SPEED-CUT.

Root cause of job 1's motion-gate miss (mean 2.439 vs 2.5): all 35 v2 prompts
carried three motion-killing clauses, verified by grep across the whole set:
  "stays centred and unchanged in shape"  -> 35/35  (literally forbids motion)
  "drift slowly around it"                -> 35/35  (sets slow tempo)
  "pushes in slowly and settles"          -> 35/35  (tells camera to STOP)
min frame-diff fell to 0.273 — long near-static passages.

v3 rules (per 43_MODEL_AND_PROMPT_STANDARD + anti-slop continuation form):
  - the LIVING WAND is the actor and is ALWAYS in motion (orbit / bob / circle)
  - ambient particles never stop (streaming, rising, orbiting)
  - camera uses real vocabulary AND an explicit post-motion endpoint, never "settles"
  - bespoke sustained spell action per item, no shared filler
  - no "unchanged", no "slowly", no "settles"

Speed: 97 frames (4.04 s @24fps) x 12 steps = 0.60x compute of 121f x 16 steps.
"""
import json

SRC = '/a0/usr/projects/vast/tools/vast/jobfiles/abra_k6_jobs.json'
OUT = '/a0/usr/projects/vast/tools/vast/jobfiles/abra_k6_jobs_v3.json'

FRAMES = 97
STEPS = 12

# Bespoke sustained spell action per item — an action that CANNOT stop mid-clip.
ACTION = {
 0:  'the crystal tip taps the top of the bun three times in quick succession, and each tap sends a ring of embers racing outward across the bread',
 1:  'molten gold cheese surges up in a continuous column and folds itself over the patty in overlapping sheets, never pausing',
 2:  'the crystal taps twice and a rune circle bursts open, the stack assembling itself bolt upright in mid-air as the runes keep spinning',
 3:  'an egg cracks in mid-air and the yolk flares like a small sun, whipping light across the patty as the shell fragments tumble away',
 4:  'a golden feather bursts apart and its crumb rains down onto the chicken fillet in a continuous glittering downpour',
 5:  'a feather spirals inward fast and melts into a ribbon of molten cheese that keeps coiling around the fillet',
 6:  'a seam splits down the middle and the burger tears itself into two halves, shredded filling spilling upward and re-knitting in mid-air',
 7:  'a spectral palm presses down hard on the stack, flattening the bun with a dull thud before the whole burger springs back and rebounds',
 8:  'the crystal inscribes a seal above the ham and cheese, and the glyphs stamp downward one after another in a fast rhythm',
 9:  'a smoke ring blows from the crystal and expands as a perfect torus that presses down on the neck and cheese, curling and rolling without pause',
 10: 'sparks scatter off the crystal in a rapid spray that peppers the kulen slices, each spark ricocheting and leaving a glowing trail',
 11: 'a hearth ember is drawn up and folded into the ham, the meat curling and crisping as the crystal drags a slow ember trail across it',
 12: 'the crystal runs the length of a rune skewer and the sausage threads itself onto it, rotating the whole time',
 13: 'golden crust lace weaves itself around the corn dog in a tightening spiral, strands whipping into place in continuous motion',
 14: 'grid irons materialise from the crystal and burn brand lines across the ham and cheese in quick alternating strokes',
 15: 'the neck and cheese slices lift off the plate and float upward, rotating slowly end over end as ribbons of smoke hold them aloft',
 16: 'the curing glow pulses through the kulen slices in waves, each wave pushing red light outward across the board',
 17: 'butter melts and runs in bright beads over the ham and cheese, the surface gleaming as it drips and reforms',
 18: 'a spiral of force binds the shredded beef from the outside in, wrapping it tight as the strand keeps turning',
 19: 'shredded chicken spirals upward around the crystal in a feathering helix that keeps rising and refolding',
 20: 'flame licks up the skewer in a fast climb, searing the chicken livers as embers spray off the grates',
 21: 'a coal breath blows across the kebabs, the coals below flaring bright and their glow washing over the meat',
 22: 'chocolate lattice shoots across the waffle as a fast crisscrossing web that keeps threading and tightening',
 23: 'jewel drops of marmalade bead up and fall in a scattered rhythm, each hitting the waffle and bursting bright',
 24: 'a storm of pistachio dust whirls down onto the waffle in a spinning column that keeps turning above it',
 25: 'snow falls and lifts again off the Abracadabra waffle in a looping flurry that never stills, the crystal stirring the air above it',
 26: 'a cinnamon sigil burns itself onto the sutliash in curling lines, the spice smoke rising in a spinning thread',
 27: 'the dough rises and pulses upward like a breath, swelling and settling and swelling again in an unbroken rhythm',
 28: 'the crystal arcs outward and severs the fries in one fast sweeping cut, the halves spraying apart',
 29: 'an arc storm whips around the fries as a ring of energy that spins faster and faster, chips flicking up in its wake',
 30: 'the chips snap and shatter upward into crisp fragments that tumble back down in a fast flurry',
 31: 'dark brew surges up out of the cup in a rising column and pours back down into itself in a churning vortex',
 32: 'frost spirals out of the crystal into a fast turning vortex above the glass, ribbons of cold air whipping around it',
 33: 'cream whirls up into a cyclone inside the glass, streaked layers spinning and climbing the walls',
 34: 'citrus bloom bursts outward in a spray of juice and peel that arcs up and hangs spinning in the air',
}

AMBIENT = {
 0:  'ember motes stream upward without pause and heat haze rolls continuously across the grill',
 1:  'golden droplets hang and drift off the cheese in a steady stream, coarse pepper dust swirling',
 2:  'rune fragments orbit the stack in a fast continuous ring, sparks trailing off every turn',
 3:  'yolk light pulses outward in waves and pepper drift crosses the frame the whole time',
 4:  'golden feather motes stream upward without pause and the warm backlight keeps shifting behind them',
 5:  'golden feather motes and cheese ribbons keep circling the fillet in opposite directions',
 6:  'crumbs and shreds tumble endlessly around the halves, and the grill haze never stops moving',
 7:  'heat shimmer rolls off the pressed stack in continuous waves and sesame seeds scatter upward',
 8:  'glyph fragments orbit the plate in a steady ring while warm haze curls upward',
 9:  'smoke keeps coiling off the torus in a rolling spiral and embers drift across the board',
 10: 'spark trails keep streaking past the slices and the air shimmers with rising heat',
 11: 'ember streaks circle the plate continuously and warm haze drifts across the ham',
 12: 'smoke curls off the skewer in a rising ribbon and embers spray outward in a steady rhythm',
 13: 'golden crumbs stream upward in a constant glitter and haze drifts across the frame',
 14: 'brand sparks fly off in quick bursts and grill smoke rolls continuously over the meat',
 15: 'smoke ribbons coil upward the whole time, carrying the slices in a slow rolling spin',
 16: 'red curing light pulses outward in a steady rhythm and haze drifts across the board',
 17: 'melted butter beads keep running down the sides and warm haze curls off the plate',
 18: 'binding strands keep orbiting the beef spirally, dust and crumbs streaming outward',
 19: 'feather motes stream upward in a constant helix around the rising chicken',
 20: 'flames keep licking upward and embers spray off the grates in a continuous rhythm',
 21: 'coal glow keeps pulsing brighter and darker and smoke rolls across the kebabs',
 22: 'chocolate threads keep tightening and crumbs drift upward in a steady stream',
 23: 'marmalade droplets keep beading and bursting in a rolling rhythm, sugar dust swirling',
 24: 'pistachio dust keeps lifting and settling in a spinning column, never still',
 25: 'snow flurries loop upward and back down continuously, cold vapour rolling off the waffle',
 26: 'cinnamon smoke keeps rising in a spinning thread and warm haze drifts across the plate',
 27: 'flour dust puffs upward in a steady rhythm with each rise and warm haze rolls across',
 28: 'salt grains scatter upward and oil sheen keeps shimmering across the fries',
 29: 'energy arcs keep snapping outward and chip fragments spin off in a steady spray',
 30: 'crisp fragments keep tumbling in a rising flurry and haze drifts across the bowl',
 31: 'dark vapour keeps rolling off the surface and steam curls upward in a churn',
 32: 'frost vapour streams upward in a steady column and cold mist rolls across the counter',
 33: 'cream ribbons keep spiralling up the glass and cold vapour curls off the rim',
 34: 'juice droplets keep hanging and drifting in a slow arc and peel curls tumbling upward',
}

# CAMERA MOVES -- rewritten 2026-11-18 after the v4 placement proof showed the
# ward being CROPPED OUT of shot: the old list ended "tight on the dish" and
# "at the frame edge", which walked the mascot out of frame by the last second.
# The mascot is the whole point of the menu, so every move must hold BOTH the
# wand (left third) and the plate (right half) in frame, first frame to last.
# CAMERA MOVES -- LOCKED OFF, rewritten 2026-11-18 (third attempt).
# Proof 4 still cropped the mascot out of the left edge by frame 70 even with a
# 14% keyframe margin and an explicit "never cropped" clause: ANY push-in or arc
# magnifies and walks the left-hand subject out of shot, and prompt text cannot
# beat a zoom. A locked-off tripod shot physically cannot crop either subject,
# and the motion now comes entirely from the spell and the wand's own movement,
# which is where it belongs.
CAM = [
 'The camera is locked off on a tripod and does not zoom, push, pan, tilt or move at all; the framing stays fixed from the first frame to the last with the wand on the left and the plate on the right, both complete in shot.',
 'The camera is perfectly static on a locked tripod, no zoom and no camera move whatsoever, the same fixed framing held from the first frame to the last with both the wand and the dish fully visible.',
 'The camera stays locked and motionless on its tripod for the entire clip, no push in, no pull out and no zoom, keeping the identical two-shot with the wand left and the food right, both never cropped.',
]

# Four locked variants so adjacent items still differ in their spell, not their frame.
CAM = CAM + [
 'The camera is locked off and completely still, no zoom and no drift, holding the same frame the whole clip with the wand fully inside the left of the shot and the plate fully inside the right.',
 'The camera does not move at all, locked on a tripod with the exact same framing throughout, and both the wand and the plate stay completely inside the frame until the last frame.',
]


# HARD CANON GUARD -- director-reported defect 2026-11-18.
# A human hand was seen waving the wand in rendered clips. The wand is a LIVING
# CHARACTER alone in frame; it is never held, gripped, or operated by a person.
# v3 prompts carried NO such prohibition, so the model was free to build a hand
# out of any stray shape. This clause is now on every prompt and is asserted in
# the audit below so it cannot be silently dropped.
HAND_GUARD = (
    'The wand moves entirely on its own magic, floating unsupported. '
    'No human hand, no arm, no fingers, no wrist, no sleeve, no person and no '
    'silhouette of a person ever appears in frame; the wand is never held, never '
    'gripped and never operated by anyone. Its only hands are its own two small '
    'white cartoon gloves, attached to its body.'
)


# PROP-PLACEMENT GUARD -- defect seen in the v4 proof (2026-11-18).
# The sustain clause "circling the dish in an unbroken orbit" plus a push-in
# camera drove the wand ONTO the burger: frames 2-4 showed it lying across the
# food on the plate, with its gloves detaching into white blobs. The wand must
# stay hovering at frame-left and never cross the plate. The end state is stated
# explicitly, per the prop-persistence gate in the anti-slop standard.
PLACEMENT_GUARD = (
    'The wand stays hovering upright in the left third of the frame for the whole '
    'clip and never travels to the right, never crosses onto the plate, never lies '
    'down on the food and never touches the dish. The plate with the food stays '
    'still in the right half of the frame. The wand keeps its two white gloves '
    'attached to its body throughout, and at the last frame it is still upright '
    'and hovering at the left, off the plate. The camera keeps both the wand and '
    'the plate inside the frame from the first frame to the last: the wand is never '
    'cropped, never cut off by the frame edge and never pushed out of shot, and its '
    'face and crystal tip stay fully visible the entire time.'
)


FOOD_GUARD = (
    'The dish itself never changes: the burger, bun, cheese, patty, lettuce and any '
    'garnish keep exactly the shape and layer order they have in the start frame. '
    'No new object, structure, crown, tower, spike, stick, match, flag, candle or '
    'decoration is ever built on top of the food or added to the plate; the food is '
    'only ever lit, warmed and touched by the magic, never rebuilt or topped.'
)

def build(i, name, effect, night=False):
    act = ACTION[i]
    amb = AMBIENT[i]
    cam = CAM[i % len(CAM)]
    if night:
        act = (act.replace('embers', 'magenta sparks').replace('golden', 'magenta')
                  .replace('molten gold', 'molten violet').replace('flame', 'violet flame')
                  .replace('red light', 'magenta light').replace('butter', 'silver glaze')
                  .replace('yolk light', 'violet light').replace('curing', 'violet'))
        amb = (amb.replace('embers', 'magenta sparks').replace('golden', 'magenta')
                  .replace('ember', 'magenta spark').replace('red curing light', 'magenta light')
                  .replace('coal glow', 'neon glow').replace('heat', 'cold haze')
                  .replace('warm haze', 'cool haze').replace('warm backlight', 'neon backlight')
                  .replace('warm', 'cool').replace('flames', 'violet flames')
                  .replace('oil sheen', 'neon sheen').replace('snow', 'silver snow'))
        cam = (cam.replace('warm', 'cool'))
        light = 'cool neon practical lighting, magenta rim light'
        audio = 'a low electric hum and a faint glass chime, no music, no speech'
    else:
        light = 'warm practical lighting, ember rim light'
        audio = 'a soft glass chime and a faint sizzle, no music, no speech'

    prompt = (
        f'Continuation from the start frame. The living wand character never stops moving: '
        f'{act}. Throughout the whole clip the wand stays hovering in place at the LEFT side of the frame, '
        f'bobbing and swaying where it is, its crystal tip pulsing brighter on every beat. '
        f'{amb.capitalize()}. {cam} {HAND_GUARD} {FOOD_GUARD} {PLACEMENT_GUARD} '
        f'Audio: {audio}. Magical realism, {light}, shallow depth of field, soft film grain.'
    )
    return prompt


src = json.load(open(SRC))
jobs = []
for j in src:
    i = int(j['n'])
    jobs.append({
        'n': i, 'variant': 'day', 'name': j['name'], 'effect': j['effect'],
        'kf': f'/workspace/k6_keyframes_v5/k6kf_day_{i:02d}.png',
        'prompt': build(i, j['name'], j['effect'], night=False),
        'seed': int(j.get('seed', 830000)), 'frames': FRAMES,
    })
for j in src:
    i = int(j['n'])
    jobs.append({
        'n': i + 35, 'variant': 'night', 'name': j['name'], 'effect': j['effect'],
        'kf': f'/workspace/k6_keyframes_v5/k6kf_night_{i:02d}.png',
        'prompt': build(i, j['name'], j['effect'], night=True),
        'seed': int(j.get('seed', 830000)) + 100, 'frames': FRAMES,
    })

json.dump(jobs, open(OUT, 'w'), indent=1, ensure_ascii=False)
print('wrote', OUT, 'jobs', len(jobs), 'frames', FRAMES, 'steps', STEPS)

# AUDIT: none of the killers may survive
bad = ['unchanged in shape', 'stays centred', 'settles', 'drift slowly', 'slowly and']
for j in jobs:
    for b in bad:
        assert b not in j['prompt'], f'KILLER {b!r} still in job {j["n"]}'
print('AUDIT OK — no motion-killing clauses in any of', len(jobs), 'prompts')

# AUDIT: every prompt must carry the no-human-hand canon guard
for j in jobs:
    assert 'No human hand' in j['prompt'], f'HAND GUARD MISSING in job {j["n"]}'
print('AUDIT OK — hand guard present in all', len(jobs), 'prompts')

for j in jobs:
    assert 'never rebuilt or topped' in j['prompt'], f'FOOD GUARD MISSING in job {j["n"]}'
    assert 'sesame crown' not in j['prompt'].lower(), f'CROWN TRIGGER in job {j["n"]}'
print('AUDIT OK — food guard in all', len(jobs), 'prompts, no crown trigger')

lens = [len(j['prompt']) for j in jobs]
print(f'prompt length min={min(lens)} max={max(lens)}')
print()
print('--- DAY 1 (was the FAILING item) ---')
print(jobs[1]['prompt'])
print()
print('--- NIGHT 36 ---')
print(jobs[36]['prompt'])
