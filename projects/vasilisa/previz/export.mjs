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
// tested on the box 25 Dec 2026: 20 steps with real guidance; the layout picture is blurred and 95 % repainted, which keeps every position and drops the model's hard edges
const PAINT = 'Soft blended oil paint, smooth transitions, deep transparent brown shadows, one warm light. The painting fills the whole picture.';
const HUMAN = 'Living human beings with natural proportions: normal-sized heads, real skin with pores and wrinkles, moist living eyes, fine loose hair, heavy real cloth with soft folds.';
const plain = s => s.replace(/\b(?:the |a |an )?(?:(?:small|hunched|old|ancient|tall) )*witch\b(?! hut)/gi, 'old Yaga').replace(/witch hut/g, 'old log hut').replace(/(long )?hooked nose/g, 'big crooked nose').replace(/horned headdress/g, 'two-pointed plum headdress').replace(/purple/g, 'dark plum').replace(/fan-shaped headdress/g, 'kokoshnik headdress').replace(/magenta/g, 'deep rose').replace(/amber(?=,| gown|, both| who|,? scheming)/g, 'ochre gold'); // the word "witch" gave a beak and elf ears
const sheets = Object.entries(WHO).map(([k, d], i) => { const child = /^vasilisa_/.test(k), prop = k === 'doll' || k === 'staff';
  return { id: k, src: child ? ['sheets/vasilisa.png'] : [], size: [1024, 1024], full: 1, blur: 0, seeds: [(/^(stepmother|sister_.)$/.test(k) ? 301 : 101) + i],
    prompt: `${child ? 'The young woman of image 1, with exactly the same face, eyes and hair, painted again in other clothes. ' : ''}Oil portrait in the manner of Rembrandt van Rijn, 1650s: ${d}. ${prop ? 'The whole object upright in the middle, real carved wood grain and worn paint' : 'Seen from the knees up, turned slightly, both hands visible, the whole costume clear to see'}, plain dark brown background. ${prop ? '' : HUMAN + ' '}${PAINT} ${LOOK2}` }; });
const keyframes = [], clips = [];
for (const s of SHOTS) {
  const all = [...new Set([...Object.values(s.cast || {}), ...(s.props || [])])].filter(k => WHO[k]), refs = all.slice(0, 2), rest = all.slice(2), L = LIGHT_TXT[s.light];
  const who = refs.map((k, i) => `${cap(name(k))} has the look, face and clothes shown in image ${i + 2}.`).concat(rest.map(k => `${cap(name(k))} is ${WHO[k]}.`)).join(' ');
  keyframes.push({ id: s.id, src: [`kf_in/${s.id}.png`, ...refs.map(k => `sheets/${k}.png`)], refs, full: .95, blur: 15, seeds: [seed(s.id)], risk: s.risk || null,
    prompt: `Image 1 is a rough stage model of a film scene. Paint the real scene that it stands for, as an oil painting in the manner of Rembrandt van Rijn from the 1650s. ${plain(s.img)}. ${who} Keep the camera angle, the framing, and the exact place, size, pose and gaze of every figure and object of image 1. Lighting: ${L}. ${Object.values(s.cast || {}).length ? HUMAN + ' ' : ''}Every surface is real, old and worn. ${PAINT} ${LOOK2}` });
  clips.push({ id: s.id, frames: s.frames, cut: s.cut, seed: seed(s.id), proof: !!s.proof, ab: !!s.ab, risk: s.risk || null, prompt: `${plain(s.img)}, in ${L}. ${plain(s.mov)}. A living oil painting: the paint stays still on every surface while people, cloth, light and camera move naturally. ${LOOK2}` });
}
const bad = /\b(no|not|without|never|clay|3d|unreal|diablo|warcraft|starcraft|blizzard|disney|pixar|arcane)\b/i;
for (const j of [...sheets, ...keyframes, ...clips]) { const m = j.prompt.match(bad); if (m) throw new Error(`${j.id}: prompt contains "${m[0]}"`); }
for (const c of clips) if ((c.frames - 1) % 8 || c.frames < Math.round(c.cut * FPS)) throw new Error(`${c.id}: ${c.frames} frames for a ${c.cut} s cut`);
if (W % 64 || H % 64) throw new Error('size must be divisible by 64');
const jobs = { film: '32 Vasilisa and Baba Yaga', fps: FPS, width: W, height: H, cut_seconds: +SHOTS.reduce((a, s) => a + s.cut, 0).toFixed(1), sheets, keyframes, clips };
const out = path.join(here, '../render/jobs.json'); fs.mkdirSync(path.dirname(out), { recursive: true }); fs.writeFileSync(out, JSON.stringify(jobs, null, 1));
console.log(`jobs.json: ${sheets.length} sheets, ${keyframes.length} first frames, ${clips.length} clips (${clips.filter(c => c.proof).length} proof), ${jobs.cut_seconds} s`);
