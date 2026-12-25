# Custom synthetic voices for our films: VoxCPM in ComfyUI (25 Dec 2026)
Read from the maker's documentation, repositories and report. **Nothing was installed or listened to.** Quality figures are the maker's own.
Standing rule unchanged: every film is music only; a voiced version is made only when a customer asks for it.

## 1. Answer
**Yes, it fits, but as an option for spoken customer versions in its listed languages, not for our home market yet.**
- VoxCPM2 creates a new voice from a written description, so no real person is copied. Licence Apache-2.0, commercial use allowed [1, 2].
- It needs about 8 GB of GPU memory and runs in ComfyUI, which our render box already uses [2].
- **Blocker:** its 30 languages include English, German, Greek, Turkish, Polish and Russian. **Macedonian, Albanian, Serbian, Croatian, Slovenian and Bulgarian are not listed** [2]. The maker's guide says 500+ hours of audio to add a language [3]: not a job for us.
  The maker also shows scores for some unlisted languages (Czech, Romanian, Ukrainian) [2], so a short Macedonian try-out is worth a few cents. Expect an accent until a native speaker says otherwise.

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
3. **Freeze:** keep the chosen WAV, its exact words, description, seed, model version and checksum. This file is the voice.
4. **Reuse:** every line is made with that file as reference (Controllable Cloning), one or two sentences at a time; long text gets unstable [7]. Start at guidance 2.0, 10 steps; lower guidance to 1.5-1.6 if it buzzes.
5. **Only if the voice still drifts:** train a small LoRA on 5 to 50 clips of our own synthetic voice, about 20 GB of GPU memory (maker's estimate) [3].

## 4. Where it joins the film
| Use | Route | State |
|---|---|---|
| Narrator over pictures | voice lines first, cut the film to them, music lowered under the voice, −16 LUFS | simple; recommended start |
| Person speaking on camera | voice line -> LTX-2.5 audio-to-video, which moves the mouth to our sound (`projects/park-god/pipeline/batch_a2v.py`) | our pipeline ran on Park God with other voices; not tried with VoxCPM |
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

## 7. Test before we offer it
One short rental, stop at $1 (our estimate). Pass = all of these:
1. English: 6 designed voices, 3 lines each. One voice that the owner would put in a paid film.
2. The frozen voice reads 10 lines and sounds like the same person in all 10, judged blind.
3. Transcription matches the script, including brand names, numbers and prices.
4. Macedonian: 5 sentences, native listener. Fail = keep Gemini.
5. One close-up with lip movement from the frozen voice.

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
