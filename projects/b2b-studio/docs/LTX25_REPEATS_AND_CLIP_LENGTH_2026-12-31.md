# LTX-2.5: repeated lines, repeated actions, doubled characters (31 Dec 2026)

Sources: owner-pasted transcript of https://www.youtube.com/watch?v=r_9dq5kt01w (channel name as spoken: Stuubzzz) [V, minute]; Lightricks prompting guide https://docs.ltx.io/open-source-model/usage-guides/prompting-guide [G];
ComfyUI source, node `LTXVDurationPredictor` in `comfy_extras/nodes_lt.py`, commit 77a66bf [N]. The video was not watched, only its transcript read. One maker, 44 clips, distilled model and a fine-tune; we use the full model. Nothing re-tested by us yet.

## Findings
| Problem | What was tried | Result |
|---|---|---|
| A line is spoken twice (V 0:19) | clip set to almost 6 s for a line of 1.5 s | 11 of 12 repeated |
| | length chosen by the Duration Predictor (V 2:58) | 4 of 12 |
| | a silence written into the prompt (V 3:35) | 12 of 12, worse |
| | own voice file on the timeline, "use custom audio" on, "inpaint audio" off (V 5:05 to 6:50) | 0 of 15 |
| Doubled character (V 7:30) | start from a picture instead of text only | 0 of 12 in clips that began from a picture; the baker still doubled in 2 of 4 |

The maker says Lightricks' guide explains the repeats. It does not mention repeats: it says that the predictor sizes the clip to the action described and adds no pause that was not prompted [G, Length]. "Extra seconds are filled by playing the scene again" is the maker's reading, and a plausible one.
The guide also advises writing pauses into the prompt [G]; for speech this test found the opposite. Follow the test for speech until we have our own.

## What changes for us
1. **Clip length follows the action.** Count the beats and give each its natural time. Do not order extra seconds "to be safe": cut from two seeds instead. This matches our own dragon result (3 to 4 s, one or two actions).
2. **Use the predictor as a free second opinion** before a paid round: file `model_patches/ltx-2.5-duration-head-bf16.safetensors` in Lightricks/LTX-2.5, under 4 MB (V 2:37). Limits: it gives one number from the text alone and never sees the start picture. It is a ComfyUI node; our dragon runner uses Lightricks' own scripts, so run it separately.
3. **Hypothesis, not proven:** the hanging in the air and the extra wing beats in our dragon clips may partly be spare time. Test in the next approved LTX round: same picture and seed, our length against the predicted length.
4. **People or creatures in a shot: always a start picture.** Already our rule; now with a count.
5. **Speech only on customer request** (rule 3 of the film delivery rules). When asked: make the voice first (`SYNTHETIC_VOICES_VOXCPM_2026-12-25.md`), drive the mouth with it, generated audio off. This confirms our route (`batch_a2v.py`). No room sound comes with it, so add it in the edit.
6. **QA:** look for a second copy of the subject and for an action that plays twice.
