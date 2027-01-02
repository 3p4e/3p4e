# SANA-Video 2.5 (NVIDIA), research of 31 Dec 2026

Sources: owner-pasted transcript of https://www.youtube.com/watch?v=Fk5kIYsPC84 [V, minute], NVIDIA model card [C] https://huggingface.co/Efficient-Large-Model/SANA-Video_2.5,
NVIDIA documentation [D] https://nvlabs.github.io/Sana/docs/sana_video25/, paper [P] https://arxiv.org/html/2611.37711v1. The video was not watched, only its transcript read. Nothing was run by us.

## Decision
Not for the dragon and not for finished films. No paid test proposed. Reopen only if the licence conflict below is settled and we need very fast drafts that LTX-2.5 distilled cannot give.

## What it is
16B open model, picture and sound together, 1344x768, 5 to 15 s. Two versions: base (30 to 40 steps) and few-step (4 or 8 steps), the second one trained with MiniMax H3 as teacher [C, P].

## Licence: NVIDIA's own pages disagree
| Part | Model card [C] | Documentation [D] |
|---|---|---|
| Base weights | Apache 2.0 | no H3 limit stated |
| Few-step weights (the fast ones) | Apache 2.0 | MiniMax H3 Community License |
| Sound decoder | "third-party components keep their own licenses" | MiniMax H3 licence |

Rule: until NVIDIA clears this up in writing, treat the **few-step model and every clip from it as H3 material** (section 6 of the standard practice: territory limits, no open YouTube, never on bigdogma.tech).
The base model without the sound decoder looks clean, but it loses the speed that makes SANA interesting.

## Claims checked
| Claim | Finding |
|---|---|
| "139 times faster than H3" (V 0:00) | Not found in the card, documentation or paper. NVIDIA's figure is about 45 times: 2.9 s against 129 s at 50 steps, on a GB200 data-centre chip [C, P]. |
| Speed at home (V 3:04 to 3:46) | 5 s clip on an RTX 5090: 25 s (4 steps), 41 s (8 steps); H3 with a 4-step LoRA 55 s. About 2 times faster than what people really use. |
| Quality (V 4:38) | One person's blind test, 20 pairs: H3 14, SANA 5, one tie. Weak at action shots (5:36), written text (5:21), two speakers (6:24). Good light, simple talking heads. |
| NVIDIA's scores [C] | SANA few-step beats LTX-2.5 distilled on automatic scores (HPSv3 10.18 against 8.61). These are the maker's own numbers and contradict the blind test's direction against H3 (H3 9.13). |
| Against LTX-2.5 distilled [C; the 20.8 s: P, section 5.4] | 5 s clip at 8 steps: 5.0 s against 5.3 s, about level. 15 s clip: 14.7 s against 20.8 s, 1.4 times faster (the maker's own figures, on a GB200). |
| Start picture | The paper says first and last frames are supported [P 2]; the model card shows no such example. Not proven for us. |

## What we take from it
1. **Judge clips in motion.** SANA's anime shot was the best still and lost in motion on both seeds (V 6:06). Our 8-pictures-per-second check stays; a contact sheet alone never decides.
2. **Compare models blind:** same prompt, same seeds, same length, order shuffled, choose before looking at the key (V 2:46). At least two seeds per prompt.
3. **Automatic scores do not replace a blind look.**
4. **Ask "faster than what, on which card?"** Fixed work (reading the prompt, decoding) took about 10 s of every clip here (V 3:59), so step savings never carry over in full.
5. Few-step versions: 20 or 40 steps of H3 were not clearly better than 4 (V 7:32). One look by one person; test before assuming it for LTX.
6. A distilled model can inherit its teacher's licence. Check the licence of the teacher as well.
