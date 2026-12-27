# Speech job: "Vasilisa and Baba Yaga" (English voices, then a Macedonian test)

**For:** an AI agent that already has a rented Vast.ai GPU box with VoxCPM2 or similar speech software. **From:** BIG DOGMA · AI STUDIO | MK. **Updated:** 2026-12-26.
**Job A was done by us on 26 Dec 2026** (`box/voice/`); only job B is still open.
This page is complete on its own. You do not need the film or the rest of the repository.

## 1. The job
- **Job A, now:** record 21 short lines in **English** with six different voices, using **VoxCPM2** (owner's choice).
- **Job B, short test:** make three of the lines in **Macedonian** with **MOSS-TTS v1.5**, which already lists the language. The result decides whether Macedonian needs training at all ([training plan](MACEDONIAN_TRAINING.md)).

We already have a finished Macedonian voice track made with Google Gemini. The bar is acting, not just clear words.

## 2. Limits
- Use only the box you were given. Rent nothing else, and ask the owner before stopping or destroying it. No paid APIs, and no Higgsfield.
- Invent the voices from a description or use the model's own voices. **Never clone a real person** (one exception: a recording the owner gives you, from a speaker who agreed to it), and do not clone our Gemini recordings.
- Do not publish or upload the audio anywhere. Hand it to the owner. Never print or save keys or passwords in files.
- Do not change the text. If a line cannot be said well, report it and suggest new words.

## 3. Models
Facts are from the model pages, read on 2026-12-25 and 26. We have run only VoxCPM2 ourselves, not the MOSS models.

| Job | Model | Licence on its page | Notes |
|---|---|---|---|
| A, English | [VoxCPM2](https://huggingface.co/openbmb/VoxCPM2) | Apache 2.0, commercial use allowed | 30 languages, English included, Macedonian not. About 8 GB of GPU memory, 48 kHz, invents voices from a description |
| B, Macedonian | [MOSS-TTS v1.5](https://huggingface.co/OpenMOSS-Team/MOSS-TTS-v1.5) (8B) | Apache 2.0 | Set `language="Macedonian"` |
| B, second try | [MOSS-TTS v1.5 voice acting](https://huggingface.co/laion/moss-tts-v1.5-8b-voice-acting) (8B) | Apache 2.0 | Takes acting directions. Partly trained on output of other speech models and on the Emolia set, so tell the owner before any commercial use |

Do not use [OmniVoice](https://huggingface.co/k2-fsa/OmniVoice) for this: it lists Macedonian, but its model is licensed for non-commercial use only (CC-BY-NC).

## 4. The six voices
| Code | Role | Voice |
|---|---|---|
| N | Storyteller (15 lines) | Woman, warm and mature, unhurried, by the fire, quiet and intimate |
| M | Mother | Woman, weak and tender, close to a whisper, clear words |
| S | Stepmother | Woman, middle-aged, cold and haughty |
| V | Vasilisa | Girl in her mid teens, shy, frightened, polite |
| B | Baba Yaga | Very old woman, low, dry, raspy, amused. Not a cartoon witch |
| T | Tsar | Man, calm, clear, full of wonder |

**Ready voice descriptions for VoxCPM2** (`voice=` in section 6). Make three versions of each: A as written, B with a darker or lighter tone, C older or younger. Send the owner A, B and C for the storyteller and Baba Yaga to choose from.

| Code | Description |
|---|---|
| N | A woman in her fifties, warm dark velvety voice, low pitch, slow and intimate, telling a bedtime story by the fire |
| M | A woman in her thirties, soft thin breathy voice, weak and very tender, slow, almost whispering but every word clear |
| S | A woman in her forties, cold hard bright voice, sharp and haughty, giving an order, no warmth |
| V | A girl of fourteen, light clear high voice, shy and frightened, polite, a little breathless |
| B | A very old woman, low dry cracked raspy voice, slow, amused and dangerous |
| T | A man in his forties, deep round resonant voice, calm, quietly amazed |

**Accent in English:** natural, neutral English for everyone. No fake Russian accent.

**Keep each voice the same.** For each role, first make one clean 5-10 s clip you like. Then use that clip as the reference voice for all lines of that role. This matters most for the storyteller.

## 5. The lines
`max_seconds` is a hard limit set by the picture. Never speed audio up to fit: make another take. The English text has not been timed with a voice yet, so report any line that cannot fit at a calm pace and suggest shorter words.
Job A uses `text_en` for all 21 lines. Job B uses `text_mk` for lines 0, 12 and 16 only.

```json
[
 {"id": 0, "role": "N", "start": 0.9, "max_seconds": 5.6, "text_en": "Once, in snowy Russia, there lived a girl named Vasilisa.", "text_mk": "Си беше еднаш, во снежна Русија, девојче по име Василиса.", "acting": "Opening. Unhurried, inviting"},
 {"id": 1, "role": "N", "start": 7.0, "max_seconds": 3.7, "text_en": "Her dying mother gave her a doll.", "text_mk": "Мајка ѝ, на умирање, ѝ подари кукла.", "acting": "Simple and sad, no drama"},
 {"id": 2, "role": "M", "start": 11.2, "max_seconds": 5.2, "text_en": "When life is hard… talk to her.", "text_mk": "Кога ќе ти биде тешко… зборувај со неа.", "acting": "Whisper; the listener must still get every word"},
 {"id": 3, "role": "N", "start": 20.6, "max_seconds": 6.9, "text_en": "Then came a stepmother, with two daughters. And not one warm word.", "text_mk": "Дојде маќеа со две ќерки. И ниту еден топол збор.", "acting": "Last sentence colder, after a short pause"},
 {"id": 4, "role": "N", "start": 28.0, "max_seconds": 3.0, "text_en": "All the work fell on Vasilisa.", "text_mk": "Целата работа падна на Василиса.", "acting": "Flat, tired"},
 {"id": 5, "role": "N", "start": 33.7, "max_seconds": 6.2, "text_en": "When her father went away, they moved beside the dark forest.", "text_mk": "А кога таткото замина на пат, се преселија крај темната шума.", "acting": "A shadow enters the voice"},
 {"id": 6, "role": "N", "start": 40.8, "max_seconds": 3.4, "text_en": "There lived Baba Yaga.", "text_mk": "Таму живееше Баба Јага.", "acting": "Slow, quiet, ominous"},
 {"id": 7, "role": "N", "start": 47.8, "max_seconds": 5.2, "text_en": "One night, the stepmother put out the fire. On purpose.", "text_mk": "Една ноќ, маќеата намерно го згасна огнот.", "acting": "Quiet menace; 'On purpose' after a pause"},
 {"id": 8, "role": "S", "start": 54.6, "max_seconds": 3.2, "text_en": "Go into the forest. Bring fire!", "text_mk": "Оди во шумата. Донеси оган!", "acting": "A cold order"},
 {"id": 9, "role": "N", "start": 61.6, "max_seconds": 5.6, "text_en": "Vasilisa set out alone… with only her doll.", "text_mk": "Василиса тргна сама… само со куклата.", "acting": "Lonely; small pause before 'with only'"},
 {"id": 10, "role": "N", "start": 70.6, "max_seconds": 3.4, "text_en": "A hut on chicken legs.", "text_mk": "Куќа на кокошкини нозе.", "acting": "Wonder and fear"},
 {"id": 11, "role": "V", "start": 91.4, "max_seconds": 2.8, "text_en": "Grandmother… I came for fire.", "text_mk": "Бабо… дојдов за оган.", "acting": "Frightened but polite; small pause after 'Grandmother'"},
 {"id": 12, "role": "B", "start": 94.5, "max_seconds": 2.95, "text_en": "First, work. Then, fire.", "text_mk": "Прво работи. Потоа оган.", "acting": "Dry, amused; clear pause between the two sentences"},
 {"id": 13, "role": "N", "start": 97.7, "max_seconds": 6.0, "text_en": "She swept, she cooked. And at night, the doll helped her.", "text_mk": "Метеше, готвеше. А ноќе куклата ѝ помагаше.", "acting": "Warmer on the second sentence"},
 {"id": 14, "role": "N", "start": 107.6, "max_seconds": 2.7, "text_en": "Everything was done.", "text_mk": "Сѐ беше сторено.", "acting": "Relief"},
 {"id": 15, "role": "B", "start": 117.6, "max_seconds": 2.8, "text_en": "Take your fire.", "text_mk": "Земи го твојот оган.", "acting": "Short, grudging"},
 {"id": 16, "role": "N", "start": 124.8, "max_seconds": 2.6, "text_en": "At home, the stepmother was waiting.", "text_mk": "Дома ја чекаше маќеата.", "acting": "Quiet threat"},
 {"id": 17, "role": "N", "start": 139.0, "max_seconds": 7.0, "text_en": "In the great city, an old seamstress took her in.", "text_mk": "Во големиот град ја прибра една стара шивачка.", "acting": "Warm, hope returns"},
 {"id": 18, "role": "N", "start": 146.9, "max_seconds": 5.4, "text_en": "With needle and gold, Vasilisa embroidered a bird.", "text_mk": "Со игла и злато, Василиса извезе птица.", "acting": "Admiration"},
 {"id": 19, "role": "T", "start": 158.5, "max_seconds": 1.4, "text_en": "Who made this?", "text_mk": "Кој го извезе ова?", "acting": "Amazed, clear, not loud"},
 {"id": 20, "role": "N", "start": 165.6, "max_seconds": 6.0, "text_en": "Vasilisa became the tsaritsa. And the doll… was always with her.", "text_mk": "Василиса стана царица. А куклата… секогаш беше со неа.", "acting": "Closing. Pause before 'was always', tender"}
]
```

**Names in English:** Vasilisa = va-see-LEE-sa. Baba Yaga = BAH-bah yah-GAH. Tsaritsa = tsa-REET-sa. If a name comes out wrong, respell it in the text you send and note that in the report.

**Macedonian pronunciation (Job B)**
- Stress is on the third syllable from the end, or on the first syllable in shorter words: Ва**си**лиса (not Васи**ли**са as in Russian), ма**ќе**ата.
- Vowels are never reduced: an unstressed "о" stays "о".
- ќ is one soft sound, not "кт" or "т". Our own takes failed on "маќеата" (heard as "макетата").
- If the model stumbles on accented letters, send "и" for "ѝ" and "се" for "сѐ". They sound the same.

## 6. How to make them
Starting point for VoxCPM2, adapted from its model page. **This exact code is not tested by us.** Install: `pip install voxcpm` (Python 3.10+, PyTorch 2.5+, CUDA 12+).

```python
from voxcpm import VoxCPM
import soundfile as sf, torch
model = VoxCPM.from_pretrained("openbmb/VoxCPM2", load_denoiser=False)

def say(text, out, voice=None, acting=None, ref=None, ref_words=None, seed=1):
    """voice: description that invents a voice (no ref). ref: reference clip of the role; acting: directions for this line.
    ref_words: exact words of the ref clip; holds the voice best, then leave acting out."""
    torch.manual_seed(seed)                            # generate() has no seed option in version 2.0.3
    hint = (None if ref_words else acting) if ref else voice
    kw = {"reference_wav_path": ref} if ref else {}
    if ref_words: kw.update(prompt_wav_path=ref, prompt_text=ref_words)
    wav = model.generate(text=(f"({hint})" if hint else "") + text, cfg_value=2.0, inference_timesteps=10, **kw)
    sf.write(out, wav, model.tts_model.sample_rate)

# 1. invent the storyteller, make several, keep the best as her reference
N = "A mature woman, warm low voice, unhurried storyteller by the fire, quiet and intimate"
say("Once, in snowy Russia, there lived a girl named Vasilisa.", "ref_N.wav", voice=N)
# 2. every storyteller line with that same voice
say("At home, the stepmother was waiting.", "16_take1.wav", ref="ref_N.wav", acting="slow, quiet threat, every word distinct")
```
**Learned in our own VoxCPM2 test (25 Dec 2026):**
- A description gives a different voice every time. The saved clip is the voice: level it first (peak about 0.7), because a quiet clip makes every later line quiet.
- The clip **plus its exact words** (`ref_words`) kept the voice most alike (0.78-0.84 against 0.69-0.75 for the clip alone). Use it for the storyteller; use the clip with `acting` only where a line needs a special mood.
- In Macedonian VoxCPM2 failed: 31-34% wrong words. That is why job B uses another model.

Directions go in round brackets in front of the text. Check that they are not read aloud. The model page says results change from run to run, so make several takes.

1. **Voices first:** send the owner the versions of the storyteller and Baba Yaga (section 4) and wait for the choice.
2. Make 4-6 takes of every line.
3. Trim, level and convert each take (tested by us):
```bash
T=silenceremove=start_periods=1:start_threshold=-45dB
ffmpeg -y -i take.wav -af "$T,areverse,$T,areverse,loudnorm=I=-19:TP=-2:LRA=11,aresample=48000" -ac 1 -c:a pcm_s16le 00_N.wav
```
4. **Check the words:** transcribe every take at least 3 times, or with 2 different speech recognisers, and compare with the text. Ignore case and punctuation. English: [Whisper large-v3](https://huggingface.co/openai/whisper-large-v3). Macedonian: [Vezilka Whisper](https://huggingface.co/vezilka-ai/vezilka-whisper-large-v3-turbo-mk-lora), made for the language in Skopje. Repeat the check with wind or soft music about 15 dB below the voice, because that is where our takes failed.
5. Keep the take with the best acting among those that fit `max_seconds` and pass the word check.

## 7. What to hand back
One zip for the owner:
- `en/00_N.wav` to `en/20_N.wav`: line number, role code; 48 kHz, mono, 16-bit, about -19 LUFS, no music, no echo, no long silence at the ends.
- `en/picked.json`: `{"0": {"file": "00_N.wav", "dur": 4.90}, "1": {...}}`. Our mixer reads this format.
- `mk_test/`: the three Macedonian lines, 4 takes each, with the model name in the file name.
- `voices/`: the reference clip of each role, so lines can be re-recorded later in the same voice.
- `report.md`: models and exact versions, **their licences**, settings and seeds, GPU hours used, and a table with length and word-check score per line. List weak lines openly.

**Say what you could not check.** A transcription proves the words are clear. It does not prove that the acting or the accent is good: only the owner can judge that.

## 8. Done when
- [ ] 21 English files, each within `max_seconds`, none sped up
- [ ] Every line understood in all word checks, also with background sound
- [ ] The storyteller sounds like one person in all 15 lines
- [ ] Three Macedonian test lines delivered, whatever the result
- [ ] Nothing published, nothing extra rented, no training started
