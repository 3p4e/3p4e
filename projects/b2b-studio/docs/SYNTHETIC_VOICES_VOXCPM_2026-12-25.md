# Custom synthetic voices for our films: VoxCPM in ComfyUI (25 Dec 2026)
Read from the maker's documentation, repositories and report. **Tested on a rented box the same day: results in section 7.** **Owner, 26 Dec 2026: the six voices are not frozen and are not our set voices for the next videos.** They are test samples. This replaces the approval noted on 25 Dec.
Standing rule unchanged: every film is music only; a voiced version is made only when a customer asks for it.

## 1. Answer
**Yes, it fits, but as an option for spoken customer versions in its listed languages, not for our home market yet.**
- VoxCPM2 creates a new voice from a written description, so no real person is copied. Licence Apache-2.0, commercial use allowed [1, 2].
- It needs about 8 GB of GPU memory and runs in ComfyUI, which our render box already uses [2].
- **Blocker:** its 30 languages include English, German, Greek, Turkish, Polish and Russian. **Macedonian, Albanian, Serbian, Croatian, Slovenian and Bulgarian are not listed** [2]. The maker's guide says 500+ hours of audio to add a language [3]: not a job for us.
  The maker also shows scores for some unlisted languages (Czech, Romanian, Ukrainian) [2], so we tried Macedonian: **it fails** (section 7).

## 2. Which of the three nodes
| Node | VoxCPM2 | New voice from text | Languages | Training in ComfyUI | Licence | Verdict |
|---|---|---|---|---|---|---|
| **ComfyUI_RH_VoxCPM** [4] | yes | **yes** | 30 | yes (repository; the docs page does not list it) | Apache-2.0 | **use this one** |
| ComfyUI-VoxCPM [5] | no, 0.5B and 1.5 | no | Chinese, English | yes | Apache-2.0 | no |
| ComfyUI-VoxCPMTTS [6] | no, 0.5B and 1.5 | no | Chinese, English | no | GPL-3.0 | no |

All three are community projects. The first installs open-ended package versions (`voxcpm`, `funasr`, `transformers`): **give it its own environment**, pinned, so that it cannot break the tested LTX setup.

## 3. How to make a studio voice that stays the same
A description alone gives a different voice each time; the maker says to expect one to three tries [2]. So design once, then freeze:
1. **Design:** 10 to 20 takes of one 10 to 15 s script, from descriptions such as "calm woman around 40, low warm voice, unhurried, close microphone". Never name or describe a real person.
2. **Choose blind** (A, B, C), by ear. The owner decides.
3. **Freeze:** level it first (peak about 0.7): some takes come out almost silent, and a quiet reference makes every later line quiet. Keep the chosen WAV, its exact words, description, seed, model version and checksum. This file is the voice.
4. **Reuse:** every line is made with that file **and its exact words** (Ultimate Cloning, `prompt_wav_path` + `prompt_text` + `reference_wav_path`), one or two sentences at a time; long text gets unstable [7]. Start at guidance 2.0, 10 steps; lower guidance to 1.5-1.6 if it buzzes.
5. **Only if the voice still drifts:** train a small LoRA on 5 to 50 clips of our own synthetic voice, about 20 GB of GPU memory (maker's estimate) [3].

**No fixed cast (owner, 26 Dec 2026).** When a customer asks for speech, choose the voice for that film: design new ones or offer others. Section 3 only keeps one voice steady inside that film.

## 4. Where it joins the film
| Use | Route | State |
|---|---|---|
| Narrator over pictures | voice lines first, cut the film to them, music lowered under the voice, −16 LUFS | simple; recommended start |
| Person speaking on camera | voice line -> LTX-2.5 audio-to-video, which moves the mouth to our sound (`projects/park-god/pipeline/batch_a2v.py`) | works with VoxCPM voices (section 7); use a start picture, because text alone moved the bakery outdoors |
| Dialogue | multi-speaker node, or better one file per line | separate files are easier to repair |

- **Order matters:** speech sets the shot length. Make the voice before the render.
- **Keep three files:** picture + music, voice alone, mix. The music-only version stays the master, so the voice can be removed cleanly. Mixing them for good caused our present clean-up work.
- The gate blocks every film with speech. That is right. A customer version needs its own recorded exception, not a weaker gate.

## 5. Macedonian and the region
- Current choice for client work: Gemini voices, checked by automatic transcription (`MONETIZATION_PLAN_V2.md`). Park God used ElevenLabs. Keep these.
- OmniVoice lists Macedonian, but with 27 hours of data against 2,191 for Bulgarian [8]. We rejected it for poor quality and a non-commercial weights licence. The code is Apache-2.0; that is not the weights licence.
- Designing a voice in VoxCPM2 and letting another model speak Macedonian with it does not solve this: OmniVoice says that the accent of the reference carries over [8].

## 6. Rules
- Synthetic voices only. Copying a real voice needs that person's written consent for this use. The maker forbids impersonation and advises marking AI content [2].
- EU AI Act, Article 50: providers mark synthetic audio, and deployers disclose deepfakes [9]. Keep our AI line in the outro and say "synthetic voice" in voiced versions. Check the current application dates with a lawyer; amendments are in progress.
- "Apache-2.0" covers the model. It does not prove that no real voice resembles ours.

## 7. Test, 25 Dec 2026
RTX 6000 Ada in Taiwan, 40 minutes, **$0.62** of the approved $1; box destroyed. Kit: `render/studio_box/voice_test/`; every score: `results_2026-12-25.json` there.

| Test | Result | State |
|---|---|---|
| 1. A voice fit for a paid film | six voices, three takes each | **no voice chosen** (owner, 26 Dec) |
| 2. Same person in 10 lines | see the table below | numbers good, but the owner says the voices are not frozen (26 Dec): **open** |
| 3. Words match the script | 140 English lines: no wrong word, brand, price or date | **pass** |
| 4. Macedonian | same ten sentences, same transcriber [11]: Gemini 9% word errors, VoxCPM2 31% and 34% | **fail: keep Gemini** |
| 5. Speaking close-up | LTX-2.5 with our voice file: mouth moves with the words, natural skin; 200 to 228 s per 5 to 6 s clip, with the card shared | looks right in stills; timing not confirmed by the owner |

**How to hold one voice.** Similarity to the frozen reference (speaker recognition, ECAPA [10]; higher = more alike, average over ten lines):

| Method | Similarity |
|---|---|
| Description only, new each time (A, B) | 0.26 to 0.35 |
| Frozen reference | 0.69 to 0.75 |
| **Frozen reference + its exact words** | **0.78 to 0.84** |

- Three takes of the same description scored only 0.11 to 0.64 against each other: **a description is not a voice, the frozen file is.**
- Two designed men can sound related: B and D score 0.55, D and F 0.50. For a dialogue choose voices that are far apart.
- Listed languages: German and Greek without an error, Turkish one wrong word in four lines (two voices, two lines each: a small sample).
- Speed: about 0.45 s of work per second of speech; 7.7 GB of memory.
- The ComfyUI node made a designed and a cloned line on our pinned ComfyUI v0.46, in its own environment.

**Limits.** The transcriber can guess a badly spoken word from the context, so "no wrong word" is not proof of good diction. Similarity numbers do not measure beauty or naturalness. The baker clip uses an earlier, unlevelled take of voice A.

**What went wrong, so that nobody repeats it**
- The README shows `seed=` in `generate()`; version 2.0.3 has no such option. Set `torch.manual_seed` first.
- faster-whisper's file reader fails with the newest PyAV: pass samples, not a file name.
- LTX, VoxCPM2 and the transcriber together ran out of memory on 48 GB. Voices first, then the film.
- Package downloads timed out next to the 38 GB model download: long timeout and retries.

**Listening page:** the owner has it as one offline file. Macedonian samples are blind; key: X = VoxCPM2 voice B, Y = Gemini, Z = VoxCPM2 voice A.
**The six test voices are not in this public repository,** because anyone could reuse them. The owner has them as a ZIP with checksums; copy it to our own storage.

## 8. References
Web pages and preprints have no page numbers for these points; sections are named. Read 25 Dec 2026.
1. Zhou Y, Zeng G, Liu X, et al. *VoxCPM2 Technical Report.* 2026. Abstract. https://doi.org/10.48550/arXiv.2606.06928
2. OpenBMB. *VoxCPM*, README (features, model table, benchmarks, Risks and Limitations). https://github.com/OpenBMB/VoxCPM
3. OpenBMB. *Fine-Tuning Guide*, "Choosing your path". https://voxcpm.readthedocs.io/en/latest/finetuning/finetune.html
4. https://voxcpm.readthedocs.io/en/latest/integrations/comfyui_rh_voxcpm.html ; https://github.com/HM-RunningHub/ComfyUI_RH_VoxCPM
5. https://voxcpm.readthedocs.io/en/latest/integrations/comfyui_voxcpm.html ; https://github.com/wildminder/ComfyUI-VoxCPM
6. https://voxcpm.readthedocs.io/en/latest/integrations/comfyui_voxcpmtts.html ; https://github.com/1038lab/ComfyUI-VoxCPMTTS
7. OpenBMB. *Usage Guide*, "Keeping a consistent voice", "Quality Tuning", "Long text". https://voxcpm.readthedocs.io/en/latest/usage_guide.html
8. Zhu H, Ye L, Kang W, et al. *OmniVoice.* 2026. https://doi.org/10.48550/arXiv.2604.00688 ; README and `docs/languages.md`: https://github.com/k2-fsa/OmniVoice
9. Regulation (EU) 2024/1689, Article 50. https://eur-lex.europa.eu/eli/reg/2024/1689/oj
10. Desplanques B, Thienpondt J, Demuynck K. ECAPA-TDNN: Emphasized Channel Attention, Propagation and Aggregation in TDNN Based Speaker Verification. *Interspeech 2020*, pp. 3830-3834. https://doi.org/10.21437/Interspeech.2020-2650
11. Radford A, Kim JW, Xu T, et al. *Robust Speech Recognition via Large-Scale Weak Supervision* (Whisper, our transcriber: large-v3). 2022. https://doi.org/10.48550/arXiv.2212.04356
