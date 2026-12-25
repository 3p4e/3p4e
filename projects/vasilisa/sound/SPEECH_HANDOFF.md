# Speech job: "Vasilisa and Baba Yaga" (Macedonian voices)

**For:** an AI agent that already has a rented Vast.ai GPU box with speech generation software. **From:** BIG DOGMA · AI STUDIO | MK. **Written:** 2026-12-25.
This page is complete on its own. You do not need the film or the rest of the repository.

## 1. The job
Record 21 short lines in **Macedonian** (`mk`, Cyrillic, standard language) with six different voices, using **open models on the box you already have**.
We already have a finished voice track made with Google Gemini. Yours is a trial: the owner will compare the two and choose. So the bar is acting and a native-sounding accent, not just clear words.

**Deliver:** 21 WAV files, one `picked.json`, one short report (section 7).

## 2. Limits
- Use only the box you were given. Rent nothing else, and ask the owner before stopping or destroying it. No paid APIs, and no Higgsfield.
- Invent the voices from a description or use the model's own voices. **Never clone a real person**, and do not clone our Gemini recordings.
- Do not publish or upload the audio anywhere. Hand it to the owner. Never print or save keys or passwords in files.
- Do not change the text. If a line cannot be said well, report it and suggest new words.

## 3. Which model
**First check that your installed model really lists Macedonian (`mk`).** A model without it will read the text with a Russian, Serbian or Bulgarian accent, which is a fail even if every word is clear.
Model pages read on 2026-12-25. We have **not** run any of these ourselves.

| Model | Macedonian | Licence on its page | Notes |
|---|---|---|---|
| [MOSS-TTS v1.5](https://huggingface.co/OpenMOSS-Team/MOSS-TTS-v1.5) (8B) | yes | Apache 2.0 | **Start here.** Set `language="Macedonian"`. Has `[pause 0.4s]` tags and length control |
| [MOSS-TTS v1.5 voice acting](https://huggingface.co/laion/moss-tts-v1.5-8b-voice-acting) (8B) | yes | Apache 2.0 | Same model tuned for acting: takes an `instruction` and can invent a voice. Partly trained on output of other speech models and on the Emolia set, so tell the owner before any commercial use |
| [ZONOS3-Small](https://huggingface.co/Zyphra/ZONOS3-Small) | yes | Apache 2.0 | Voice from a description plus acting directions. Big: its page asks for an H100, about 40 GiB (`nvfp4`) or 73 GiB (`q8`) of GPU memory |
| [OmniVoice](https://huggingface.co/k2-fsa/OmniVoice) | yes, but only about 27 h of training speech | Code Apache 2.0, **model CC-BY-NC** | **Trial only: non-commercial licence.** Copies of it marked "Apache" do not change that. Weak on 1-2 s clips without a reference voice |

These do **not** list Macedonian: Chatterbox, VoxCPM2, Fish S2 Pro. If your box has only one of those, install one from the table.

## 4. The six voices
| Code | Role | Voice |
|---|---|---|
| N | Storyteller (15 lines) | Woman, warm and mature, unhurried, by the fire, quiet and intimate |
| M | Mother | Woman, weak and tender, close to a whisper, clear words |
| S | Stepmother | Woman, middle-aged, cold and haughty |
| V | Vasilisa | Girl in her mid teens, shy, frightened, polite |
| B | Baba Yaga | Very old woman, low, dry, raspy, amused. Not a cartoon witch |
| T | Tsar | Man, calm, clear, full of wonder |

**Keep each voice the same.** For each role, first make one clean 5-10 s Macedonian clip you like. Then use that clip as the reference voice for all lines of that role. This matters most for the storyteller.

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
Starting point for MOSS voice acting, adapted from its model page. **Not tested by us.** Follow the model page for installation.

```python
import torch, torchaudio
from transformers import AutoModel, AutoProcessor
torch.backends.cuda.enable_cudnn_sdp(False)          # the model page says this path is broken
ID = "laion/moss-tts-v1.5-8b-voice-acting"
proc = AutoProcessor.from_pretrained(ID, trust_remote_code=True); proc.audio_tokenizer = proc.audio_tokenizer.to("cuda")
model = AutoModel.from_pretrained(ID, trust_remote_code=True, dtype=torch.bfloat16, attn_implementation="sdpa").to("cuda").eval()

def say(text, acting, out, ref=None):
    kw = {"reference": [ref]} if ref else {}          # no ref: the model invents a voice from the instruction
    b = proc([[proc.build_user_message(instruction=acting, text=text, language="Macedonian", **kw)]], mode="generation")
    with torch.no_grad():
        o = model.generate(input_ids=b["input_ids"].to("cuda"), attention_mask=b["attention_mask"].to("cuda"), max_new_tokens=4096)
    a = proc.decode(o)[0].audio_codes_list[0]
    torchaudio.save(out, a.unsqueeze(0).cpu().float(), proc.model_config.sampling_rate)
```

1. **Test first:** lines 0, 12 and 16 only. If the accent is clearly not Macedonian, change model before doing more.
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
