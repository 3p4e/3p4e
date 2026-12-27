# Teaching a speech model Macedonian: plan

**BIG DOGMA · AI STUDIO | MK**, 2026-12-26. Status: a plan. Nothing is trained or rented. Every paid step needs the owner's yes first.
Facts are from the linked pages, read on 2026-12-26. "Our view" marks a judgement.

## In short
1. **Test before training.** MOSS-TTS v1.5 already speaks Macedonian according to its page. If three test lines sound right to the owner, no training is needed.
2. If they do not, **improve MOSS-TTS** before teaching VoxCPM2 from zero. It starts with some Macedonian, so our view is that it needs far less data and GPU time.
3. The recordings exist. The limit is not hours of speech, it is **clean, expressive speech with correct text and permission**.

## Recordings we may use
| Source | Size | Licence | Good for | Weak point |
|---|---|---|---|---|
| [Vezilka Macedonian Speech](https://huggingface.co/datasets/vezilka-ai/macedonian-speech) (FINKI, Skopje) | 3,456 h | CC BY 4.0, lectures CC0 | Teaching the language and the accent | Made for speech recognition. Lectures (1,602 h) and parliament (1,806 h) have automatic, unchecked text and flat delivery |
| Vezilka, `doniraj` part | 7.7 h, about half in standard language | CC BY 4.0 | Clean read sentences; speakers agreed | Small; the rest is dialect |
| [Common Voice 23](https://datacollective.mozillafoundation.org/datasets/cmflnuzw674xck80zlmjw3dea), Macedonian | about 55 h, 20 h validated (from a search summary, not checked by us) | CC0 | Many different speakers | Home microphones |
| **Our own voice recordings** | to be made | Ours, with signed consent | Acting, whispering, old and young voices | Costs time |

CC BY needs a credit line. Vezilka's page names speech recognition as its intended use and says a voice can identify a person. It does not say that the speakers in the lectures and the parliament agreed to synthetic voices, so: never copy one of those voices, and **ask contact@vezilka.ai before commercial use**. Their audiobook collection is waiting for approval. Ask about that too: read stories are what we need.

**Do not use** YouTube, TV, radio or audiobooks without written permission from the owner of the recording and the speaker. "Free to watch" is not permission to train.

## Which model to teach
| | MOSS-TTS v1.5 | VoxCPM2 |
|---|---|---|
| Macedonian now | Listed | Not listed |
| What its guide asks for | [Training guide](https://github.com/OpenMOSS/MOSS-TTS/tree/main/moss_tts_delay/finetuning) for text and speech pairs; no hours given for a language | [Guide](https://voxcpm.readthedocs.io/en/latest/finetuning/finetune.html): 500+ h for a new language, full training, with 10-20% Chinese or English mixed in |
| Size | 8B | 2B |
| Our view | **First choice** | Only if MOSS cannot reach the quality |

## Steps, each with a stop point
| Step | What | Go on only if |
|---|---|---|
| 0 | Three test lines with untrained MOSS-TTS (job B in the [speech handoff](SPEECH_HANDOFF.md)) | The owner says the accent is **not** good enough. Otherwise stop: no training needed |
| 1 | Clean a small set, 20-50 h: standard language only, clear sound, 2-15 s clips, text confirmed by a second recogniser | At least 95% of 200 clips checked by a person have correct text |
| 2 | Small pilot training. Measure speed and cost, then estimate the full job | The accent is clearly better in a blind test, and the owner approves the estimate |
| 3 | Larger training, saving versions along the way | Each version beats the last on the fixed test |
| 4 | Acting layer: our own actors, 1-3 h per voice, signed consent for AI use | The owner approves the voices |

**No cost is given on purpose.** We have not measured any, and a number now would be a guess. Step 2 produces it.

## The fixed test
- The 21 film lines plus 50 new sentences, never used in training. Include ќ, ѓ, џ, љ, њ and Ва**си**лиса.
- Word errors measured with [Vezilka Whisper](https://huggingface.co/vezilka-ai/vezilka-whisper-large-v3-turbo-mk-lora) (4.5% on their own lecture test, against 28.4% for standard Whisper Turbo).
- Blind listening by at least 3 Macedonian speakers: "Does this person come from here?" and "Do you believe the feeling?" Our current Gemini voices are mixed in. **The new model must beat them**, otherwise we keep Gemini.
