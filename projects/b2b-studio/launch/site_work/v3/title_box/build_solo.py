#!/usr/bin/env python3
"""Solo title clips (owner 7 Dec): each clip stands alone (starts and ends on black, the styled title holds in the middle), so no start/end
keyframe linking is needed; the player just hard-cuts from one clip to the next in random order.
Builds t48/edits.json (Qwen keyframes) and t48/jobs.json (LTX jobs): the 48 styles rejected earlier (strict prompt) + 15 new styles x 8 languages."""
import json, re, sys
OUT = sys.argv[1]
LANG = {'mk': 'Macedonian Cyrillic text', 'en': 'English text', 'sq': 'Albanian (with Ë) text', 'sr': 'Serbian Latin (with Š) text',
        'hr': 'Croatian (with Š) text', 'sl': 'Slovenian (with Š) text', 'bg': 'Bulgarian Cyrillic text', 'zh': 'simplified Chinese text'}
STRICT = ("Every letter must stay a solid, clean, fully readable glyph with its exact original outline; the effect only covers the surface and edges, "
          "never adds, removes, duplicates or merges letters. ")
TAIL = " Dramatic rim light, volumetric glow, high dynamic range, shallow depth of field, subtle film grain. Text perfectly readable. No other objects, no extra text."
# new styles: (key, still look for the keyframe, motion for the clip)
NEW = [
 ('plasma', 'made of crackling purple-blue plasma tubes with branching electric arcs and a hot white core', 'fill with crackling plasma, electric arcs crawl and branch along the strokes'),
 ('embers', 'made of glowing red-hot charcoal embers with orange cracks and rising sparks', 'glow up from cold charcoal into red-hot embers, sparks drift upward'),
 ('aurora', 'filled with flowing green and violet aurora light curtains and tiny stars', 'fill with waving green and violet aurora light that ripples through the strokes'),
 ('marble', 'carved from polished black marble with gold veins and a mirror-like shine', 'carve themselves out of black marble as gold veins creep through the stone and the surface polishes to a shine'),
 ('oilslick', 'covered in an iridescent oil-slick film swirling with rainbow colours like a soap bubble on black metal', 'swirl with iridescent oil-slick colours flowing across a glossy black surface'),
 ('clockwork', 'built from interlocking brass clockwork, tiny cogs, springs and rivets with a warm steampunk glow', 'assemble from tiny brass cogs, springs and rivets that click into place and tick'),
 ('blueprint', 'drawn as a glowing cyan technical blueprint outline with measurement lines, grid marks and annotations', 'draw themselves as glowing cyan blueprint lines with measurement marks that trace the outline'),
 ('vhs', 'rendered as a retro VHS video with chromatic aberration, scanline noise and tracking glitches', 'tune in from static as a worn VHS tape with tracking bars, scanlines and colour bleed'),
 ('papercut', 'cut from layered coloured paper with soft drop shadows between the layers, craft-paper texture', 'rise as stacked layers of cut paper that slide into place with soft shadows'),
 ('bubbles', 'made of shimmering soap bubbles clustered along the letter shapes, reflecting rainbow light', 'form from floating soap bubbles that drift together and cluster into the letter shapes'),
 ('fireflies', 'formed by thousands of glowing golden fireflies and light particles tracing the letter shapes in the dark', 'form from thousands of drifting golden fireflies that gather into the letters'),
 ('laser', 'engraved by a bright red laser beam that leaves glowing molten lines, with sparks flying from the cut', 'are drawn by a sharp laser beam that engraves them with glowing lines and flying sparks'),
 ('welding', 'welded from bright metal seams with blinding white arc-weld sparks and glowing orange heat marks', 'are welded together by a bright arc torch, showers of sparks fall, the seams glow orange'),
 ('cloud', 'sculpted from soft white cumulus clouds lit by golden sunset light from behind', 'billow up as soft clouds that swirl and gather into the letter shapes, lit golden from behind'),
 ('rain', 'x', 'appear as drops of water running down a rainy window, condensation forms the letters'),
]
tj = json.load(open('tjobs.json')); jobs_old = {j['id'].split('_', 1)[1]: j for j in tj['jobs']}
def action(style):
    p = jobs_old[style]['prompt']; s = p.split('background. ', 1)[1]
    a = s.split(', then ')[0] if ', then ' in s else s.split('. Cinematic')[0]
    return a.rstrip('.')
redo = "mk_melt mk_shatter mk_storm mk_ice mk_ink mk_circuit mk_lava mk_origami mk_prism mk_coins mk_magnet mk_rust mk_glitch mk_crystal en_storm en_gears en_fire en_hologram en_ink en_magnet en_crystal en_galaxy sr_ink sr_galaxy hr_ink hr_galaxy sl_ink sl_galaxy bg_melt bg_ink zh_galaxy hr_storm sl_storm bg_storm zh_gears sr_sand hr_sand zh_sand bg_circuit zh_circuit zh_prism bg_vines zh_vines sq_coins bg_magnet sl_rust bg_glitch zh_crystal".split()
fix = {x['dst'][:-8]: x for x in json.load(open('titlefix.json'))}; cine = {x['dst'][:-8]: x for x in json.load(open('edits_cine.json'))}
def solo(act):
    return ("Locked-off static camera, no camera movement. Big bold title text on a pure black background. The video starts on pure black. " + act +
            ". The finished styled title holds fully formed and perfectly readable in the middle of the shot, then dissolves away until the frame is pure black at the end. Cinematic lighting, high detail, sharp.")
edits, jobs = [], []
n = 0
def job(id_, l, act):
    global n
    jobs.append({'id': id_, 'mid': f'{id_}_mid.png', 'solo': True, 'prompt': solo(act), 'seed': 3000 + n, 'w': 1504, 'h': 640, 'frames': 121, 'model': 'distilled'}); n += 1
for m in redo:
    l, s = m.split('_', 1)
    if m in fix: e = fix[m]
    else: e = dict(cine[m]); e['prompt'] = e['prompt'].replace('Keep exactly', STRICT + 'Keep exactly', 1)
    edits.append(e); job(m, l, action(s))
for key, look, act in NEW:
    for l in LANG:
        edits.append({'src': f'{l}_title.png', 'dst': f'{l}_{key}_mid.png',
                      'prompt': f"Edit this image into a photoreal cinematic VFX film still. {STRICT}Keep exactly the same {LANG[l]}, spelling, letter shapes, size, layout and position, on the same pure black background. The letters are {look}.{TAIL}"})
        job(f'{l}_{key}', l, 'The letters ' + act)
tj['jobs'] = jobs; tj['negative'] += ', camera cut, scene change, text appearing in the background, different background, bright background'
json.dump(edits, open(f'{OUT}/edits.json', 'w'), ensure_ascii=False, indent=1); json.dump(tj, open(f'{OUT}/jobs.json', 'w'), ensure_ascii=False, indent=1)
print(len(edits), 'keyframes', len(jobs), 'clips'); print(jobs[0]['prompt']); print(edits[-1]['prompt'])
