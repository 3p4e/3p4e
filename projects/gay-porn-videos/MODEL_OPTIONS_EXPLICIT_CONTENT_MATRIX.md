# Model options — the explicit-content licence column the roster is missing

> 2026-12-10. Sources: `higgsfield/43_MODEL_AND_PROMPT_STANDARD.md` (commercial-license
> decision matrix, lines ~240-270), `higgsfield/research/kandinsky_lineage_audit.md`,
> `higgsfield/research/wan3_audit.md`, `projects/b2b-studio/MINIMAX_H3_LICENCE_AND_PLAN.md`.
> **Grep result: the roster never records a licence-vs-explicit-content check — one hit
> total, and it is a Wan 3.0 reseller SEO mention.** This file adds it.
>
> Status key: **VERIFIED** = licence text read in repo · **UNREAD** = licence carries an AUP
> that nobody has read for adult content · **BANNED** = AUP expressly excludes it.

## Video models

| Model | Licence | Explicit-allowed? | Status |
|---|---|---|---|
| **Wan 2.2** (Fun Control / I2V / Animate 2 / VACE) | Apache-2.0; repo quote: “unrestricted, no revenue/territory/attribution clauses. We claim no rights over your generated contents.” | **Yes** — Apache-2.0 imposes no content restriction | **VERIFIED** |
| **Kandinsky 6.0 Lite (3B)** | Apache-2.0 (`kandinsky_lineage_audit.md:13`) | **Yes** — same class as Wan | **VERIFIED** |
| **Kandinsky 6.0 Pro (29B)** | MIT (`kandinsky_lineage_audit.md:13`) | **Yes** — MIT is even looser | **VERIFIED** |
| **Mochi 1 / Open-Sora 2.0** | Apache-2.0 | Yes | VERIFIED but “not competitive” |
| **LTX-2.3 / 2.5** | LTX-2.x Community + AUP | **No** — AUP says *Do Not Generate Sexually Explicit Content*, binds outputs and self-hosting | **BANNED** |
| **MiniMax H3** | H3 Community Licence (2026-08-02), carried AUP | AUP not read for adult; territory carve-out does **not** apply from MK (repo correction 2026-11-16 — MK is not an EU member) | **UNREAD** |
| **HunyuanVideo 1.5** | Tencent Community, carries AUP | same as H3: territory clause inapplicable from MK, content clause unread | **UNREAD** |
| **Wan 3.0** | API-only, no weights, no licence file | cannot self-host; hosted terms unknown | **N/A** |

## Image models

| Model | Licence/status | Explicit-capable? |
|---|---|---|
| **SDXL base** | OpenRAIL++-M (CreativeML) — permits commercial use | **Yes**, proven: 3 explicit proofs already rendered (`media/gay_porn_test/`) |
| **Lustify SDXL LoRA** | LoRA, runs on SDXL | **Yes** — purpose-built adult model |
| **Qwen-Image-Edit-2509 / 2511** | Apache-2.0 | Yes; used for reference-locked edits |
| **gemini-3-pro-image** | Google API terms | Yes in practice; hosted terms govern |
| **gpt-image-2.5** | OpenAI API terms | Yes; key has no credits |
| **HiDream-O1** | MIT | Yes by licence; unwired |
| **Ming-Image-0.2-Design** | Apache-2.0 | Yes by licence; unwired |

## Consequence — the safe pick

Licence-clean video models reduce to **Wan 2.2** and **Kandinsky 6** (Lite Apache / Pro MIT).
They are equal on licence, so the choice is technical, not legal:

| | K6 Lite | Wan 2.2 I2V/VACE |
|---|---|---|
| Native audio | **Yes** (AAC 44.1k stereo) | No |
| Proven runner in repo | Yes (`render_k6_batch.py`) | Yes (`run_wan_i2v.py`, `run_wan_flf.py`) |
| Documented weakness | anatomy/fine-detail collapse at Lite | identity drift on Fun Control |
| VRAM | 48 GB proven | A14B needs 80 GB; 5B TI2V fits 22.8 GB |

**For porn, audio matters and anatomy is the killer gate** — which is exactly why both must be
smoked on the same plate rather than one being declared the winner in advance.

## Still open

1. Read the H3 and HunyuanVideo AUPs for an explicit-content clause before either is used.
2. H3 stays production-unfit regardless (API-only / 4×80 GB for local).
3. Vast.ai's own “obscene” clause is an *infrastructure* question and is unaffected by any of the above.
