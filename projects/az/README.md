# AZ (separate project, not BIG DOGMA)

Owner 30 Nov: AZ and BIG DOGMA are two different projects. Nothing here is used in BIG DOGMA pages, emails or films, and no
BIG DOGMA branding, captions or end cards go on AZ videos.

| Folder | What |
|---|---|
| `lora/` | Clean AZ LoRA from the owner's 33 photos: trainer config (`az_lora.yaml`, LTX-2.5 22B dev, rank 32, stills 768×1024, trigger `azrl man`), captions (`dataset.json`), light retouch script (`az_retouch.py`, Qwen-Image-Edit-2509). The photos themselves stay out of git. |
| `seq/` | Energy-staff sequence remake of the owner's part 1 + part 2 references: `SHOTLIST_8fps.md` (26 shots, 8 fps analysis), `jobs.json` (render jobs, 9:16 + 16:9 natively) |
| `docs/` | `ENERGY_BLADES_REFERENCE.md`: reference analysis and the light-in-post method |
| `blade_fx/` | Light-pass tools (fist/spin tracking, wedge glow, ignition, static staff) and the full-screen beat cut |
| `legacy/` | Retired: prompts and variants for the old Agent Zero LoRA (`az_paladin_lora`, trigger `az_demon_hunter`). Do not use. |

Rules: LTX-2.5 22B on rented Vast boxes outside the EU, UK, US and South Korea; full-screen only (no split screen); gold
blades; choreography from references only, never a creator's likeness or a franchise character.
