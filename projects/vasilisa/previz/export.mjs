// node export.mjs -> ../render/jobs.json : every prompt, seed, frame count and reference for the box, derived from shots.js (never edit jobs.json by hand)
import fs from 'node:fs'; import { execFileSync } from 'node:child_process'; import path from 'node:path'; import { SHOTS, LIGHT_TXT, FPS, W, H } from './shots.js';
const here = path.dirname(new URL(import.meta.url).pathname);
const LOOK2 = execFileSync('python3', [path.join(here, '../../b2b-studio/styles/catalog.py'), 'prompt', path.join(here, '..')], { encoding: 'utf8' }).trim(); // film rule 9: stops here when the pair is missing or not approved
export const WHO = {
  girl: 'an eight-year-old girl with two copper braids tied with red ribbons, green eyes, a cream linen blouse and a blue wool skirt with gold trim',
  vasilisa: 'a kind young woman of about twenty with a long copper-red braid over her shoulder, green eyes, fair freckled skin, a red Russian sarafan with gold flowers and a dark berry-patterned hem, full cream linen sleeves, red bead necklaces and a blue kokoshnik with pearls',
  vasilisa_work: 'the same young woman with the long copper-red braid and green eyes in a plain faded red work dress, cream linen sleeves, a cream linen apron and a blue embroidered headband',
  vasilisa_shawl: 'the same young woman with the long copper-red braid and green eyes in a red sarafan with gold flowers, a cream wool shawl with painted flowers over her shoulders and a blue embroidered headband',
  vasilisa_bride: 'the same young woman with the long copper-red braid and green eyes as a bride in a white silk gown with gold embroidery, a tall white headdress set with pearls and a long sheer veil',
  mother: 'a gentle pale woman of about thirty with long loose honey-blonde hair, blue-grey eyes and a white linen nightgown',
  father: 'a sturdy merchant of about fifty with a full brown beard, a red fur-trimmed hat, a brown embroidered coat with a gold band and a heavy dark fur-collared cloak',
  stepmother: 'a stern, handsome merchant wife of about forty-five with greying black hair, tired narrow eyes and tight lips, in a heavy dark plum velvet gown with worn gold embroidery, a black fur collar and an old Russian kika, a tall plum brocade headdress that ends in two soft rounded points',
  sister_a: 'a tall, thin young noblewoman of about twenty with a narrow haughty face, lowered eyelids and a blonde braid, in a deep rose silk gown with a white fur collar and a rose velvet kokoshnik, a stiff crescent headdress embroidered with gold thread and pearls',
  sister_b: 'a short, round young noblewoman of about twenty with full cheeks, a smug half smile and a brown braid, in an ochre gold silk gown with a white fur collar and an ochre velvet kokoshnik, a stiff crescent headdress embroidered with dark red beads',
  yaga: 'a very old, tall, stooped woman of ninety with a big crooked human nose, a pointed chin, deep wrinkles, sharp amber-brown eyes, long wild grey hair that covers her ears and a ragged moss-green and black cloak',
  seamstress: 'a small, plump, kind old woman with rosy wrinkled cheeks, a white headscarf tied under her chin, a rust-red dress, cream sleeves and a cream apron',
  tsar: 'a noble young tsar of about twenty-five with shoulder-length dark hair, a short dark beard, a golden crown, a crimson robe with a gold band, a white fur collar and a crimson cloak',
  doll: 'a small hand-carved wooden doll with a round painted face, rosy cheeks, softly glowing amber eyes, a red headscarf and a red painted dress with gold bands',
  staff: 'a tall gnarled dark wooden staff with bronze rings, crowned by a small pale skull with two brilliant cut diamonds as eyes'
};
// crowd figures (guests, servants) have no sheet of their own: the prompt describes them
const NAME = { girl: 'the girl', mother: 'the mother', father: 'the father', stepmother: 'the stepmother', sister_a: 'the thin sister', sister_b: 'the round sister', yaga: 'old Yaga', seamstress: 'the seamstress', tsar: 'the tsar', doll: 'the doll', staff: 'the skull staff' };
const cap = s => s[0].toUpperCase() + s.slice(1), name = k => NAME[k] || 'the young woman', seed = id => 3200 + +id.slice(1);
// tested on the box 25 Dec 2026 (S20): full repaint, no blur, and the order "the model figure becomes the living person of image N, same place, same size" keeps every tree and stone and still gives a real human being in one pass
const PAINT = 'Soft blended oil paint, smooth transitions, deep transparent brown shadows, one warm light. The painting fills the whole picture.';
const HUMAN = 'Living human beings with natural proportions: normal-sized heads, real skin with pores and wrinkles, moist living eyes, fine loose hair, heavy real cloth with soft folds.';
const plain = s => s.replace(/\b(?:the |a |an )?(?:(?:small|hunched|old|ancient|tall) )*witch\b(?! hut)/gi, 'old Yaga').replace(/witch hut/g, 'old log hut').replace(/(long )?hooked nose/g, 'big crooked nose').replace(/horned headdress/g, 'two-pointed plum headdress').replace(/purple/g, 'dark plum').replace(/fan-shaped headdress/g, 'kokoshnik headdress').replace(/magenta/g, 'deep rose').replace(/amber(?=,| gown|, both| who|,? scheming)/g, 'ochre gold'); // the word "witch" gave a beak and elf ears
const sheets = Object.entries(WHO).map(([k, d], i) => { const child = /^vasilisa_/.test(k), prop = k === 'doll' || k === 'staff';
  return { id: k, src: child ? ['sheets/vasilisa.png'] : [], size: [1024, 1024], full: 1, blur: 0, seeds: [(/^(stepmother|sister_.)$/.test(k) ? 301 : 101) + i],
    prompt: `${child ? 'The young woman of image 1, with exactly the same face, eyes and hair, painted again in other clothes. ' : ''}Oil portrait in the manner of Rembrandt van Rijn, 1650s: ${d}. ${prop ? 'The whole object upright in the middle, real carved wood grain and worn paint' : 'Seen from the knees up, turned slightly, both hands visible, the whole costume clear to see'}, plain dark brown background. ${prop ? '' : HUMAN + ' '}${PAINT} ${LOOK2}` }; });
// how each toy figure looks once it is alive: body, hair and cloth in plain words. Without this the model keeps the doll (S20, 25 Dec 2026)
const V = 'natural young face, real copper-red hair combed into a loose braid, slim arms', REAL = {
  girl: 'a real child with a small natural face, two loose copper-red braids, a soft cream linen blouse and a heavy blue wool skirt',
  vasilisa: `${V}, blue kokoshnik with pearls, soft cream linen sleeves, heavy red sarafan with deep folds`, vasilisa_work: `${V}, blue headband, worn red linen dress, soft cream apron with deep folds`,
  vasilisa_shawl: `${V}, blue headband, cream wool shawl that falls softly over her shoulders, heavy red skirt with deep folds`, vasilisa_bride: `${V}, white pearl headdress, sheer veil, heavy white silk gown with gold embroidery`,
  mother: 'pale tired natural face, loose honey-blonde hair, soft white linen nightgown', father: 'broad weathered face, full real beard, red fur-trimmed hat, heavy brown cloak with a thick fur collar',
  stepmother: 'stern lined face of a woman of forty-five, black hair, tall plum brocade headdress with two soft rounded points, heavy plum velvet gown, black fur collar',
  sister_a: 'narrow haughty natural face, blonde braid, rose velvet kokoshnik, heavy rose silk gown, white fur collar', sister_b: 'round natural face with full cheeks, brown braid, ochre velvet kokoshnik, heavy ochre silk gown, white fur collar',
  yaga: 'an old woman of ninety, smooth-chinned, with a big crooked nose, deep wrinkles and thin old skin, long fine wild grey hair, bony old hands, ragged moss-green wool cloak',
  seamstress: 'kind round old face with rosy wrinkled cheeks, soft white headscarf, rust-red wool dress, cream apron', tsar: 'noble natural face, shoulder-length dark hair, short beard, golden crown, heavy crimson velvet robe, white fur collar' };
// the same for each place: S22 kept a toy hut until its logs, moss and mist were named (25 Dec 2026)
const SNOW = 'old houses of cracked weathered logs, thick uneven snow with sleigh tracks and soft blue-brown shadows, natural fir trees heavy with snow, smoke and cold haze in the air', WOOD = 'ancient trees with rough split bark and roots, wet earth with dead leaves, fern and moss, drifting mist between the trunks',
  ROOM = 'old smoke-dark logs with moss in the joints, worn uneven floorboards, soot-black hearth stones with real fire, dust and smoke in the light', HUT = 'a crooked ancient hut of split grey logs with a sagging mossy thatched roof, huge wrinkled bird legs with scaly leather skin and claws, old weathered human skulls on rough stakes, faint sick green light behind small dirty window panes, ' + WOOD;
const PLACE = { town: SNOW, edge: SNOW + ', bare ancient black trees', bedroom: ROOM.replace('soot-black hearth stones with real fire', 'heavy linen and wool blankets, real candle flames'), bighall: ROOM.replace(' with real fire', ''), hall: ROOM, coldhall: ROOM.replace(' with real fire', ' with grey ash'), window: ROOM.replace('soot-black hearth stones with real fire', 'frost on old glass'),
  forest: WOOD, clearing: HUT, hut: ROOM + ', dried herbs, dented iron cauldrons, earthenware jars', city: 'old whitewashed stone walls with cracks and stains, tarnished golden and blue domes, a dusty road, morning haze and great sky', workshop: ROOM.replace('soot-black hearth stones with real fire', 'rolls of real wool and silk cloth, warm window light'),
  embroidery: 'fine woven deep blue silk cloth, one raised firebird with long tail feathers in dense shining gold thread stitches, leaves around it, a thin steel needle', palace: 'old carved and gilded columns, worn painted walls with saints and vines, heavy red carpet, candle smoke and shafts of warm light' };
for (const s of SHOTS) if (!PLACE[s.set]) throw new Error(`${s.id}: describe the real place for set "${s.set}"`);
// second takes after looking at the first ones (25 Dec 2026): own text, own cast and place where needed, new seed
// second takes of the motion only: the painted first frame stays
const MOV2 = {
  S09: 'She walks steadily to the right in side profile with a pail in each hand, and the camera slides right beside her at the same speed and distance, so her full figure keeps the same size in the middle of the picture while the log house and the two sisters drift out at the left and snowy firs pass behind her',
  S10: 'The stepmother shakes her finger while the young woman stands upright and still with her hands folded, lowering only her eyes, as the fire flickers calmly behind them',
  S14: 'The camera pushes in slowly on her calm face as she looks out into the night, her natural blue eyes wide with wonder, soft cold moonlight resting on her cheek and the warm candle behind her',
  S16: 'The camera pushes in very slowly on the one glowing coal among the ashes as it dims and dies, and a thin thread of smoke rises, still and deserted',
  S26: 'The camera pushes in slowly past her shoulder toward the open door as green light pours out and old Yaga steps forward onto the threshold, tall in the doorway, her grey hair stirring in the wind, only the two of them in the empty forest',
  S33: 'She stands alone in the tidy room, wipes her brow with the back of her hand and smiles with relief, the camera pushes in gently on her as the fire glows brighter',
  S37: 'She walks forward along the path with the glowing staff held high, the camera pushing in slowly on her, while the log hut behind her stands firm and solid on its two giant bird legs and mist drifts over the ground',
  S40: 'The light from the skull grows brighter and brighter until pure white-gold radiance fills the whole picture, and only soft golden sparks drift slowly in the glowing empty light',
  S41: 'The camera moves beside her at the same speed and distance as she runs through the empty misty forest past bare tree trunks, her braid and shawl flying, alone, looking straight ahead',
  S43: 'The old woman stays seated on her bench, looks up with a warm welcoming smile and nods, while the young woman stands in her place, smiles back gratefully and bows her head in thanks, candlelight flickering softly',
  S46: 'The camera glides slowly and smoothly down the red carpet toward the tsar, who sits alone on his throne and leans forward with curiosity, sunbeams and thin incense smoke drifting between the red columns of the quiet empty hall',
  S48: 'The camera pushes in slowly on his face as he lifts his eyes and turns his head toward someone beyond the picture, his breath stops, his stern look melts into wonder and then into a tender smile, golden sunlight warming his face',
  S50: 'The camera pushes in very slowly on the three of them as the bride looks up from the doll and smiles warmly, her father and the old seamstress beside her smile with pride, all three stay close together, the eyes of the doll begin to glow warm, golden dust drifts in the sunbeam',
  S20: 'The camera tracks left beside her at walking pace past bare dark trunks and empty drifting mist, she is alone in the forest, then she turns her head sharply and listens',
};
const TAKE2 = {
  S16: { mov: 'The camera eases in slowly as the last ember breathes, dims and dies into thin smoke', cast: [], place: 'soot-black rough hearth stones, soft grey ash, charred cracked logs', img: 'Close view of an empty cold stone hearth at night, grey ash and charred logs, one last tiny orange ember glowing in the ash, still and deserted' },
  S17: { img: 'Low angle on the stern stepmother in a dark plum gown and black cloak, her face half lit from below, a wide soft formless darkness on the log wall behind her' },
  S18: { img: 'Close-up of the young woman with the copper braid in a cream wool shawl over her red dress, blue moonlight on her face, both hands holding a small wooden doll at her chest: the doll has a round painted face, a red headscarf and a red dress' },
  S21: { cast: ['doll'], place: 'heavy red wool cloth with a stitched pocket, dark misty forest far behind', img: 'Macro view of a small wooden doll with a red headscarf peeking out of the pocket of a red wool skirt, filling the middle of the picture, its amber eyes glowing softly, dark forest night behind' },
  S23: { place: 'dark forest of ancient trees and mist', img: 'The young woman with the copper braid and cream shawl stands still and looks up in awe and fear, natural warm skin with a faint green rim light on one cheek, dark forest behind' },
  S29: { add: 600, img: 'Old Yaga, a stooped very old human woman with a big crooked nose and long soft wild grey hair, stands in her cluttered hut and stares at us, bony hands before her ragged moss-green wool cloak, dried herbs hanging from the beams, cauldron and glowing hearth behind her' },
  S30: { add: 600, img: 'Wide view of a big smoky old log hut interior, one single young woman in a cream apron, small in the middle of the room, sweeping the worn floor with a birch broom, a huge stone hearth with fire at the left, hanging herbs, cauldrons and an old chest' },
  S32: { add: 700, img: 'Close-up of old Yaga, a very old human woman with a big crooked nose of natural size, her wild grey hair falling over her temples and ears, watching from the shadows, firelight on one side of her face' },
  S39: { cast: ['vasilisa_shawl'], place: 'snowy yard at night, natural fir trees heavy with snow, cold haze', img: 'Low angle on the young woman in the cream shawl alone in the snowy night, raising high with both hands a tall gnarled staff crowned with a small pale skull, white-gold light blazing from the diamond eyes of the skull onto her face' },
  // a crop of the S47 painting: in the first S48 the heroine looked far too young for this scene (25 Dec 2026); keyframe = 640x352+240+170, doubled
  S48: { cast: ['tsar'], img: 'Close view of the crowned young tsar with dark hair and a short beard, white ermine collar and red and gold robe, alone, one hand on a deep blue cloth with gold embroidery, in the golden palace hall' },
  S40: { cast: ['stepmother', 'sister_a', 'sister_b'], img: 'High view of the snowy yard flooded with blazing white-gold light from a tall skull-topped staff at the bottom of the picture, the stepmother in dark plum and her two daughters in rose and ochre gold stand before the log house and raise their arms to shield their eyes, long hard shadows behind them on the snow' } };
const keyframes = [], clips = [];
for (const s of SHOTS) {
  const T = TAKE2[s.id] || {}, img = plain(T.img || s.img), all = (T.cast || [...new Set([...Object.values(s.cast || {}), ...(s.props || [])])]).filter(k => WHO[k]), folk = all.filter(k => k !== 'doll' && k !== 'staff'), L = LIGHT_TXT[s.light];
  // one portrait at most: with two portraits the figures stayed dolls and a stranger walked in; in words alone all four came alive (S38, 25 Dec 2026)
  const refs = folk.length === 1 ? folk : folk.length ? [] : all.slice(0, 1), rest = all.filter(k => !refs.includes(k));
  const prop = k => k === 'doll' || k === 'staff';
  const who = refs.map((k, i) => prop(k) ? `${cap(name(k))} looks as in image ${i + 2}, at the size it has in image 1.` : `The toy figure of ${name(k)} becomes the living ${name(k).replace(/^the /, '')} of image ${i + 2}, in the same place, at the same size, turned the same way: ${REAL[k]}.`)
    .concat(rest.map(k => prop(k) ? `${cap(name(k))} is ${WHO[k]}.` : `The toy figure of ${name(k)} becomes a living person in the same place, at the same size: ${REAL[k]}.`)).join(' ');
  const people = all.filter(k => !prop(k)), N = ['', 'One', 'Two', 'Three', 'Four', 'Five', 'Six'][people.length] || 'Many';
  const crowd = people.length > 1 ? `${N} living human beings are in this picture: ${people.map(name).join(', ')}. Each one of them has human skin, human hands, real hair and real cloth. ` : '';   // S36: with two people only the first came alive
  keyframes.push({ id: s.id, src: [`kf_in/${s.id}.png`, ...refs.map(k => `sheets/${k}.png`)], refs, full: 1, blur: 0, seeds: [seed(s.id) + (TAKE2[s.id] ? TAKE2[s.id].add || 500 : 0)], risk: s.risk || null,
    prompt: `Turn image 1, a rough stage model, into an oil painting by Rembrandt van Rijn. The scene: ${img}. ${crowd}${who} Whatever is visible of the toy place becomes the real place: ${T.place || PLACE[s.set]}. Keep the camera, the framing and the position of every tree, stone, wall, piece of furniture and shadow of image 1 exactly as they are. Lighting: ${L}. ${LOOK2}` });
  clips.push({ id: s.id, frames: s.frames, cut: s.cut, seed: seed(s.id), proof: !!s.proof, ab: !!s.ab, risk: s.risk || null, prompt: `${img}, in ${L}. ${plain(MOV2[s.id] || T.mov || s.mov)}. A living oil painting: the paint stays still on every surface while people, cloth, light and camera move naturally. ${LOOK2}` });
}
const bad = /\b(no|not|without|never|clay|3d|unreal|diablo|warcraft|starcraft|blizzard|disney|pixar|arcane)\b/i;
for (const j of [...sheets, ...keyframes, ...clips]) { const m = j.prompt.match(bad); if (m) throw new Error(`${j.id}: prompt contains "${m[0]}"`); }
for (const c of clips) if ((c.frames - 1) % 8 || c.frames < Math.round(c.cut * FPS)) throw new Error(`${c.id}: ${c.frames} frames for a ${c.cut} s cut`);
if (W % 64 || H % 64) throw new Error('size must be divisible by 64');
const jobs = { film: '32 Vasilisa and Baba Yaga', fps: FPS, width: W, height: H, cut_seconds: +SHOTS.reduce((a, s) => a + s.cut, 0).toFixed(1), style: LOOK2, real: Object.fromEntries(Object.entries(REAL).map(([k, v]) => [k, { name: name(k), real: v }])), sheets, keyframes, clips };
const out = path.join(here, '../render/jobs.json'); fs.mkdirSync(path.dirname(out), { recursive: true }); fs.writeFileSync(out, JSON.stringify(jobs, null, 1));
console.log(`jobs.json: ${sheets.length} sheets, ${keyframes.length} first frames, ${clips.length} clips (${clips.filter(c => c.proof).length} proof), ${jobs.cut_seconds} s`);
