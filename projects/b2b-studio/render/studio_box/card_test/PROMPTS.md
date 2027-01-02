# Six New Year cards: picture prompts for Grok or Gemini, then MAGI-2

Written 2 Jan 2027. Not rendered yet. One start picture per card is enough: our MAGI-2 preview pack takes **one** start picture and no last picture.

## How to use
1. Open a new chat (Grok or Gemini). Attach the previz picture `<card>_start.jpg`, paste the prompt, ask for 9:16.
2. Make 4 versions, keep the one that passes the check line.
3. Save the biggest size. `finish.sh prep picture.png card_<card>.jpg` cuts it to 4:7. From a 9:16 picture that takes off less than 1% at the top and at the bottom.
4. All lettering is added in the edit. The only figures in the picture are the year numbers.

Add this to the end of **every** prompt:

> Use the attached picture only as the layout: same camera position, same places and sizes of everything. Replace its simple 3D look with a real photograph: real materials, real light, natural imperfections, film still from a big-budget movie, shot on a 35 mm cinema lens, deep focus. Vertical 9:16. Keep the top 17% and the bottom 12% of the picture calm and dark, with room for lettering added later. The year numbers are the only text in the picture.

## 1. sun
> A strong man in his forties with a red knitted cap, short beard and long brown wool coat hauls a thick rope over his right shoulder, facing the camera, leaning his whole weight forward, one boot dug into deep snow. Full body, about a quarter of the picture height, in the middle. The tight rope runs back from his shoulder, up and over a dark hill behind him. On top of the hill stand four dark stone numbers "2027" in one row, as tall as towers, filling most of the picture width. It is deep blue night just before dawn; behind the base of the numbers a strong orange glow begins. Blue snow in the foreground, a few stars.

Check: 2027 exact, one rope, rope reaches the hill, man faces us.

## 2. leap
> Side view at night. Two tall square stone pillars rise out of a deep misty gorge, with a wide gap between them. The left pillar has "20" and below it "26" carved deep into the stone; the right pillar has "20" and below it "27" carved in the same way. Snow on top of both. On the left pillar stands a strong black horse facing right, ready to run, with a rider in a deep red coat, dark cap and short red cape. A huge full moon hangs low behind the gap. Silver-blue moonlight.

Check: 20/26 left, 20/27 right, the whole horse is in the picture with four legs, faces right.

## 3. dragon
> A huge wall of clear blue ice fills the picture from the snowy ground to the top, with long icicles above. Frozen deep inside the ice, clearly readable as dark bronze shapes, are four giant numbers in two rows: "20" above, "27" below. In the lower left corner, in front of the ice, stands a large dragon seen from behind and the side, head raised towards the ice: midnight blue scales, golden belly plates, violet wing skin, slim golden horns. Its head reaches just below the numbers. Cold blue light, fine mist over the snow.

Check: 20 above 27 readable through the ice, one head, two wings.

## 4. train
> Low camera between two railway rails, looking straight along the track through a deep snow cutting on a clear winter night, snow-covered fir trees on both sides, stars. In the middle distance a chest-high bank of packed snow lies right across the track. Close behind it, coming straight at us, an old black steam locomotive with a round brass-edged front, one bright headlight, and below the headlight a red plate with the golden number "2027". The headlight throws a warm glow over the snow bank and along the rails. White steam above the chimney.

Here the locomotive should be **larger and closer than in the previz**, so the plate can be read in the start picture.

Check: 2027 on the plate, one track, the snow bank lies in front of the train.

## 5. space
> High above the Earth, giant brushed grey metal numbers float upright in two rows: "20" above, "26" below, filling most of the picture. An astronaut in a white space suit with red arm bands, about half as tall as one number, floats in front of the 6 with both hands against it, seen from behind. At the lower right floats a single golden metal number "7" of the same size, slightly tilted, fully inside the picture. Below, the curved blue Earth at night with city lights and a thin blue line of atmosphere. Hard sunlight from the upper left, deep black sky.

Check: 20 above 26, one whole golden 7, one astronaut.

## 6. whale
> A calm dark winter sea at blue dusk, snowy mountains far away. In the lower half, on a flat ice floe, stand four numbers "2027" in one row, carved from clear ice, each about four metres high, filling most of the picture width with a small margin at both sides. Just behind the numbers the water bulges and the dark wet head of a humpback whale begins to break the surface, pointing straight up. Small ice floes around. The upper half is wide, empty evening sky.

Check: 2027 exact with a margin, whale behind the numbers, empty sky above.

## Optional second picture (end of the card)
MAGI-2 cannot use it here. It is for judging the take, or for a model that takes a first and a last picture. In the same chat, with the approved start picture attached:

| Card | Ask for |
|---|---|
| sun | Same picture, now full golden sunrise. The whole enormous sun hangs above the numbers, the man stands upright and smiles with closed lips, rope still over his shoulder. |
| leap | Same picture at warm dawn. The left pillar is gone, only dust below. Horse and rider stand on the right pillar, the rider raises one arm, the carved numbers 20 over 27 glow gold. |
| dragon | Same picture, the ice is gone. The bronze numbers 20 over 27 glow orange in a dark cave, thin steam, the dragon looks up at them with closed jaws. |
| train | Same picture, the locomotive has stopped about ten metres in front of us, the plate 2027 half as wide as the picture, loose snow on both sides of the track. |
| space | Same picture, all numbers glow gold and read 20 over 27, the grey 6 is gone, the sun rises over the Earth, the astronaut floats in front of the opening of the 0 and waves. |
| whale | Same picture at golden sunrise, calm sea, the ice numbers 2027 glow from inside, a whale tail far behind. |

## On the box (after approval of the spend)
`setup.sh` from `../magi_test`, pictures to `ComfyUI/input/card_<card>.jpg`, `magi_cards.py <card>`, `../sharpen/seedvr2.sh IN OUT`, then `finish.sh card CLIP <card>_text.png OUT.mp4`.
Stop a take at the first prompt fault. Riskiest: space (a digit is exchanged) and whale (start picture shows only the head). Safest: sun and dragon.

## Previz
`previz.html` holds the six scenes (`?s=sun|leap|dragon|train|space|whale`, 300 frames at 25 fps). Put it in a folder with `npm i three @fontsource/oswald` and `dragon.js` from `render/previz`, then `node previz_render.cjs <card> 0 all`.
