# Speech job: "Vasilisa and Baba Yaga" (Macedonian voices)

**For:** an AI agent that already has a rented Vast.ai GPU box with speech generation software. **From:** BIG DOGMA · AI STUDIO | MK. **Written:** 2026-12-25.
This page is complete on its own. You do not need the film or the rest of the repository.

## 1. The job
Record 21 short lines in **Macedonian** (`mk`, Cyrillic, standard language) with six different voices, using **open models on the box you already have**.
We already have a finished voice track made with Google Gemini. Yours is a trial: the owner will compare the two and choose. So the bar is acting and a native-sounding accent, not just clear words.

**Deliver:** 21 WAV files, one `picked.json`, one short report (section 7).

## 2. Limits
- Use only the box you were given. Rent nothing else, and ask the owner before stopping or destroying it. No paid APIs, and no Higgsfield.
- Invent the voices from a description or use the model's own voices. **Never clone a real person** (one exception: a recording the owner gives you, from a speaker who agreed to it), and do not clone our Gemini recordings.
- Do not publish or upload the audio anywhere. Hand it to the owner. Never print or save keys or passwords in files.
- Do not change the text. If a line cannot be said well, report it and suggest new words.

## 3. Which model: VoxCPM2 first (owner's choice)
**[VoxCPM2](https://huggingface.co/openbmb/VoxCPM2)**: Apache 2.0, commercial use allowed, about 8 GB of GPU memory, 48 kHz sound, invents voices from a description and takes acting directions.

**Main risk: Macedonian is not one of its 30 official languages.** Its makers say you may test other languages directly. Expect a Russian accent, since Russian is the only Slavic language written in Cyrillic on its list. Do not try to teach it Macedonian: its guide asks for 500+ hours of recordings for a new language.

**So test before you work.** Make lines 0, 12 and 16 (4 takes each), check them as in section 6, and send them to the owner:
- **Sounds Macedonian:** make all 21 lines with VoxCPM2.
- **Words wrong or accent clearly foreign:** stop, say so, and make the same three lines with MOSS-TTS below. Do not hand over 21 lines with a foreign accent.

Fallback models that do list Macedonian. We have **not** run any model on this page ourselves; facts are from their own pages, read on 2026-12-25.

| Model | Licence on its page | Notes |
|---|---|---|
| [MOSS-TTS v1.5](https://huggingface.co/OpenMOSS-Team/MOSS-TTS-v1.5) (8B) | Apache 2.0 | **First fallback.** Set `language="Macedonian"`. Has `[pause 0.4s]` tags and length control |
| [MOSS-TTS v1.5 voice acting](https://huggingface.co/laion/moss-tts-v1.5-8b-voice-acting) (8B) | Apache 2.0 | Tuned for acting, takes an `instruction`. Partly trained on output of other speech models and on the Emolia set, so tell the owner before any commercial use |
| [ZONOS3-Small](https://huggingface.co/Zyphra/ZONOS3-Small) | Apache 2.0 | Voice from a description. Big: its page asks for an H100, about 40 GiB (`nvfp4`) or 73 GiB (`q8`) of GPU memory |
| [OmniVoice](https://huggingface.co/k2-fsa/OmniVoice) | Code Apache 2.0, **model CC-BY-NC** | **Trial only: non-commercial.** Copies of it marked "Apache" do not change that |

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

The description sets the voice and the mood. It does not teach the model Macedonian pronunciation, so judge the accent separately.

**Keep each voice the same.** For each role, first make one clean 5-10 s Macedonian clip you like. Then use that clip as the reference voice for all lines of that role. This matters most for the storyteller. A reference clip with a foreign accent passes that accent on, so choose it for the accent first. If no invented voice sounds Macedonian, ask the owner for a 10 s recording of a Macedonian speaker who agrees to it.

## 5. The lines
`max_seconds` is a hard limit set by the picture. `current_seconds` is our Gemini take, a good target. Never speed audio up to fit: make another take.

```json
[
 {"id": 0, "role": "N", "start": 0.9, "max_seconds": 5.6, "current_seconds": 5.22, "text": "Си беше еднаш, во снежна Русија, девојче по име Василиса.", "meaning": "Once, in snowy Russia, there was a girl named Vasilisa.", "acting": "Opening. Unhurried, inviting"},
 {"id": 1, "role": "N", "start": 7.0, "max_seconds": 3.7, "current_seconds": 3.67, "text": "Мајка ѝ, на умирање, ѝ подари кукла.", "meaning": "Her dying mother gave her a doll.", "acting": "Simple and sad, no drama"},
 {"id": 2, "role": "M", "start": 11.2, "max_seconds": 5.2, "current_seconds": 3.25, "text": "Кога ќе ти биде тешко… зборувај со неа.", "meaning": "When times are hard… talk to her.", "acting": "Whisper; the listener must still get every word"},
 {"id": 3, "role": "N", "start": 20.6, "max_seconds": 6.9, "current_seconds": 5.06, "text": "Дојде маќеа со две ќерки. И ниту еден топол збор.", "meaning": "A stepmother came with two daughters. And not one warm word.", "acting": "Second sentence colder, after a short pause"},
 {"id": 4, "role": "N", "start": 28.0, "max_seconds": 3.0, "current_seconds": 2.68, "text": "Целата работа падна на Василиса.", "meaning": "All the work fell on Vasilisa.", "acting": "Flat, tired"},
 {"id": 5, "role": "N", "start": 33.7, "max_seconds": 6.2, "current_seconds": 5.32, "text": "А кога таткото замина на пат, се преселија крај темната шума.", "meaning": "And when the father left on a journey, they moved beside the dark forest.", "acting": "A shadow enters the voice"},
 {"id": 6, "role": "N", "start": 40.8, "max_seconds": 3.4, "current_seconds": 1.89, "text": "Таму живееше Баба Јага.", "meaning": "Baba Yaga lived there.", "acting": "Slow, quiet, ominous"},
 {"id": 7, "role": "N", "start": 47.8, "max_seconds": 5.2, "current_seconds": 4.2, "text": "Една ноќ, маќеата намерно го згасна огнот.", "meaning": "One night the stepmother put out the fire on purpose.", "acting": "Quiet menace; 'намерно' matters"},
 {"id": 8, "role": "S", "start": 54.6, "max_seconds": 3.2, "current_seconds": 2.77, "text": "Оди во шумата. Донеси оган!", "meaning": "Go into the forest. Bring fire!", "acting": "A cold order"},
 {"id": 9, "role": "N", "start": 61.6, "max_seconds": 5.6, "current_seconds": 3.24, "text": "Василиса тргна сама… само со куклата.", "meaning": "Vasilisa set out alone… with only the doll.", "acting": "Lonely; small pause before 'само'"},
 {"id": 10, "role": "N", "start": 70.6, "max_seconds": 3.4, "current_seconds": 1.96, "text": "Куќа на кокошкини нозе.", "meaning": "A house on chicken legs.", "acting": "Wonder and fear"},
 {"id": 11, "role": "V", "start": 91.4, "max_seconds": 2.8, "current_seconds": 2.59, "text": "Бабо… дојдов за оган.", "meaning": "Grandmother… I came for fire.", "acting": "Frightened but polite; small pause after 'Бабо'"},
 {"id": 12, "role": "B", "start": 94.5, "max_seconds": 2.95, "current_seconds": 2.94, "text": "Прво работи. Потоа оган.", "meaning": "First work. Then fire.", "acting": "Dry, amused; clear pause between the two sentences"},
 {"id": 13, "role": "N", "start": 97.7, "max_seconds": 6.0, "current_seconds": 5.89, "text": "Метеше, готвеше. А ноќе куклата ѝ помагаше.", "meaning": "She swept, she cooked. And at night the doll helped her.", "acting": "Warmer on the second sentence"},
 {"id": 14, "role": "N", "start": 107.6, "max_seconds": 2.7, "current_seconds": 2.03, "text": "Сѐ беше сторено.", "meaning": "Everything was done.", "acting": "Relief"},
 {"id": 15, "role": "B", "start": 117.6, "max_seconds": 2.8, "current_seconds": 2.25, "text": "Земи го твојот оган.", "meaning": "Take your fire.", "acting": "Short, grudging"},
 {"id": 16, "role": "N", "start": 124.8, "max_seconds": 2.6, "current_seconds": 2.58, "text": "Дома ја чекаше маќеата.", "meaning": "At home the stepmother was waiting.", "acting": "Quiet threat; 'маќеата' must be crystal clear"},
 {"id": 17, "role": "N", "start": 139.0, "max_seconds": 7.0, "current_seconds": 3.92, "text": "Во големиот град ја прибра една стара шивачка.", "meaning": "In the great city an old seamstress took her in.", "acting": "Warm, hope returns"},
 {"id": 18, "role": "N", "start": 146.9, "max_seconds": 5.4, "current_seconds": 3.7, "text": "Со игла и злато, Василиса извезе птица.", "meaning": "With needle and gold, Vasilisa embroidered a bird.", "acting": "Admiration"},
 {"id": 19, "role": "T", "start": 158.5, "max_seconds": 1.4, "current_seconds": 1.32, "text": "Кој го извезе ова?", "meaning": "Who made this?", "acting": "Amazed, clear, not loud"},
 {"id": 20, "role": "N", "start": 165.6, "max_seconds": 6.0, "current_seconds": 5.3, "text": "Василиса стана царица. А куклата… секогаш беше со неа.", "meaning": "Vasilisa became tsaritsa. And the doll… was always with her.", "acting": "Closing. Pause before 'секогаш', tender"}
]
```

**Pronunciation**
- Stress is on the third syllable from the end, or on the first syllable in shorter words: Ва**си**лиса (not Васи**ли**са as in Russian), **ца**рица, ма**ќе**ата, ко**кош**кини, **до**неси.
- Vowels are never reduced: an unstressed "о" stays "о".
- ќ is one soft sound, not "кт" or "т". Our own takes failed on "маќеата" (heard as "макетата"), so listen for it in lines 3, 7 and 16.
- Baba Yaga is written Баба Јага.
- If the model stumbles on accented letters, send "и" for "ѝ" and "се" for "сѐ". They sound the same.

## 6. How to make them
Starting point for VoxCPM2, adapted from its model page. **Not tested by us.** Install: `pip install voxcpm` (Python 3.10+, PyTorch 2.5+, CUDA 12+).

```python
from voxcpm import VoxCPM
import soundfile as sf
model = VoxCPM.from_pretrained("openbmb/VoxCPM2", load_denoiser=False)

def say(text, out, voice=None, acting=None, ref=None):
    """voice: description that invents a voice (no ref). ref: reference clip of the role; acting: directions for this line."""
    hint = acting if ref else voice
    kw = {"reference_wav_path": ref} if ref else {}
    wav = model.generate(text=(f"({hint})" if hint else "") + text, cfg_value=2.0, inference_timesteps=10, **kw)
    sf.write(out, wav, model.tts_model.sample_rate)

# 1. invent the storyteller, make several, keep the best as her reference
N = "A mature woman, warm low voice, unhurried storyteller by the fire, quiet and intimate"
say("Си беше еднаш, во снежна Русија, девојче по име Василиса.", "ref_N.wav", voice=N)
# 2. every storyteller line with that same voice
say("Дома ја чекаше маќеата.", "16_take1.wav", ref="ref_N.wav", acting="slow, quiet threat, every word distinct")
```
Directions go in round brackets in front of the text. Check that they are not read aloud. The model page says results change from run to run, so make several takes.

1. **Test first:** lines 0, 12 and 16 only, as described in section 3.
2. Make 4-6 takes of every line.
3. Trim, level and convert each take (tested by us):
```bash
T=silenceremove=start_periods=1:start_threshold=-45dB
ffmpeg -y -i take.wav -af "$T,areverse,$T,areverse,loudnorm=I=-19:TP=-2:LRA=11,aresample=48000" -ac 1 -c:a pcm_s16le 00_N.wav
```
4. **Check the words:** transcribe every take at least 3 times, or with 2 different speech recognisers, and compare with the text. [Whisper large-v3](https://huggingface.co/openai/whisper-large-v3) lists `mk`. Ignore case, punctuation, ѝ/и and ѐ/е. Repeat the check with wind or soft music about 15 dB below the voice, because that is where our takes failed.
5. Keep the take with the best acting among those that fit `max_seconds` and pass the word check.

## 7. What to hand back
One zip for the owner:
- `00_N.wav` to `20_N.wav`: line number, role code; 48 kHz, mono, 16-bit, about -19 LUFS, no music, no echo, no long silence at the ends.
- `picked.json`: `{"0": {"file": "00_N.wav", "dur": 5.22}, "1": {...}}`. Our mixer reads this format.
- `voices/`: the reference clip of each role, so lines can be re-recorded later in the same voice.
- `report.md`: model and exact version, **its licence**, settings and seeds, GPU hours used, and a table with length and word-check score per line. List weak lines openly.

**Say what you could not check.** A transcription proves the words are clear. It does not prove the accent or the acting is good: only a Macedonian listener can judge that.

## 8. Done when
- [ ] 21 files, each within `max_seconds`, none sped up
- [ ] Every line understood in all word checks, also with background sound
- [ ] The storyteller sounds like one person in all 15 lines
- [ ] Licence of the model written in the report
- [ ] Nothing published, nothing extra rented
