// node export.mjs -> ../render/jobs.json : every prompt, seed, frame count and reference for the box, derived from shots.js (never edit jobs.json by hand)
import fs from 'node:fs'; import { execFileSync } from 'node:child_process'; import path from 'node:path'; import { SHOTS, STYLE, LIGHT_TXT, FPS, W, H } from './shots.js';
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
  stepmother: 'a stern, handsome woman of about forty-five with black hair pinned up, narrow eyes, dark red lips, a deep purple gown, a black fur-collared cloak and a tall two-pointed purple headdress with a gold band',
  sister_a: 'a tall, thin young woman with a long nose, blonde braid, haughty expression, a magenta gown with white fur collar and a magenta fan-shaped headdress with gold beads',
  sister_b: 'a short, round young woman with a brown braid, smug expression, an amber gown with white fur collar and an amber fan-shaped headdress with dark red beads',
  yaga: 'an ancient tall hunched forest witch with a very long hooked nose, jutting chin, deep wrinkles, piercing amber eyes, long wild grey hair and a ragged moss-green and black cloak',
  seamstress: 'a small, plump, kind old woman with rosy wrinkled cheeks, a white headscarf tied under her chin, a rust-red dress, cream sleeves and a cream apron',
  tsar: 'a noble young tsar of about twenty-five with shoulder-length dark hair, a short dark beard, a golden crown, a crimson robe with a gold band, a white fur collar and a crimson cloak',
  doll: 'a small hand-carved wooden doll with a round painted face, rosy cheeks, softly glowing amber eyes, a red headscarf and a red painted dress with gold bands',
  staff: 'a tall gnarled dark wooden staff with bronze rings, crowned by a small pale skull with two brilliant cut diamonds as eyes'
};
// crowd figures (guests, servants) have no sheet of their own: the prompt describes them
const NAME = { girl: 'the girl', mother: 'the mother', father: 'the father', stepmother: 'the stepmother', sister_a: 'the thin sister', sister_b: 'the round sister', yaga: 'the witch', seamstress: 'the seamstress', tsar: 'the tsar', doll: 'the doll', staff: 'the skull staff' };
const cap = s => s[0].toUpperCase() + s.slice(1), name = k => NAME[k] || 'the young woman', seed = id => 3200 + +id.slice(1);
const sheets = Object.entries(WHO).map(([k, d], i) => { const child = /^vasilisa_/.test(k), prop = k === 'doll' || k === 'staff';
  return { id: k, src: [`sheet_in/${k}.png`, ...(child ? ['sheets/vasilisa.png'] : [])], seeds: [101 + i, 201 + i],
    prompt: `Repaint image 1 as a finished character design sheet showing ${d}. Keep the layout, poses and views of image 1 on a plain grey background. ${child ? 'She has exactly the face and hair of the young woman in image 2. ' : ''}${prop ? 'Real carved wood grain and worn paint.' : 'Natural human proportions, detailed cloth folds, expressive painted face.'} ${STYLE}. ${LOOK2}` }; });
const keyframes = [], clips = [];
for (const s of SHOTS) {
  const all = [...new Set([...Object.values(s.cast || {}), ...(s.props || [])])].filter(k => WHO[k]), refs = all.slice(0, 2), rest = all.slice(2), L = LIGHT_TXT[s.light];
  const who = refs.map((k, i) => `${cap(name(k))} has the look, face and clothes shown in image ${i + 2}.`).concat(rest.map(k => `${cap(name(k))} is ${WHO[k]}.`)).join(' ');
  keyframes.push({ id: s.id, src: [`kf_in/${s.id}.png`, ...refs.map(k => `sheets/${k}.png`)], refs, seeds: [seed(s.id), seed(s.id) + 500], risk: s.risk || null,
    prompt: `Repaint image 1 as an oil painting on canvas. ${s.img}. ${who} Keep exactly the camera angle, framing, positions, poses and gaze directions of image 1. Lighting: ${L}. ${STYLE}. ${LOOK2}` });
  clips.push({ id: s.id, frames: s.frames, cut: s.cut, seed: seed(s.id), proof: !!s.proof, ab: !!s.ab, risk: s.risk || null, prompt: `${s.img}, in ${L}. ${s.mov}. Moving oil painting. ${LOOK2}` });
}
const bad = /\b(no|not|without|never|clay|3d|unreal|diablo|warcraft|starcraft|blizzard|disney|pixar|arcane)\b/i;
for (const j of [...sheets, ...keyframes, ...clips]) { const m = j.prompt.match(bad); if (m) throw new Error(`${j.id}: prompt contains "${m[0]}"`); }
for (const c of clips) if ((c.frames - 1) % 8 || c.frames < Math.round(c.cut * FPS)) throw new Error(`${c.id}: ${c.frames} frames for a ${c.cut} s cut`);
if (W % 64 || H % 64) throw new Error('size must be divisible by 64');
const jobs = { film: '32 Vasilisa and Baba Yaga', fps: FPS, width: W, height: H, cut_seconds: +SHOTS.reduce((a, s) => a + s.cut, 0).toFixed(1), sheets, keyframes, clips };
const out = path.join(here, '../render/jobs.json'); fs.mkdirSync(path.dirname(out), { recursive: true }); fs.writeFileSync(out, JSON.stringify(jobs, null, 1));
console.log(`jobs.json: ${sheets.length} sheets, ${keyframes.length} first frames, ${clips.length} clips (${clips.filter(c => c.proof).length} proof), ${jobs.cut_seconds} s`);
