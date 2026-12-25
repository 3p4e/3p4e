# From exact 3D to AI video: one merged method (25 Dec 2026)
Question from the owner: AI models draw the planetary gearbox and ATP synthase wrongly. How do we fix that, and do we feed only Blender keyframes?

## 1. Answer
**No, keyframes alone are the weakest option.** They fix the first and last picture and leave the middle free. Our LTX clip had exact Blender keyframes and still changed the number of planet gears, melted teeth and invented a disc.
Use three layers instead:
1. **Whole moving guide** from Blender, one picture per frame: it tells the model where everything is at every moment.
2. **Two or three repainted keyframes** (first, last, middle if the look drifts): they carry material and light.
3. **The real Blender object laid back on top** wherever a part must be exact. No published model guarantees the shape, so this layer is the only guarantee.
If the object fills the frame, skip the AI video model: finish in Blender, and use AI only for the background picture.

## 2. Evidence
| Finding | Source | Weight |
|---|---|---|
| 14 image-to-video models on 1,357 mechanical assemblies: best human score 2.91 of 5; errors grow with the number of coupled parts; good looks did not predict correct mechanics | MechVerse [1] | strong and close to our case; no model there had a per-frame guide |
| No tested image model reached 50 % when asked for an exact number of things; better prompts did not help | T2ICountBench [2] | good; older models |
| Rendered video to realistic video: repainted first and last frame plus **edges** in between beat depth. Repainting a frame every 0.5 s caused flicker | RealMaster [3] | authors test their own method, on game footage |
| Wan 2.2 with a depth guide follows an animated Blender mesh roughly; richer guides (tracking, position, normals) follow it better | DAR [4] | authors test their own method; no weights found |
| Exact first + last frame, no guide: 48 % of the true part edges in the right place; the true film reaches 93 % | our own test, `geometry_check.py` | one clip, LTX-2.5 distilled. The number mixes wrong shape with wrong timing, because nothing told the model when to move; the missing gear and melted teeth were seen by eye |
Nobody has published a part count for a guided model, or any test on ATP synthase. That is what our test must show.

## 3. Which route for which shot
| Shot | Route | AI makes | Blender makes |
|---|---|---|---|
| Gearbox, ATP synthase, client CAD | **A. Protected object** | background, room, atmosphere | object and its shadow, every frame |
| Same, but the object needs a "filmed" look | **B. Guided, then protected** | the whole clip from the guide; kept where `geometry_check.py` passes | the object again wherever it does not pass |
| Car, building, portal, furniture without exact claims | **C. Low-poly guide** | the final picture | low-poly scene, camera path, clay and edge guides |
| Calm product, food, people, atmosphere | **D. Keyframe + text** | everything | nothing |
ATP synthase stays on route A: thousands of small atoms give edges too dense for a video model to follow (our judgement, untested).
Low-poly and wireframe belong to route C. For route A and B the guide comes from the exact model, never from a simplified one.

## 4. What each guide is for (`render/blender/passes.py`)
| Guide | Shows | Feed to |
|---|---|---|
| `clay` | form, camera, motion | LTX-2.5 Layout-To-Render, strength 1.0 |
| `edges` (clean line drawing, our "wireframe") | teeth, holes, part borders | Wan 2.2 VACE-Fun, Cosmos3-Nano; image ControlNets |
| `depth` | distance | Cosmos3-Nano next to edges; weaker alone, because teeth hardly differ in depth |
| `normal` | surface direction | no adapter we would use takes it now; it feeds our edge maker |
| `id` | one colour per part | masks and the check, not a model |
| `object` | finished object + shadow on transparent | the edit: laid over the AI background |
Use clean edges from Blender, not a mesh wireframe with every triangle: the model would draw the triangles.

## 5. Models we may use commercially
**Video**
| Model | Guide | Licence | Use |
|---|---|---|---|
| LTX-2.5 + Layout-To-Render | clay + keyframes at any frame | free under $10M yearly revenue, worldwide; gated; AI disclosure and provenance marks must stay | **first test** |
| Wan 2.2 VACE-Fun A14B | edges, depth, lines, tracks + reference | Apache 2.0 | **second test**; 81 frames at 16 per second |
| Cosmos3-Nano | edges + depth + segments together | OpenMDW 1.1, no territory limit found | third, only if the first two fail |
| LTX-2.3 Union Control | edges, depth, pose | older LTX licence | not proven on 2.5 |
| HunyuanVideo, MiniMax H3 (also its Fun control) | | excludes EU, UK, South Korea (H3 also USA) | **no** for public films |
Wan 2.5 and newer: no official open weights found.

**Images** (repainted keyframes and backgrounds)
| Model | Control | Licence | Use |
|---|---|---|---|
| Qwen-Image-Edit-2511 | the Blender picture + text | Apache 2.0 | **repaint the keyframe.** Work at 1024x1024 or check the shift: one test found edges moved by about 8 pixels through hidden rescaling |
| Qwen-Image-2512 + Fun Union | edges, depth, inpaint | Apache 2.0 | keyframe with a hard shape guide, scale 0.70 to 0.95 |
| Z-Image-Turbo + Fun Union 2.1 | same | Apache 2.0 | faster alternative, 0.65 to 1.00 |
| HiDream-O1-Image, Ming-Image-0.2-Design | no edge or depth control found | MIT | **backgrounds only**, never the mechanism |
| FLUX.2 klein 4B | reference pictures | Apache 2.0 | reserve |
| Qwen-Image-2.1, FLUX.2 dev and klein 9B | | non-commercial or needs a paid licence | **no** |
Licences were read from the official pages by a research agent; this is not legal advice.

## 6. Working order
1. Build the exact scene. Check the numbers first: gears need R = S + 2P and (S + R) / N a whole number (ours: 54 = 18 + 36; 72 / 3 = 24) [5]. Molecules: count the chains against the PDB record.
2. `passes.py` makes the guides, 121 frames at 1280x704 or 1920x1088.
3. Repaint frame 1 and the last frame from the finished Blender picture, not from grey clay. Check them against the edges. Owner approves.
4. Background picture (route A), or guided clip, three seeds (routes B, C).
5. `geometry_check.py` against the true film, then **count the parts by eye**. The check cannot see an added part.
6. Route A and B: lay the `object` layer on top; match colour, grain and light. Add grain and glow to the whole picture at the end so both layers look filmed together.
7. Music bed, outro, gate.

## 7. The test (not run; needs the owner's approval of the spend)
Gearbox shot, 5 s, same keyframes, three seeds each:
| Clip | Setup | Question |
|---|---|---|
| T0 | LTX, first + last frame, no guide | today's failure, same pipeline as T1 |
| T1 | LTX + clay guide + first + last frame | does the guide keep the parts? |
| T2 | Wan VACE-Fun + edges + first frame | are edges better than clay? |
| T3 | Blender object over an AI background | does the safe route look as good? |
- **Pass:** `geometry_check.py` passes, three planet gears in every checked frame, right turning direction, and the owner prefers the look. Otherwise route A is our standard for exact objects.
- **My expectation:** T1 and T2 beat T0 clearly and still fail on teeth; T3 wins. If so, we stop paying for tests on mechanisms.
- **Needed first:** a new Hugging Face token (the present one has expired) with the adapter terms accepted, and a box with 80 to 96 GB. Rough cost $4 to $7 for 3 hours at $1.3 to $2.2 an hour (estimate, no offer checked).

## 8. References
1. Jain R, Patel M, et al. MechVerse: Evaluating Physical Motion Consistency in Video Generation Models. 2026. https://doi.org/10.48550/arXiv.2605.14843
2. Guo X, Huo J, et al. Text-to-Image Diffusion Models Cannot Count, and Prompt Refinement Cannot Help. 2025. https://doi.org/10.48550/arXiv.2503.06884
3. Cohen-Bar D, Sobol I, et al. RealMaster: Lifting Rendered Scenes into Photorealistic Video. 2026. https://doi.org/10.48550/arXiv.2603.23462
4. Chen J, Chen M, et al. Video Models as Native 4D Renderers. 2026. https://doi.org/10.48550/arXiv.2608.00094
5. KHK, Gear Systems, section 17.1. https://khkgears.net
6. Cards: https://huggingface.co/Lightricks/LTX-2.5-22b-IC-LoRA-Layout-To-Render ; https://huggingface.co/alibaba-pai/Wan2.2-VACE-Fun-A14B ; https://huggingface.co/nvidia/Cosmos3-Nano ;
   https://huggingface.co/Qwen/Qwen-Image-Edit-2511 ; https://huggingface.co/alibaba-pai/Qwen-Image-2512-Fun-Controlnet-Union ; https://huggingface.co/alibaba-pai/Z-Image-Turbo-Fun-Controlnet-Union-2.1
7. LTX licence: https://github.com/Lightricks/LTX-2/blob/main/LICENSE-2_x
8. Edge shift test: https://lilting.ch/en/articles/qwen-image-edit-pixel-perfect-referencelatent
For 1 to 4 the abstracts were checked directly; the scores in the table come from the research agents' reading of the papers.
