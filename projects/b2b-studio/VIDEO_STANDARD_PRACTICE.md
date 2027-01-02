# Video standard practice (consolidated 2026-11-29, updated 2027-01-02)

How BIG DOGMA · AI STUDIO | MK makes, checks, fixes and ships AI films. It replaces the scattered notes as the place to start;
the detailed files are linked where they still matter. Owner rules come first, then the lessons the work has taught.
**Review of all models, methods, fixes and workarounds, with the strength of the evidence behind each (1 Jan 2027, audited 2 Jan):** `docs/KNOWLEDGE_CONSOLIDATION_2027-01-01.md`. Look there first for "which model for which shot" and for a known fault; the rules stay here.

## 0. Owner rules that bind every film
- **The studio has no city.** Studio line everywhere: `BIG DOGMA · AI STUDIO | MK`. A client's own tagline or project name may name a
  place (e.g. "Влези дома, во Скопје.", "Порта Скопје"); the studio line never does.
- **Replace a live film only if the new version is better.** Back up before every update; swaps rename, never overwrite.
- **AI disclosure from frame 1** on every published or pitch film; the end card states in English that the film is AI-generated (the disclaimer that `tools/make_outro.py` writes, §0b).
- **Uncommissioned brand films are concepts:** end card "Concept film · not commissioned by <brand>", never on bigdogma.tech, only on the brand's private page.
- **No emails without explicit approval;** no private data (tokens, addresses) in the repo; never print secrets.
- **Rendering route: LTX-2.5 on a rented box for ALL generations** (owner 2026-11-29: "kill the expensive h3 boxes and we go with ltx 2.5
  for all generations now"). H3 only if the owner asks again for a specific job. Hosted generators (Higgsfield etc.) are not used
  unless the owner asks ("why higgsfield, rent a box"). **Exception (owner 1 Dec): Higgsfield is allowed for the AZ project's Soul
  character and its reference images** (§9).
- **Send only what passes (owner 1 Dec: "send it only when it passes").** Review every shot yourself, frame-checked, before anything
  reaches the owner; a draft with known defects is not sent "for a look".
- **Prompts in positive wording only** (owner 1 Dec): describe what should be there, never "no X" — negatives draw the thing (a "no
  sword" prompt drew swords).
- **Pull every generated asset off a box before it is destroyed** (owner 1 Dec, after LoRAs v6/v7 were lost): §7.
- **Separate projects stay separate:** AZ material lives in `projects/az/`, carries no BIG DOGMA branding; AZ videos are commercial,
  so only commercially licensed tools (no non-commercial face-swap models).
- **Reference films are for choreography, camera and look only:** never copy a franchise character's likeness, costume or graphics.

### 0b. Delivery standard (owner, 23-24 Dec 2026; replaces older lines below where they differ)
Full wording: repository `CLAUDE.md`, "Film delivery rules".
- **Outro:** `tools/make_outro.py` (flame logo animation `brand/smoke_reveal.mp4`, stacked lockup, website button, studio email, brand disclaimer), English only, both 16:9 and 9:16.
- **Sound:** music only. **No speech in any film, old or new, on the web or in storage; a spoken version only when a customer asks for it** (owner, 24 and 25 Dec). This overrides every older line on voice-over or language tracks.
  - **Old voiced films get a new, clean music bed over the whole length.** Cutting the voice out of the old mix is not enough: that music was turned down under the voice, so it still goes down and up where the voice was.
    `tools/remove_speech.py` and `tools/music_only.py` work that way (3 Dec); do not use them for a finished film.
  - **Steady music:** no dips except the fade in and the fade out. `qa_gate.py` checks for speech only where silero-vad is installed (a line marked NOT RUN counts as passed at preview and blocks at publish) and **not** for dips, so check that separately and listen.
  - Loudness −16 LUFS for every film, true peak at most −1.5 dB. An even bed: `loudnorm=I=-16:TP=-1.5`. A track with a build (quiet start, big end): one fixed volume and a limiter at about −2 dB, then measure and correct once (the sound part of `launch/site_work/build_media.py`), because `loudnorm` flattens the build (27 Dec). That script corrects the loudness only and aims at −1 dB: measure the peak of the finished AAC file too, and lower the limiter if it is above −1.5 dB. Do not copy its picture part: it strips all metadata, which the LTX licence asks us to keep (§1). A peak above −0.3 dB fails the gate.
- **Web delivery:** one 720p MP4 per film. No 480p/360p, no HLS, no language tracks (this retires the HLS/multi-language lines in §5 and §8).
- **Gate:** `tools/qa_gate.py` on the exact file (sha256). Unknown is not clean. The agent may run the review. The studio site, pitch pages, YouTube and email all need the owner's recorded approval (`CLAUDE.md`, film rule 7; for YouTube the batch sign-off at the end of this line and `docs/VIDEO_WORKFLOW_TOOLKIT_2026-12-24.md`). The owner's delegation of 24 Dec for the site and pitch pages is on file for that day's batch only (`qa/BATCH_SIGNOFF_2026-12-24.json`).
- **Slop review:** look at every film's frames; review cut films a second time on the cut file, because a cut list made from 1 frame per second contact sheets missed defects (7 of the first 9 cut films failed a stricter look). List the faults for the owner; remove or trim on the owner's word (he gave it for the library on 24 and 25 Dec). A removed film leaves the pages and the file stays on disk.
- **Rebuild pipeline** (used for the whole library on 24 Dec): `tools/rebuild_20261224/` (inventory by md5, auto checks, outro + music, cut, gate, upload, deploy with hardlink backup of each original).

## 1. Which engine for what
| Engine | Use | Box | Speed / cost (measured) | Output rules |
|---|---|---|---|---|
| LTX-2.5 distilled, 8 steps (ComfyUI, `render/setup_full.sh`, `render/ltx_batch.py`) | **default** for site, sector films, regen, brand concept films, tests, previews and guided shots; hero shots and every shot with a creature or a person in motion: see the reading below the table, which the owner has not confirmed yet | 1× 48 GB (RTX 6000 Ada / A40) | ~88 s per 5 s clip (56 s on a 96 GB card); ~$0.57/h; 378 clips + setup ≈ $6.70 | public-safe, worldwide; the LTX-2.x licence asks us to say clearly that a clip is AI-generated wherever it is shown or passed on, and to keep provenance marks and metadata (section 6, Attachment A item 5); sizes and frame counts in §12 |
| LTX-2.5 full ("dev", bf16), 30 steps; for creatures the maker's two-stage script `ti2vid_two_stages` at 1920x1088 (§16.1; so far only the dragon. Not tried with a person: its second stage uses the same kind of x2 enlarger that changed a person in §16.9, so test an invented person first) | the one or two hero shots of a film (§11); short quick creature shots; any shot whose end pose must be exact (start and last picture) | 1× 96 GB (RTX PRO 6000), $1.34-1.39/h | one stage, 5 s clip: 2.8 min at 1280x704, 3.6 min at 1536x864, 6.6 min at 1920x1088; two stages: 190-240 s per 3-4 s, 7-10 min per 5 s; 11 min to load | never under 30 steps (20 smeared, 5 Dec); a picture in the middle of a shot makes a creature pose there (§16.5) |
| MAGI-2 preview, community 4-bit pack (`render/studio_box/magi_test/`), **used on the owner's word case by case** (31 Dec, 1 Jan) | creature flight and landing; a long body action; readable numbers (a number formed inside the shot came as a sign in five of five takes and the owner rejected it: make a second clip from a picture of the exploding number, §16.9); always from one start picture | 1× 96 GB, driver 580+, about 10 GB free RAM with our setting (64 GB in the pack's default mode), 144 GB of downloads | about 17 min per 10 s clip (981 to 1032 s in nine takes) at 896x512, 12.5 pictures a second; about $0.39 per clip, $0.60 to load | Apache 2.0 (the **full** MAGI-2 is non-commercial: not used, not tested). No last picture; its own 1080p finish is unusable; 12.5 pictures a second is an open fault (§16.9) |
| SeedVR2 7B (`render/studio_box/sharpen/seedvr2.sh`) | sharpening and enlarging an approved take (MAGI-2 clips, hero shots, web masters) | 1× 96 GB; 17 GB of downloads | about 3.5 min for 8 s at 512x896 -> 1088x1904; 2.7 min per 5 s clip to 1080p | Apache 2.0. Kept face, prop and movement in our one test with a person: compare every face with the small take; does not change the pictures per second. **Not** the LTX x2 enlarger on real people (§16.9) |
| Wan 2.2 (`render/studio_box/hero_test/wan.py`; VACE-Fun for guided shots) | second model, only when a shot still fails on LTX after the method is fixed, or for a comparison; owner approves the spend | 1× 48-96 GB | 48 min per 81 frames at 1280x720 and 40 steps (about 7 times slower than LTX at 1920x1088, about 17 times slower than one-stage LTX at 1280x704); VACE-Fun in the fast version (8 steps) 370 to 530 s per 81 frames on a shared card | Apache 2.0. Invented a new place after 3 s; total failure at 20 steps (§16.3). Never run by us on an explosion |
| MiniMax H3 FL2VA (SGLang, `--model-variant fl2va --tp-size 2 --performance-mode speed`) | parked: only when the owner asks for H3 for a specific job (§0) | 2× ≥80–96 GB in an **allowed territory** (not EU/UK/US/KR; used: Japan, Norway) | ~7.5 min per 5 s 768p clip (8/h); setup ≈ 40 min (image ~30 GB + FL2VA weights) ; $3.2/h | licence: §6 |
| HiDream-O1-Image, full model, 50 steps (adopted after the 5 Dec comparison) | new photoreal keyframes and backgrounds from text, never mechanisms or molecules | 48 GB box, about 35 GB | about 80 s per image (2560x1440, RTX 6000 Ada) | MIT licence. It added people, lettering and a window in the comparison: check every keyframe against the prompt |
| Ming-Image-0.2-Design | clean product hero shots | same box and Python setup | not measured yet | MIT licence; won the perfume shot |
| Qwen-Image-Edit-2511, 30-40 steps, CFG 4 (fp8 file on the 3D and dragon boxes: the times in this row; bf16 file for showcase and site title pictures: time not recorded) | keyframe edits; repainting a 3D frame as a photo (strength 0.95, §14); official product photo into a scene; small repairs, not creature poses (§16.4) | same box | 170-220 s per 1280x704 picture at 30 steps on a shared card; about 5 min at 40 steps on an RTX 6000 Ada (picture size not recorded) | do **not** describe the defect in the edit text (it draws the defect; the slop-regen edits were dropped for this) |
| Qwen-Image-Edit-2509 (fp8 + Lightning 8-step) | older setup, only to repeat older work | LTX box | seconds per image | same edit-text rule; the fixed text in `render/qwen_edit.py` names the defect and holds negatives: reword it before use (`title_box/title_edit.py`, `title_box/title_edit_cine.py` and `boxes_1206/tec_seed.py` under `launch/site_work/v3/` still hold this text but do not send it: they send each job's own prompt, and the negatives stand in the job files, for example `title_box/edits.json`) |
| Blender 5.3.1 (`render/blender`) | keyframes and films where every part must be exact: mechanics, molecules, client CAD | processor, or any NVIDIA box | seconds to a minute per frame | image models invent parts; use them only where that is acceptable |
| Keyframes from a reference photo (Gemini image / gpt-image when keys allow) | put a real product (vehicle, pack) into a new scene before motion | API | — | product must match the official photo exactly; logos/packs on end cards come from official files, never AI |

**Which LTX version is the default (reading of 1 Jan 2027, by the agent; the owner confirms or corrects).** Three lines stood side by side: distilled for every generation (this table), the full model at 1536x864 "for every shot" (`docs/METHOD_model_judging_2026-12-05.md`), and the full model for hero shots only (§11). They fit together like this: **distilled for bulk, tests, previews and guided shots; the full model for the one or two hero shots of a film and for every shot with a creature or a person in motion.** For a person use it in one stage: the two-stage script of §16.1 has not been tried with a person (see its row above).
**Engines beside LTX.** The owner's rule in §0 names LTX-2.5 for all generations. Wan 2.2 (25 Dec on the gearbox and ATP synthase, 27 Dec on the dragon swoop) and the MAGI-2 preview (31 Dec on the dragon, 31 Dec and 1 Jan on the New Year film) were used case by case, the last three on the owner's word. Whether the MAGI-2 preview becomes a standing second engine is the owner's decision; until then every use is asked for.

## 2. Prompts (what works)
Motion prompt = **camera move + one clear action with physical cause + "X holds on the final frame." + style tail.**
- One subject, one action per 5 s clip. Moderate motion: violent action (jumps, explosions of water/sand) is where shapes morph;
  get energy from the camera and the edit (speed ramps, beat cuts in `foton_action/action_cut.py`), not from the prompt.
- End on a stable composed frame ("... holds on the final frame"): it gives clean cut points and hides end-of-clip drift.
  *Scope (1 Jan 2027):* this line and "moderate motion" above are for calm product shots. A creature or action shot gets an action for its last seconds and is cut before it runs empty (§16), and an effect is written as a chain of causes (§13).
- Style tail: `Photorealistic commercial cinematography, crisp detail, <pacing>.` No sound tail: the model's own sound is dropped and replaced by the music bed (§0b).
- Product fidelity line for brands: name the exact model and its visible features (grille, lights, body lines, colour); say what is there: "it is the only vehicle in the picture", "plain, clean surfaces around it" (our positive rewording of the older "no other vehicles" and "no added text", not tried yet).
- Avoid in frame: close hands, people handling small objects, faces near machines/objects, mirrors/reflections of people, readable text, crowds.
  These are exactly where the slop audit found the defects (§3).
- Same seed series per company (e.g. 7300 + 10·i + n) so reruns are comparable; with the same text and the same picture never reuse a seed that produced a defect (with the distilled LTX file the same job gave the same 121 pictures on one box; other models are not tested).
- Keyframe first, motion second: approve the still (it carries composition, product identity, light), then animate it.
- Fast prop motion (staffs, swords): AI renders the motion unlit; any light effect on the prop is added in post.
- Older prompts that worked, useful for their structure: `foton_action/shots.py` (vehicle action), `H3_EXTRA_PROMPTS.md` (calm commercial), `LTX_PROMPTS.md` (stage films). The first ends in "no music, no speech" and also says "explodes", the second ends in "no speech, no music", the third has "tripod" and "drops" once each: reword a copy before using one.

## 3. What goes wrong (slop audit + regeneration, 29 Nov)
- Audit (two-pass vision check, frame-verified): **140 site films** had severity 2–3 defects; 189 shots were regenerated.
- Defect types, most frequent first: malformed hands/fingers; faces appearing in objects (pots, machines, stone); objects morphing
  between frames (bottles, tools, lamps, wooden boxes); duplicated/ghosted people; vehicles changing shape; gibberish text.
- Regeneration result: **A** (original keyframe, new seed) accepted for 88 shots (47 %); **B** (edited keyframe) only 14 of 21 visual
  candidates survived motion checks; the rest kept the original. New seeds fix a lot; keyframe edits rarely beat a new seed.
- A defect that is fine on one frame can morph two frames later: **never accept a clip on a single frame.**

## 4. Review protocol (every new clip, every replacement)
1. Sheet at the defect second: original | A | B, 400 px, 3 shots per page (`catfilms/regen_review.py`), sampled after the incoming crossfade.
2. For every candidate that looks better: the detail sheets of `qa_gate.py sheets` (every cut, about one picture a second, large tiles), then always the critical second in slow motion (§12), because sheets with one picture a second have missed defects (§0b); for creatures 8 pictures a second (§16). The older strip of 5 small pictures across the clip is only a first sieve. Reject on any morph, ghost, extra limb, vanishing object.
3. Plan sanity: compare the clip's first frame with the live film at the shot position (`catfilms/regen_match.py`, correlation < 0.5 = stale shot plan, never splice).
4. Owner rule decides ties: keep the original.
5. After the swap, verify against the files, not the notes: per-shot frame difference live vs backup (`shotdiff`) — the record in
   `catfilms/regen_picks.json` was verified this way (A 88, B 14, kept 87).

### 4b. Second-opinion QA with Higgsfield video analysis (adopted 24 Dec 2026, details in `docs/HIGGS_VIDEO_ANALYSIS_METHOD_2026-12-24.md`)
- **When:** public films (site, YouTube) and their new renders, on top of our own frame review, never instead of it. The rule of 24 Dec also named films for a pitch and for a client; since 2 Jan 2027 we leave those out, because of the line "Never upload" below, and films with real people from a private shoot too (method note, step 2). Each call costs credits: ask the owner each time, until the owner has decided how far the rule goes (`docs/KNOWLEDGE_CONSOLIDATION_2027-01-01.md`, section 10).
- **How:** cut the film into its 5 s shots (no audio, 540-720p), upload each (`media_upload` + PUT + `media_confirm`), run `video_analysis_create` with `mode=precision` and the fixed defect question (hands, faces, floating/appearing/changing objects, liquids and pouring, glass and bottles, text and logos, body proportions, physics, flicker; severity 1-3; "CLEAN" if none). Cost about 1 credit per shot (read the `transactions` list, not `balance`); about 10 s per clip.
- **Pilot result:** caught the known pouring slop and the pour shot of cf_wine_4 (the owner later judged that film good), passed the clean control, **missed** a bottle rising with no hand. So: great on liquids/physics, blind to "who holds this". A CLEAN result never clears a shot.
- **Gate:** severity 2-3 from either source goes to the owner; nothing is pulled, trimmed or re-rendered automatically.
- **Never upload:** MiniMax H3 files (licence, section 6) or private/client material. Public site/YouTube films only.

### 4c. Lessons from the winery films (24 Dec 2026)
- A "clean" QA line is only as good as its coverage. The 23 Dec winery run covered 6 files, not cf_wine_1 or cf_wine_2, and its report had no written verdicts. Check what a report actually covered before saying "slop-proof".
- Pouring and liquid shots are the usual failure (beaded surfaces, wine passing through glass, level that does not rise). Review them first, at full size, not on contact sheets only.
- cf_wine_1 (9:16 pouring film) had visible slop and was **removed from the gallery on 24 Dec** (`v5/data/catalog.json`, classic.html, motion.html; files moved to `/opt/backups/site_pre_pouring_20261224/`). The owner retired it the same day (`qa/RETIRED.json`): it is not used again (`CLAUDE.md`, film rule 7); a new cut without the first 4.5 s, which that file calls possible, would need the owner's yes and its own gate pass. Its copy under `films/hunt/` is still in the game Slop Hunt (looked at on 2 Jan 2027), which by the owner's word of 5 Dec holds all the defective films (`offer/accounts.py`): whether a retired film may stay there is the owner's decision.
- Films with a client-flavoured end card (cf_wine_1: "Taste the power of Tikves") must not be sent to another company; use the neutral BD outro versions (`/opt/bd_work/winery_final/`) of films that pass the gate.

## 5. Editing, splicing, end cards, audio
- **Splice by overlay**, never by re-cutting: the live film is the base, each new shot is laid over its window k·(5−XE) with a 0.5 s alpha fade
  (`catfilms/splice_shots.py`); untouched parts stay bit-identical in look (PSNR ~46–48 dB). Re-cutting drifted 2 frames.
- Card start: shot formula (16:9 XE 0.5, social 0.04) **unless** the film's own dark card starts elsewhere (explainers): detect with
  blackdetect on the last 12 s (`catfilms/final_batch.py`); skip films whose card would overlap a replaced shot.
- End card: since 23 Dec the studio outro of §0b (`tools/make_outro.py`), all text in English. It replaces the older card (client tagline kept + `BIG DOGMA · AI STUDIO | MK` + AI note, `CARD_LINE` env in the splice). A splice that changes only shots must keep the live duration within 0.05 s.
- Audio: rule in §0b (music only, one steady bed, −16 LUFS). 48 kHz; music beds from ACE-Step (`music/`), 0.8 s fade in, 2.5 s out. Record the source and licence of every bed.
  Retired: ducking under a voice, −14 LUFS reels and separate language tracks.

## 6. MiniMax H3 licence handling (binding)
- Run the weights only on a box in the Applicable Territory (worldwide minus EU, UK, USA, South Korea).
- H3 clips and anything derived from them never pass through or rest on machines in those territories: **not the KVM4 relay (Germany)**,
  not this cloud container. Move them box → Mumbai directly (Mumbai pulls over SSH); review them on the box/Mumbai or let the owner review.
- Display only via the geo-gated path `pitch.bigdogma.tech/<token>/h3/` (files in `/opt/h3/web/<token>/`, nginx 404 for blocked IPs,
  list built monthly by `/opt/h3/tools/build_geo.py`). Credit "Made with MiniMax H3", label AI, no downloads, not as email attachments,
  company films never on bigdogma.tech, **no H3 film on open YouTube or social media** (viewable from the excluded territories). Clean masters stay clean; anything handed out comes from `/opt/h3/marked/`. Rules file: `cut/h3_geo/README_H3_LICENCE.txt`. By its heading it is the owner's decision of 26 Nov, and it allows two places, both behind the country block: company films on the pitch path above and the 19 unbranded sector films on bigdogma.tech/h3/. Two other papers are stricter: `DELIVERY_AND_LICENCE.md`, section 5 (H3 pitch material in person only) and `outreach/OUTREACH_KIT.md` (every H3 film in person only). Which rule holds now is for the owner to confirm.
- **Check the source before publishing or emailing.** `qa_gate.py` does not know which model made a film, so a pass says nothing about the licence. Trace every clip to its source file;
  one H3 clip makes the whole film H3. An owner approval records a decision; it does not change the licence.
- Studio revenue cap (US$20M/yr) and pass-through clause: `MINIMAX_H3_LICENCE_AND_PLAN.md`.

## 7. Boxes (Vast) — operating rules learned the hard way
- Check credit before renting; estimate setup + clips × rate; hard self-destroy in the onstart (`/workspace/DRAINED` or a time cap).
- Territory filter on offers for H3; `inet_down` ≥ 1.5 Gbps (weights 100+ GB); reliability ≥ 0.97 (`tools/vast_box.py scan` lets through 300 Mbit/s and 0.95: read both columns yourself).
- The Vast SSH banner pollutes stdout: strip before the tar header when streaming files out.
- `pkill -f <pattern>` matches the command line that contains it: kill by a script file or a bracket pattern (`pgrep -f "final_batc[h]"`).
- `ltx_batch` skips outputs > 100 KB; cancel a candidate by symlinking it to an existing clip.
- Cloudflare (since 29 Nov) answers 403 to the default Python/urllib user agent: send a browser User-Agent from every script.
- Destroy the box as soon as clips are pulled and verified; report spend (credit before − after).
- Lessons of 29 Nov (three H3 rentals wasted ~$4 without a clip):
  - Image `lmsysorg/sglang` never brought up SSH; plain `pytorch/pytorch` worked on one box and later hung at boot on another (checklist below), so use the exact `vastai/pytorch` tag in `tools/vast_box.py` with `runtype "ssh_direct"`, as that script does,
    an onstart that starts sshd only if absent, and attach the relay key per instance (`POST /instances/{id}/ssh/`).
  - Pick offers with `direct_port_count >= 1` and connect to `public_ipaddr:<22/tcp HostPort>`: the `ssh*.vast.ai` proxy reset or timed out
    repeatedly (and it sits in the US, which matters for H3 material).
  - Credit falls faster than `dph_total`: count bandwidth (`inet_down_cost` per GB; H3 FL2VA weights ~125 GB) and the start-up minutes of every rental.
  - `ltx_batch.py` jobs.json needs top-level `negative`, `steps` (8), `cfg` (1.0), `fps` (24), `strength` besides `jobs`.
  - Do not start `setup_full.sh` while the onstart is still downloading the same files (two aria2 on one file): wait for the download marker.
- Lessons of 30 Nov–1 Dec (AZ boxes, `projects/az/box/`):
  - **Asset safety first.** A watchdog destroyed a box with two trained LoRAs on it. Now: every stage writes a marker to a log; the relay
    pulls each asset as soon as it exists, with a sha256 match before it counts (`sync_relay.sh`); the watchdog warns at TIMEUP and destroys
    only at the hard cap or on `DRAINED`; extend the rental rather than lose an unpulled asset. Pack all renders/keyframes/guides into
    one tarball at the end of a run so nothing is left behind.
  - Run box scripts with an explicit PATH (conda first): system `python3` there lacks yaml/cv2; run cv2 steps with the LTX venv python.
  - Upload scripts to the box as files (base64 through the relay), never as long quoted one-liners: nested quoting broke repeatedly.
    Stage the file on the relay, stream it with `cat file | fvN.sh 'cat > tmp && mv tmp dst'`, and compare sha256 on both ends — an empty
    file still passes a syntax check. Never `pkill -f <name>` in the same remote command that writes `<name>`: it kills its own shell.
  - References can carry a black letterbox band; trim it before building guides (else the render keeps a black bar) and keep the
    crop map in reference coordinates (`make_clay2.py` TOP).
  - `rent.py` prints no keys; instance api keys and tokens never go to stdout or logs.
  - ltx-trainer: delete stale preprocessed data when the dataset changes; set `allow_stale_preprocessed` only when only the model path changed.
  - Banned territories also filter the plain LTX boxes when H3 material may touch them.
- **Pre-rent checklist (owner 1 Dec: "suitable" means the software too, not only GPU/price).** On 1 Dec four rentals were lost or
  delayed because only hardware was checked; the rules above were already written and were not applied. Before renting, write down and
  check each line; do not rent until all are answered:
  1. **Model needs** from its own README/card: VRAM (or offload path and RAM), disk for all weights, torch/CUDA it was built for,
     extra deps that compile CUDA code (SAM-2, flash-attn, xformers), python version.
  2. **Offer**: GPU VRAM, `cpu_ram` (offload of a 14B needs ≥ 128 GB), disk, `inet_down`, reliability, territory, `cuda_max_good`
     (driver) ≥ the torch CUDA, `direct_port_count` ≥ 1. Not China for Hugging Face downloads. No mining cards (CMP).
  3. **Image**: has sshd (use the exact `vastai/pytorch` tag in `tools/vast_box.py`, a short tag failed; plain `pytorch/pytorch` makes Vast apt-install sshd at boot, which hung on
     a slow Ubuntu mirror → box never reachable); know its python (`python3` only, no `python`), toolkit (`nvcc`) and torch.
  4. **Environment plan**: a separate venv per project; install torch pinned to the box toolkit first, then requirements with a
     constraints file holding torch (`pip install -c constraints.txt`), so pip never swaps torch to another CUDA (on 1 Dec it pulled
     torch cu132 onto a cu128 toolkit → SAM-2 build failed, diffusers/tokenizers clash). CUDA-extension packages that are optional get
     their build switched off (`SAM2_BUILD_CUDA=0`). End the setup with an import check of every module + `torch.cuda.is_available()`
     and gate all jobs on it (`ENV_VERIFIED`).
  5. **Access**: attach the relay key to the new instance right after renting (`POST /instances/{id}/ssh/`), test SSH within 5 min;
     if the box log shows the boot still apt-installing, wait for it instead of destroying the box.
  6. **Scripts**: no apt in onstart; upload scripts as files (chunked base64 to the relay, then `cat | fvN.sh 'cat > f'`), compare md5
     on both ends; bracket patterns for every `pkill`/`pgrep`.
  7. **Dry run on the box first**: run the first step of the job by hand (one preprocess, one 2-step generation) before queueing the run.

## 7b. Modal serverless LTX-2.5 (validated 2026-12-13)

**Closed since 22 Dec 2026: no funds, paid use closed (`docs/VIDEO_PIPELINE_REVIEW_2026-12-22.md`; still blocked in `docs/VIDEO_WORKFLOW_TOOLKIT_2026-12-24.md`). Rented Vast boxes are the route in use.** What follows is the state of 13 Dec. Modal is an approved alternative host for the **same ComfyUI LTX-2.5 distilled workflow**; it is not a new model or a bypass of owner render/spend gates. The reproducible entry point is `render/modal_ltx.py`, the known-good single job is `render/modal_jobs.json` (technically proven; its text is older than §2 and ends with two negatives, so write a new text for any new clip), and the complete connection handover is `render/MODAL_LTX_HANDOVER.md`.

- **Validated run:** one existing Foton start frame rendered on NVIDIA L40S (46,068 MiB) in **123.5 s**. First setup plus 38 GB model download took **555.8 s**. Output passed ffprobe: H.264, 1280×704, 121 frames, 24 fps, 5.042 s, 4,762,317 bytes.
- **Connection:** workspace/profile `azu-sozon`, app `bigdogma-ltx-poc`, v2 volume `bigdogma-ltx-cache`. The successful ephemeral app stopped normally with zero running tasks.
- **Authentication:** install `modal==1.7.0`, configure the owner-issued token through `modal token set --profile=azu-sozon --activate --verify`, and confirm `modal profile current`. Token values and `.modal.toml` never enter Git, logs or handovers.
- **Billing gate:** Modal documents that GPU Functions require a valid payment method even when free credits exist. Do not add a card, buy credits or enable overage without explicit owner approval. Report actual credits from the dashboard; the CLI test did not expose exact consumption.
- **Run from repo root:** `modal run projects/b2b-studio/render/modal_ltx.py`. Retrieve with `modal volume get bigdogma-ltx-cache outputs/modal_a01.mp4 ./modal_a01.mp4`.
- **Persistent cache:** keep the existing volume and its `hf/` model files. `/workspace/hf` links to `/models/hf`; repeated full downloads indicate a mount/link fault. Do not delete stored models or outputs without owner approval.
- **Rendering gate:** the committed job is a technical one-shot proof only. New jobs and batches need explicit approval, approved keyframes, unique output IDs, one writer per output path, full five-frame visual review and output checksum/pull. A coherent single frame is not acceptance.
- **Environment:** preserve `pytorch/pytorch:2.8.0-cuda12.6-cudnn9-devel`, Torch `2.8.0+cu126`, and the constraints behavior in `render/setup_full.sh`. Confirm CUDA before inference and require a >100 KB valid MP4.

## 9. Real-person likeness (AZ, 30 Nov–1 Dec)
**First the person's written consent (§16.9), and a legal check before anything is published (`CLAUDE.md`, film rule 5).** What it took to put one real person's face on generated video, in order of what moved the needle:
1. **Higgsfield Soul ID (`soul_2`)** trained on ≤20 of the person's photos (25 credits, ~0.12 credit per 2k image) gave the closest
   likeness of everything tried — far beyond LTX LoRAs v4–v7. **Describe the defining traits in every prompt** ("bald, smooth closely
   shaved head, light stubble"): without them the Soul invents hair. It is weaker at distance (full-body, night) and does not learn
   tattoos — tattoos come from the real photos. Soul IDs cannot be exported; use them for stills, first frames and as a synthetic
   dataset.
2. **LTX LoRA from Soul stills + real photos** (v8: 66 real/crops + 33 reviewed Soul images, rank 64, attn + ff, 3000 steps on the
   distilled transformer, trigger word). Review the Soul images before training: drop off-brief ones (props, wrong clothing, blown light).
3. In IC-LoRA motion transfer the **first frame sets the face**: LoRA v8 (with Soul data) rendered the same faces as v6 at the same
   seed. Put the identity into the first frame (Soul close-ups as the Qwen identity reference), not only into the LoRA.
4. What did not work: raising first-frame strength or LoRA strength (faces go round/plastic, hair appears at 1.0+), dev + distilled
   LoRA, heavy retouching of the dataset (v7 was worse than v6), skin-colour head masks (walls count as skin; use keypoints).
5. **First-frame face edit with Seedream 5.5 (Higgsfield, draft 5, best so far).** Upload each first frame + two real photos (front,
   side) as `image_references`; prompt: "Give the man in image 1 the exact face and head of the man in images 2 and 3: <defining
   traits>. Keep everything else in image 1 exactly the same: pose, head angle, hands, grip, clothes, light, background, framing."
   1.5 credits per frame at 2k; output is ~2× size → resize (Lanczos) back to the frame size. Pose, props and light stay intact; the
   face holds through the motion-transfer render. Whole-frame Qwen edits barely touched small faces; Qwen crop-and-paste
   (`kf_facecrop.py`) was only partial. Max 8 concurrent jobs per account: submit in groups of 8, wait, submit the next.
   Never stage the person's frames on a public server: upload privately to Higgsfield; the GPU box fetches results from the private
   result URLs. Gate the render on the frames (`run_mt2.py` KF gate, `/workspace/KF_GO`) so finals wait for the face edits.
- Exclude every photo the person rejects, entirely (images and their crops).
- Compare likeness on a sheet: real photos on top, generations below, grouped by framing; judge front, three-quarter, profile, smile.

## 10. Motion transfer from a reference clip (IC-LoRA layout, `projects/az/clay/`)
- Guide = grey "clay" from depth (Depth-Anything-V2-Small → normals → lambert). Erase glowing props (blades) from the reference
  before depth, inpaint, and add them back in post from the reference's own detection — the render never sees the prop.
- Smooth the reference performer's head in the depth map (RT-DETR person box + ViTPose face keypoints, median over neighbouring
  frames) so the guide keeps head position and turn but not the face; the first frame supplies the face (§9, item 3).
- Never pad: 9:16 = full-height crop following the subject (depth centroid, smoothed); 16:9 = full-width crop following the head
  (head in the upper 30 %). Grey bars and mirrored/blurred fills both failed. Write the crop map per shot so post effects land in place.
- First frames: colourise the clay frame with a positive prompt, put the person's face into it (§9, item 5) and only then hold it with first-frame strength 0.8, as in draft 5, the first draft whose faces passed. The strength alone does not do it (§9, item 4): draft 2 at 0.5 and draft 3 at 0.8 both failed on the face (verdicts: `projects/az/docs/WORKFLOW_AZ.md`, section 2; strengths: `projects/az/box/draft2.sh` to `draft5.sh`; both in the repository root).
- Prop wording: name the prop by size and look ("a short dark metal grip, the size of a flashlight handle"); words like "staff",
  "sword" or "double hilt with rings" summon swords.
- Draft 2 review (1 Dec) failed on: brown objects where blades were erased (glow residue in the guide → erase in the depth map, not
  only the RGB), blades placed from the reference drifting off the rendered hands (anchor blades to the hilt/hands detected in the
  render, reference only for angle/length), and melting bodies on fast spins.
- Draft 5 review (1 Dec): faces pass (Seedream first frames), twigs gone (v5 guides), but it FAILED on blades and spins. Blades
  detected in the reference and moved onto the render show up as flat white/red wedges (motion-smear hulls), float away from the hands,
  and flicker on/off; dropping smears and requiring the hilt near the rendered wrist leaves no blades at all (the reference blades never
  line up with the rendered hands). Draft 6 then drew the blades procedurally from the hilt tracked in the RENDER (dark grip
  detection + wrist keypoints, angle smoothed over time), on for the whole ignited segment, motion trail from the previous frames' blade
  positions. The owner rejected it ("catastrophic failure on the blades, but the face holds"); what was tried after that stands in `projects/az/docs/WORKFLOW_AZ.md`, section 2. Fast spins still melt face/body for a few frames (09, 10, 06_v): cut or slow those beats in the edit, or regenerate them.
- Light pass for energy blades: white core (min channel ≥ 232) with red glow nearby, top-hat for thin lines, best two candidates,
  persistence across neighbours, gap interpolation, convex hull for smears; screen-blend a white core + red glow.

## 8. Shipping films to the site and pages
- **Now (24 Dec):** replace the MP4 with `tools/rebuild_20261224/deploy.py` (keeps the original as a hardlink in `/opt/bd_work/orig_20261224/`). The HLS swap lines below are historical.
- Swap with `catfilms/regen_swap.sh` (rename to `/opt/bd_work/hls_pre_regen/`, refuse incomplete HLS); `films/hunt/` are hard links to the
  originals and must stay unchanged (md5 check). Purge Cloudflare after every change. Watch Mumbai disk (move old backups to the relay as tar, counted; never H3 files or films made from them: the relay stands in Germany, §6).
- Pitch pages: `leads_more/build_sector_pages.py` (private cfg outside the repo): sector example films, per-company angle and page line,
  own concept films first (`own_films`), price level by the company's ISO country (catalogue region), English + 中文 twin (`cut/zh_twin.py`) for Chinese clients.
  Audit every page live (`tools/site_audit.js`): no errors, no 404, no overflow at 375 px.
- Security headers (1 Dec): pitch pages enforce a Content-Security-Policy (self + bigdogma.tech + Cloudflare Insights, frame-ancestors
  self, object-src none) and X-Frame-Options SAMEORIGIN on the HTML location. Any new external origin (font, CDN, embed, iframe) must be
  added to the policy first: test one page in Report-Only, check a varied sample for violations, then enforce; back up nginx.conf.
- Outreach drafts: address published on the company's own site (re-checked), MX record exists, hook verified with a source URL. **Every mail goes out only after the owner has approved that exact message** (`docs/EMAIL_STANDARD_2026-12-23.md`; sender: `outreach/email/send_eml.py`). The older bulk senders in `outreach/email/` (`send_drafts.py`, `send_all.py`, `send_new.py`, `send_showcase.py`, `followup.py`) send many mails at one command and ask nobody: do not use them for new mail. Two more start by themselves on the Mumbai server (looked at on 2 Jan 2027): `outreach/email/followup_due.py`, every 10 minutes, approved by the owner on 4 Dec for the waves of that time, last mail on 16 Dec, nothing due any more; and `outreach/vps/outreach.py`, every weekday, which stops with an error before it sends, because no sender name is set. Whether both are switched off is the owner's decision.

## 11. Showcase films (owner 1 Dec)
Owner: films for new leads must show off what the AI can do, as striking animations where the product is the star. Never ordinary "people in front of buildings" commercials. Concept book: `leads_research/SHOWCASE_CONCEPTS_2026-12-01.md`.
- **Hook in second one:** an impossible camera move, a jump in scale, or one material turning into another.
- **The product or core idea is the hero.** People appear only small or seen from behind, always photoreal (§11b); no crowds.
- **One continuous transformation or one-take journey:** 5 s clips handing over on matched frames (the last frame of a clip is the next clip's keyframe).
- **One visual language per brand, never reused:** fluid, smoke, light trails, macro liquids and so on, always photoreal (owner's verdict of 2 Dec, §11b).
- **Use LTX's strengths:** camera moves, fluids, particles, smoke, light, morphs, macro; always photoreal (§11b). Avoid close-up hands, generated text, faces in objects, crowds and violent physics; keep the motion moderate.
- **Real products from the official photo** via a Qwen keyframe. Logos, claims and names are added in post. No invented features; no medical or efficacy claims.
- **Model per shot:** dev for the 1–2 hero transformation shots per film (≤ 1/3 of clips, 2 candidates each). Distilled for the rest, spin-offs, bumpers and native 9:16.
- **Deliverables:** a 20–30 s film plus a 6–10 s spin-off and a 6 s bumper; 16:9 and native 9:16, composed for both crops.
- **Sound and music:** our own ACE-Step (MIT) music bed only (§0b); model-made sound is dropped, because it can contain voices. A voice-over only when the customer asks.
- **Labelling:** an AI note from frame 1. Our studio line only on our end card. Uncommissioned films end with "Concept film · not commissioned by <brand>".

### 11b. Lessons from the first showcase run (1–2 Dec; `showcase/`, review notes `showcase/RENDER_REVIEW_2026-12-01.md`)
- **Owner verdict 2 Dec: no childish looks.** Tin toys, miniature or tilt-shift toy towns, a toy ship in a bottle and giant cartoon props
  (figs on a beach) read as childish and were pulled (Quick, Dyness, Smokva, Ship in a Bottle). Premium and photoreal only: real
  materials, real scale, real light. Fluid, smoke, light-trail and macro-liquid films passed (Riviera, Clonakilty, Eldrive, Swiss Arabian).
- **Keyframe review before any render** (`kf_sheet.py` contact sheet; rejects regenerated from `showcase/kf_fix.py`). 8 of 88 failed at
  first: stray generated text in empty sky (fill the frame instead of leaving empty sky), a different product than the official one,
  garbled labels, cropped products. A Qwen edit with "remove any text" can also strip a real label: name the label colour in the prompt.
- **End keyframes must show the same object as the start.** A shot whose end keyframe showed a one-mast sloop morphed the three-masted
  ship mid-clip, and the next shot inherited it. Build end keyframes by editing the approved start keyframe (same object, new scene).
- **Timing on an RTX PRO 6000 96 GB:** LTX-2.5 distilled (8 steps, CFG 1) ≈ 56 s per 5 s clip; LTX-2.5 dev (30 steps, CFG 3.5; the older int8 file, the bf16 file of §1 is faster) ≈ 256–280 s
  (≈ 4.4 min). 95 clips (65 distilled + 30 dev) ≈ 3.5 h.
- **ComfyUI fails silently after ~3 h of LTX:** `hostbuf_reserve_address_space: mmap reserve failed`, then every job fails in seconds
  ("cannot reshape array"), so the queue looks finished. Restart ComfyUI between batches and count outputs per film (`ls out/<film>`),
  never trust "RENDER_DONE" lines alone.
- **Clip review is still needed after keyframes pass:** dev candidates differ a lot (one melts the product, the other is clean); keep
  both candidates for hero shots. Where a defect appears late in a clip, trim the clip to the clean part instead of re-rendering.
- **Generated labels and packaging text garble on push-ins.** Close on the official product photo (trimmed to the product, on its own
  white field) instead of a generated pack shot.
- **Edit:** hard cuts between shots; dissolves between two different framings of the same object read as a ghosting defect. One 0.4 s
  fade into the end card. 9:16 end card: studio line at 64 px so it fits 1080 px. `xfade` after `concat` needs `fps=24,settb=1/24` on both inputs.
- **Music:** ACE-Step 1.5 on the render box after the renders (stop ComfyUI first). A box stopped mid-download leaves a model folder
  without weights and ACE fails every job at "Loading checkpoint shards": delete the partial folder, `hf download ACE-Step/acestep-5Hz-lm-4B`.
  Check takes for silence and loudness (`silencedetect`, `ebur128`) and let the owner listen; final mix −16 LUFS (§0b).
- **Interruptible boxes get outbid:** the relay puller (`showcase/sc_pull.sh`) copied every clip as it finished, so the outbid cost
  nothing. To resume a stopped bid box: raise the bid (`PUT /instances/bid_price/<id>`) and then `PUT /instances/<id> {"state":"running"}`.
  A restart re-runs onstart, which starts a fresh 5.5 h watchdog: finish with `touch /workspace/DRAINED`.
- **The onstart watchdog runs as `/workspace/watchdog.sh`;** to extend it, kill that PID (found with `ps -o ppid=` of its `sleep 60`) and
  start a new loop. Never run `pkill -f <pattern>` in a command line that contains the same pattern (it kills its own shell; happened again 1 Dec).
- **Pitch pages for one concept film:** `showcase/build_pitch.py` (pitch_v3 with its own copy, no 4-week plan, which with one film repeats
  one caption 16 times) and `showcase/deploy_pitch.sh` (Mumbai `/opt/stacks/ai-studio-pitch/site`, checks page, PDF and film return 200).
  Tokens: scratchpad `cut/page_tokens_new.json` plus a private copy in `/opt/bd_work/private/` (the scratchpad copy was lost once).
- **Costs of the run:** Vast ≈ $3.60 for keyframes, 101 clips, re-rolls and music.

## 12. Guided renders, sizes and repeatability (25 Dec 2026, from three tutorials + the official card)
Evidence, limits and the adopt / try / reject table: `docs/LTX25_VFX_TUTORIALS_LEARNINGS_2026-12-25.md`. The tutorials were read as transcripts, not watched.
- **Size:** one-stage LTX needs both sides divisible by 32; two-stage and Layout-To-Render need **64**. Safe for both: 1280x704, 704x1280, 1920x1088.
  1536x864 is one-stage only (two-stage: 1536x896). 1280x720 fits neither. Frames stay 8n+1.
- **Layout guide (official method):** grey blocky playblast, strength 1.0, first frame = the finished look made from the first layout frame. Prompt the look, not the geometry.
  It copies the shapes it gets, so a client product needs a camera-only guide or proxy geometry from official photos or CAD, never generic blocks.
- **Holding the look:** a middle and a last keyframe help the picture hold through a layout shot *(official card)*.
- **Repeatability:** record model sha256, ComfyUI and node commits, workflow and seed with every delivered film; unload models before a run that must match an earlier one.
  Installer with fixed versions: `render/clean_box/` (README there). Passed on one GPU box on 25 Dec: same job twice, 121 identical frames (the distilled int8 model; the full model is not tested). A second box is not tested. `setup_full.sh` still installs the newest commits.
- **QA addition:** put the first and last frame of every clip side by side: same person, same colours, same number of parts and limbs, same light on the set. Then watch the critical second in slow motion:
  a correct last frame does not prove a correct clip.
- **Comparing models or seeds:** label the clips A, B, C and score them before looking at the names.
- **Engine:** LTX-2.5 stays the default. Explosions and mechanical assembly are its weak spots; a Wan 2.2 trial on such a shot needs the owner's approval first.
  *State on 1 Jan 2027:* Wan ran on the dragon swoop (§16.3) and, with an edge guide, on the gearbox (shape kept) and, with a depth guide, on ATP synthase (failed) (§15; `docs/EXACT_3D_TO_AI_VIDEO_2026-12-25.md`, section 7); it has not run on an explosion. The chain-of-causes text gave LTX a real collapse (§13), and mechanics stay in Blender (§14).

## 13. Directing and approval order (25 Dec 2026, from six more tutorials)
Evidence and the adopt / try / reject table: `docs/AI_FILM_TUTORIALS_LEARNINGS_PART2_2026-12-25.md`. Read as transcripts, not watched.
- **Before gate 1:** the story is settled. Changing it later wastes finished clips.
- **Three gates, in this order:** (1) cheap moving preview (grey previz), (2) storyboard strip of keyframes, (3) final render. No final render before 1 and 2 are passed.
- **Brief every shot with:** place, action beat by beat, mood, **size** (see "Huge things" below), **weight** (what bends, what stays still), camera and why it moves, sound.
- **Look block:** the same four headings open every prompt of a film: light (colour, direction and what it falls on; name its source only if it may appear in the picture), colour, camera (place, height and movement only), film. The film heading stays the same in every prompt; light and colour follow the place, the camera follows the shot. (In the source S9 the lens stays the same too; we leave the lens out, see the next line.) *State on 2 Jan 2027:* used in the test of 27 Dec only; the LTX dragon prompts of 27 and 28 Dec have no such headings.
  **Never write "lens", "50 mm" or a camera part in an LTX prompt:** real camera lenses stood on the table in 3 of 3 clips (27 Dec). Write "seen from table height, close" (our advice, not tried yet). Name a colour only on the thing that should have it.
  Write rules that can be carried out, not "cinematic" or "moody".
- **Push-in:** a short sentence is enough. "The camera zooms in on X" went closer than the long description with a fixed lens (3 of 3 pairs, 27 Dec, one scene). "The camera moves in on X" is our own rewording and was not part of that test.
- **Huge things:** write "gigantic": it gave a whale as big as a house block over a city street (3 of 3, 27 Dec; one subject). The text that compared it with cars, roofs and people made it small (3 of 3). Showing it from far away is our advice, not tested.
- **A changing feeling** is written as steps in order: reads, frowns, stops, understands, smiles (4 of 4).
- **Props:** say where each prop is in every shot and when it moves.
- **Locations first and empty:** leave room where the action happens, and keep one shared light for the whole film. If a place is seen from inside and outside, make both stills before any video.
- **One picture, one job:** each reference shows the place, the person or the product. A camera move must reveal something new.
- **Wrong position (person in the road, car over the line):** repair the picture first, not the text. The right place must be clearly visible and seen from a viewpoint that makes it obvious.
  In S11 text changes failed in 10 of 13 clips; a new background worked in 8 of 8 (another model; it agrees with our portal film). Evidence for this and the next four rules: `docs/AI_FILM_TUTORIALS_LEARNINGS_PART3_2026-12-26.md`.
- **Brief is not prompt:** plan with the full brief, then write only what the camera can see. Cross out actions outside the frame and every object that must not appear. LTX prompts stay literal and in time order, up to 200 words *(official README)*. *State on 2 Jan 2027:* three of the five LTX prompts in `hero_test/` are longer (`land.txt` 286 words, `swoop.txt` 222, `touch.txt` 207), and `clip.sh` does not count. Count the words before a paid take.
- **Effects** (explosion, splash, fire) are written as a chain of causes: what bursts first, what it pushes, what falls after (S14). Never "explodes": it gave only a little dust (tested 27 Dec).
- **Contact between bodies or objects** must be said in words ("both hold the bag and pull in opposite directions"); a guide with simple shapes cannot show it.
- **Gate 1, the moving preview, shows the whole film with its cuts,** built from the shot table. Lengths, rhythm and camera are changed there, never by re-rolling a finished clip.
- **Fixing a take:** name the fault, then restate size, path and end state in positive words. Leave the rest of the prompt alone.
  Test only the faulty part in a 5 s clip, then keep the fix as a rule for the whole film. A frame from the approved take is the best reference for the next one.
- **QA addition:** effect before its cause, shadow left behind, wet ground without a splash, extra cars, head turn before the event, unasked camera move, action repeated twice, invented logo on clothing, object folding into itself, wrong size, foot sliding off its support, jump towards the last frame.
- **Watermarks:** never remove another tool's watermark. Free generator sites are not used for studio or client work.

## 14. Shots built on a 3D scene (25 Dec 2026, from pull requests 123, 124 and 127 and our first GPU run)
Method and test plan: `docs/WIREFRAME_VIDEO_METHODOLOGY.md`. Tool map: `docs/VIDEO_WORKFLOW_TOOLKIT_2026-12-24.md`. Box: `render/studio_box/README.md`.

**Choose the route first**
| The shot needs | Route | State |
|---|---|---|
| Every part exact: mechanics, molecules, client CAD | Render the final picture in Blender; no video model | two films rendered 25 Dec |
| An exact camera path; subject simple and rigid; its shape may be approximate or matches approved geometry | Grey clay guide + LTX-2.5 Layout-To-Render at 1.0 | **works** (25 Dec): ten portal shots and the gearbox followed the clay. Not yet tried on a real client product |
| Calm product, atmosphere, food, people | Keyframe + text | default |

- **Never feed only keyframes for an exact object** (`docs/EXACT_3D_TO_AI_VIDEO_2026-12-25.md`, the merged method with models and licences). Three layers: the whole moving guide from Blender, two or three repainted keyframes,
  and the real Blender object with its shadow laid back on top. Only the last layer guarantees the shape. If the object fills the frame, finish in Blender and use AI for the background only.
- **Tools:** `render/blender/passes.py` (clay, edges, depth, normal, part map, object on transparent) and `render/blender/geometry_check.py` (does the clip keep the true edges?). Then count the parts by eye: the check cannot see an added part.
- **Low-poly and wireframe guides** are for shots without exact claims: cars, buildings, portals. Give the model clean edges, not a mesh with every triangle.
- **Exact first and last frames do not hold the middle.** LTX got both from Blender for the gearbox, and still added a fourth planet gear and melted teeth (one clip, distilled model, no layout guide).
- **Clay guide:** grey shapes, camera and object motion only. Leave out light, dust and glow; the keyframe and prompt carry those. Give the set some detail, or a glide shows no movement.
  Simple blocks are enough *(official card)*; in our test of 26 Dec only for trying movement, so in the final guide the visible things keep their real outline (§15). Leaves and grass worked in our ten shots.
- **Client products:** the clay shapes appear in the film. Use geometry from official photos or CAD, or do not use this route. Depth and edge guides are a fallback only: that adapter is trained on LTX-2.3.
- **Keyframe:** repaint the first clay frame with an image editor (Qwen-Image-Edit-2511), same framing, owner approves. The grey frame itself is never the keyframe.
- **The first picture decides the clip.** Recipe: Qwen-Image-Edit-2511, 30 steps, CFG 4, started from the 3D frame at strength 0.95. Write the text from the 3D frame itself, name which end of the car is seen, and leave out what is not there.
  Repair one small thing per instruction. Approve all pictures before any clip.
- **The clay guide holds shape, not colour.** In four of our five guided ATP clips the one red ring segment became two, so the clip showed a false rotation although it looked right. Where colour carries meaning, use the Blender picture.
- **Look at frame 0 of every shot** before rendering. One shot opened with the camera inside a pillar.

**Tests that can be trusted**
- **Check the scorer on cases with a known answer first** (`ab_test.py selftest`), then score the guide against its own plan. A low score there means the scorer does not fit the shot: judge by eye. Portal shot 4 scores +0.98, shot 3 scores -0.25.
- **Three seeds per variant.** The guide wins only if its lowest score beats the median of text-only, and the owner likes the clip.
- **Change one thing only.** Guided and text-only clips must use the same pipeline, weights, size and seeds.
- **A tool that cannot do the job must stop.** `ltx_batch.py` once ignored the guide and saved text-only clips under a guided name. Compare guided and text-only clips; identical files mean the guide was not used.
- **A document can be older than the code.** Check the code and the latest merge before repeating "still open".
- **One client, one chat.** An assistant with memory put earlier private conversations into a new film (S16). Never plan two clients in the same chat with memory.
- **Repository is public (checked 25 Dec).** No client data, keys, private links or unreleased pitches in it, its pull requests or its comments.

## 15. Best use of the material the owner supplied (25 Dec 2026)
The record for sixteen tutorials (S1-S16, read as transcripts, not watched), pull requests 123, 124 and 127, and our own GPU run. Evidence and minute tags are in the documents linked from §12, §13 and §14; S11-S16 were added on 26 Dec.
"Proven" means that we ran it ourselves. Everything else is a presenter's or maker's claim until our own test.

**Main conclusion.** Rendering is cheap; good clips are scarce. S9 kept 46 of 355 clips, about 1 in 8; S11 kept 32 of a little over 100, tests not counted. At our measured speed, 355 LTX clips take about 9 hours and $5. Reviewing them takes far more.
So the best route improves the decision before the render and the choice after it. A new video model comes last.

**Order of work for every new film**
1. Story and look block settled (§13). 2. Route chosen per shot (§14). 3. Moving preview (grey previz) of the whole film with its cuts, approved. 4. Keyframes on one strip, approved.
5. Render: one or two takes for a normal shot, two for a hero shot (§11). More only with the owner's yes (we once estimated up to eight from S9, never tried). 6. Blind choice (A, B, C), then hard trimming to the clean seconds. 7. One steady music bed, outro. 8. Watch the finished film **in motion and listen**. 9. Gate.

**Where each method belongs**
| Method | Best use for us | Why | State |
|---|---|---|---|
| Blender, final picture | machines, exploded views, cutaways, molecules, client CAD | parts keep their shape and number; no video-model licence or flicker | **proven**: two films live |
| Brief with weight and cause (S5, S9, S10) | every shot | costs nothing, and these are the faults that make AI look fake | **cause tested 27 Dec: better in 2 of 2 clips, one scene**; size comparisons lost, see §13 |
| Look block with four headings (S9) | every film, for light and colour | one look over many clips; a 500-rule style file failed there | **tested 27 Dec on LTX**: light, dark room and camera move came as asked in 3 of 3; the lens heading is dropped, "camera" names only place, height and movement (§13) |
| Grey clay guide + Layout-To-Render (S1, PR 123-127) | camera path and layout: cars, places, portals, simple products | camera, objects and cuts are decided in free 3D before any render | **proven** on ten portal shots; without it the path was wrong in 6 of 6 clips (26 Dec) |
| Exact Blender object over an AI background | gearbox, ATP synthase, client product with an AI room or landscape | the object is never redrawn | **proven**: 0.94 gearbox and 0.92 ATP on the shape check, same as the true film |
| Blender keyframes alone, then LTX | nothing with exact parts | gears changed in number and teeth melted; 48 % of the true edges in place (shape and timing together), the real film reaches 93 % | rejected for exact objects |
| Code animation (S10) | maps, diagrams, line-drawn explainers | sharp lines, one continuous move, no invented parts | try; never for people |
| Alpha Gen (S1, S2, S15) | real label, logo or end-card text behind a moving subject; one clear subject, 8n+1 frames, at film size | keeps names real instead of generated | **tested 26 Dec, usable**: 6 of 6 right; clean the light rim on dark backgrounds, give a car a new ground shadow (`docs/AI_FILM_TUTORIALS_LEARNINGS_PART3_2026-12-26.md`, section 13) |
| Day-To-Night add-on for LTX-2.5 | night version of a finished daylight film | movement and place stay | **tested 26 Dec, first choice for night versions**: 3 of 3 held; look for added lamps on the product |
| Wan 2.2 (S3) | one explosion or one physical assembly shot | LTX is weakest there, but Wan was about 7.7 times slower | only if Blender cannot do the shot; owner approves the spend. **Own runs:** swoop, 2 clips: real dive, but a new place after 3 s and one total failure at 20 steps (§16.3); gearbox with an edge guide: shape kept, colours changed. The explosion claim is still S3's alone |
| Character LoRA in a mask (S1) | a recurring person | the look leaks onto everyone else in the shot | only for a project with one fixed character |
| pi-H3, 4 steps (S8) | only if the owner reopens H3 | 14 times faster than H3 at 20 steps in the presenter's timing, but the same territory limits | parked |
| Preview tool: three.js (`render/previz`) for camera, place and rhythm; Blender for exact parts | every guided shot | changes cost the time, not the first version (S12); ours makes 121 frames in about 20 s, so C++ previews add nothing | in use |
| Reference sheet with front and side face equally large; thoughts in order for a changing expression (S11) | films with a recurring person | said to hold the face better when the angle changes | try on LTX when a film needs it |
| MAGI-2 full / MAGI-2 preview | none / creature flight and landings, a long body action, readable numbers (an exploding number needs its own clip from a picture of it, section 16.9); 10 s from one picture | full: non-commercial licence; preview: Apache 2.0, 96 GB card, about 17 min and $0.39 per 896x512 clip, own 1080p finish unusable, 12.5 pictures a second (section 16.9) | not used / **tested, better than LTX on two dragon shots** (five clips, one reviewer, not blind); **the New Year film made with it was accepted by the owner on 1 Jan 2027** |
| SeedVR2 7B | sharper and larger version of an approved take | kept face, prop and movement at 512x896 -> 1088x1904; LTX as a detail pass gave almost nothing and the LTX enlarger changed the person | **tested 1 Jan 2027, in use**; compare every face with the small take |
| SANA-Video 2.5 (NVIDIA) | none now | fast version: NVIDIA's pages disagree on the licence, treat as H3 material; about level with LTX-2.5 distilled on 5 s clips at 8 steps; weak at action (section 16.10) | not used |
| HappyWan, Muse Video 2, Seedance 2.6 (S5, S6, S9, S11, S12) | none now; keep their directing lessons | hosted only; S6 and S11 were sponsored, and S5, S9 and S12 promote an offer or an own course | not used |
| VoxCPM2 designed voice (ComfyUI_RH_VoxCPM) | spoken customer version on request, in its 30 listed languages | a new voice from a description, no real person copied, Apache-2.0; **Macedonian failed our test: use Gemini.** Freeze one levelled take and pass its exact words with every line (`docs/SYNTHETIC_VOICES_VOXCPM_2026-12-25.md`) | tested 25 Dec: 140 English lines without a wrong word; **voices A to F are samples, not our set voices (owner, 26 Dec)**: choose a voice per film, only when a customer asks for speech |
| Free generator sites, HDR pipeline (S4, S16, S1) | none | unclear terms and watermarks; we deliver one normal 720p file | rejected |

**Tests worth paying for, in this order**
0. **Done 25 Dec:** gearbox and ATP synthase, four routes (`docs/EXACT_3D_TO_AI_VIDEO_2026-12-25.md`, section 7), and the ten portal shots.
1. **Clay guide on one real client product**, with approved geometry. Not yet tried. **Still the first open test on 1 Jan 2027:** it is the only one that serves paid client work directly.
2. **Done 27 Dec** (`docs/AI_FILM_TUTORIALS_LEARNINGS_PART3_2026-12-26.md`, section 15.1): size, chain of causes, ordered feelings, look block, push-in, camera at rest. Two to four seeds each.
3. **Done 26 Dec** (`docs/AI_FILM_TUTORIALS_LEARNINGS_PART3_2026-12-26.md`, section 13): guide detail, stop line, night, style words, cut-out, night add-on. One scene each, judged from stills: a direction, not proof.
4. **Open on 1 Jan 2027, in this order after test 1** (`docs/KNOWLEDGE_CONSOLIDATION_2027-01-01.md`, section 10): MAGI-2 at 25 pictures a second; MAGI-2 twice with one seed, once more with the reworded text of 1 Jan, then 30 and 40 steps against 50; LTX clip length against the Duration Predictor. Each needs the owner's yes.

**Rules from these tests**
- **Every shot with a planned path gets a guide.** Boxes are enough to try movement. In the final guide the visible things keep their real outline, otherwise grey blocks can stay in the picture.
- **An exact stop or position needs both** a view that shows the gap and a text with distance, early braking and final state (4 of 4; other combinations 2 of 12). A hint only: grouped after seeing the result, and the diagonal start picture also had two false white lines.
- **Lay each repaired start picture beside its 3D layout** and count lines, signs and objects before rendering. The image model invented road markings.
- **Keep the word "tripod" out of prompts**; write "the camera stands still". A tripod appeared in three of the 18 clips that had the word. (LTX clips. Our own MAGI-2 prompts of 31 Dec still said "on a tripod" for turn 1 and all three landings; no tripod was noted in those takes. Reworded on 1 Jan 2027.)
- **Style words changed nothing visible** once guide and start picture were given (3 pairs, stills, judged by the agent; the owner's blind choice is still open). Put the effort into the picture.

Do not start with Wan, LoRA training or new hosted models: they serve few shots.

**Checks added from S10:** motion must have a visible cause; solid parts must not pass through each other (measure this in Blender scenes); still pictures cannot approve a film.

## 16. Creatures and fantasy: from one picture to a sequence (27 Dec 2026, own box)
**The film these rules come from was REJECTED by the owner on 27 Dec ("catastrophic"). They avoid some faults; they do not yet make a good creature film.** Never reuse its clips.
Faults listed after a dense review (8 pictures per second); the agent had missed or praised most of them and had noted the bird-like horde before: in flight the body hangs upright like a puppet; the tail is a stub and grows metres on landing; the body roughly doubles in size at touch-down; the battlements vanish; the portal dragon sits like a statue; the horde looks like birds; the second king looks pasted in; the camera hardly moves; no shot shows the real Skopje.
**So:** (a) one shot must be good and approved by the owner before a second is made; (b) review creature clips at 8 pictures per second for size, tail, legs and posture, not from 16 moments; (c) S14, our model for this, used real drone footage and another video model (hosted). We had neither, so this was never a true replica.
**(d) A big flyer swoops up to its perch:** dive below the height of the tower, glide up, lose speed, touch softly. Never write "drops" or "with his full weight". Write the path second by second and show it to the owner as a drawing first. **Scope, 1 Jan 2027:** this comes from one rejected LTX film. The MAGI-2 landings of 31 Dec contained these phrases: landing 1 "drops" after a described braking (the owner praised that take), landings 2 and 3 both phrases, for the one single impact the owner asked for. The agent noted no brick-like fall in them; the owner has given no verdict on landings 2 and 3. Our four LTX touchdowns of 28 Dec (16.7, `touch.txt`) said "drops straight down" too, from a start picture in which he already brakes: the agent called none of them brick-like and two of them the best of the round (no owner verdict). So the missing path, not the two words, may have been the cause. "Touch softly" is the default for a natural landing; a wanted heavy impact is written as one. The words stay out of new prompts until the old text has been run against the new one (section 15, open test 4).
Full list of faults and causes: `docs/SELF_AUDIT_2026-12-27.md`.
Built for the dragon film: seven shots, 29 s, about four hours of box time with all tests. Full table of rules and faults: `docs/AI_FILM_TUTORIALS_LEARNINGS_PART3_2026-12-26.md`, section 17.2. Tools: `render/studio_box/queue_test/`.
1. **Picture first, no 3D animation.** Our hand-animated 3D preview of the dragon moved like a robot and was rejected by the owner. A creature clip with a 3D guide was never made. The video model makes the movement from a good picture and a short text with one action.
2. **Design the creature as a picture and let the owner choose** before any clip. Its crown grows out of its own horns.
3. **The creature stands in the first picture.** An empty first picture gave another dragon (2 of 2). Add a last picture when the end pose must be sure (16.7). A second named creature also needs its own picture.
4. **Make the last picture by editing the first,** then line both up in size and place.
5. **The last picture of one shot is the first picture of the next** when the place stays the same: a cut without a jump.
6. **A close shot carries every change of light or place,** and the creature looks to where the next shot shows the thing.
7. **A crowd comes from the open portal and short text,** without a last picture. The dragons came out small as birds; the text had asked for "the far ones as small as birds" (one of its two versions also for a few that pass close to the tower), so the wording may be one cause, not proven. Idea, no clip made yet: place large ones near the camera as pictures (the edited last picture with near dragons looked like a collage).
8. **Cut each clip before it runs empty;** the last 1 to 2 s are almost still.
9. **One place for the whole film.** Decide the tower, the city and the light before the first clip. This was our largest mistake: three towers and two times of day in one film.

### 16.1 New start of the dragon on the Kale (27 Dec 2026, evening; files: `render/studio_box/hero_test/`)
- **Place first.** The Kale people recognise is the two square towers on the long wall with Vodno behind, not the round tower at the road bend. Camera from the map-true 3D scene, look from Qwen-Image-Edit-2511. Starting from the layout picture (hold 0.9) keeps the geometry but stays plain; free start (hold 1.0) moves the camera a little and gave the storm-light look that we use.
- **Use the full LTX-2.5** (dev, bf16) through the maker's own `ti2vid_two_stages`, 1920x1088, with extra generated keyframes. All dragon clips before this used the small distilled int8 file. 121 frames took 559 s on an RTX PRO 6000 Max-Q (96 GB) while pictures were made on the same card.
- **Result of the one test clip (start picture only): fails as a landing.** Wing beat, weight and skin look much better than before. But he claws at the wall, slides down its side and hangs there; the horn rings multiply; the face goes dark. One start picture is not enough: give the landed pose as the last picture too.
- Pictures with two inputs take 164 s each. Free download traffic matters: one offer charged $0.013 per GB, about $2 for our files; check `inet_down_cost` before renting.
- `whl.natten.org` showed a stranger's page on 27 Dec 2026. Install nothing from there; the decoder falls back to Triton.
- Ranking read on 27 Dec 2026 (Artificial Analysis, image to video, v2.1, with audio): Kling 4.5 Preview 1, Seedance 2.6 2, Muse Video 2 4, MiniMax H3 13, LTX-2.5 Pro 42 and Fast 43. It does not test creatures or flight. Hosted models need the owner's yes each time.
- Eight keyframe prompts for the owner to make in Grok: `hero_test/GROK_KEYFRAME_PROMPTS.txt`.
- **All keyframes of one shot come from ONE base picture** (27 Dec 2026). The owner's Gemini pictures 4 to 7, each edited from picture 4, match the same place exactly (1,565 to 2,217 consistent points, shift 0). Pictures 1 to 3, made from the older master, match it in only 4 points: other walls, other camera. Check every set with `hero_test/keyframe_match.py` before paying for video. Pictures that do not match are separate shots with a cut, never start and end of one shot.
- **Look at the eye line in every keyframe.** The portal must stand in front of the dragon's snout with free sky between, never behind the head.

### 16.2 Landing with the owner's Gemini keyframes (27 Dec 2026, 21:00 UTC): swoop rejected
Full LTX-2.5, two stages, 1920x1088, 8 to 10 minutes per clip on an RTX PRO 6000 Max-Q. Prompt `hero_test/land.txt`, queue `hero_test/q2.sh`, picture work `hero_test/path/` (cut out the dragon, clean the stage, place him along the path).

| Version | Pictures | Result |
|---|---|---|
| T1 | start only | fail: slides off the wall |
| L1 | 4 (far, low, brake, landed), strength 0.9 | fail: small dragon freezes, a second one drops in from above |
| L3 | 6 (two climb pictures added), strength 0.6 to 0.8 | fail: hangs in the air, lands twice |
| **L4** | the same 6, strength 0.8 to 0.9, 16 to 24 frames apart in the climb | touchdown usable; **swoop rejected by the owner (27 Dec 2026): "a stiff model enlarging in size"**. Also: nose on the stones, soft face in fast moments |

- **The size must grow in steps.** From about 0.2 to 0.55 of the picture width in one gap the model invents a second creature. Keep each step to about 1.6 times. *(From one failed clip, L1; the number of pictures and the direction of the dragon changed in the next version too, so the cause is not proven.)*
- **Every picture on a flight path must move forward.** In the first set the dragon faced away from the landing place; moving the cut-out within the owner's own pictures fixed it for free.
- **Middle pictures: replaced on 28 Dec by 16.5 (no picture in the middle).** In this round L3 (0.6 to 0.8) hovered and landed twice and L4 (0.8 to 0.9) did not. That is one clip each, with another seed and length, so strength is not proven as the cause.
- Attach the access key first (`box.py key ID`), wait until login works, then send files.
- Whole session including download: $1.18.
- **Why the swoop failed (my fault, not the owner's pictures):** the three climb pictures are ONE cut-out pasted at 42, 68 and 100 percent, so body, neck and wings had the same pose three times. The strict setting then forced the model to keep it. **Never use a scaled copy of a pose as a movement picture.** Each picture on a path needs its own pose, tilt and view.
- **Staging fault:** he flew straight at a standing camera. Without sideways travel, tilt or a moving camera, any approach looks like enlarging. A swoop has to cross the picture, bank and show the belly, with the camera following.
- **The check missed it.** I judged one dragon, one path, one landing and called it working. Add to every creature check: does the pose of spine, neck and wings change between the steps, or only the size?
- **New plan:** three shots with cuts instead of one: side view of the dive with a flying camera, low banked pass around the tower, then the touchdown. Start pictures: `hero_test/GEMINI_PROMPTS_SWOOP.txt`.

### 16.3 Swoop: Wan 2.2 against LTX-2.5 (27 Dec 2026, 23:30 UTC)
Same single start picture (owner's keyframe 2, dragon large and from the side), same text (`hero_test/swoop.txt`), nothing in between. Runner `hero_test/wan.py`, queue `hero_test/q_swoop.sh`, setup `SETS="wan ltx"`.

| Clip | Time | Result |
|---|---|---|
| Wan 1, 40 steps, 1280x720, 81 frames | 48 min | real dive and turn, body whole; from 3 s round towers and sunny sky, wing goes through the wall |
| Wan 2, 20 steps, other seed | 24 min | total failure after 0.8 s: place gone, red flashes, dragon upside down |
| LTX 1, 30 steps, 1920x1088, 121 frames | 7 min | best wing beats for 1.5 s, then crashes on the wall and melts |
| **LTX 2**, other seed | 7 min | **best swoop so far**: beats, dives over the wall, banks, comes at the camera with open wings; slow first second, blurred middle, Kale lost after about 2 s |

- **One start picture and free movement beats many pasted pictures** (a working result: start picture, text, camera and length changed too, three of the four free clips broke, and T1 in 16.2 failed from one start picture). The enlarging fault of 16.2 is gone in both models. "LTX cannot do it" was wrong: the method was wrong.
- **Both models invent a new castle as soon as the camera leaves the start picture.** A shot that turns needs an end picture with the real place, or it must stay inside the start picture.
- **One or two actions per 5 seconds.** The text asked for five actions, and three of the four clips broke. That the actions are the cause is our reading, not tested on its own: Wan 2 also had only 20 steps and failed after 0.8 s.
- **Default stays LTX for this film:** about 7 times faster than Wan at full steps although its picture is larger (1920x1088 against 1280x720), sharper, so more seeds for the same money. Two seeds each is a hint, not a ranking; the two Wan clips also differ in steps.
- Downloading both models took about 27 minutes. Load one model per rental unless a comparison is the goal.

### 16.4 End picture for the swoop on our own box: rejected (28 Dec 2026)
Qwen-Image-Edit-2511, 6 pictures, 40 steps, about 5 minutes each on an RTX 6000 Ada (use a faster card or fewer steps). No picture shows a real banked turn. It changed daylight to sunset, painted gold bands on the wings, dropped the front legs on the flying dragons, and in three pictures made him stand on the wall. Wording fault of mine: "low golden sun" invited the sunset. For creature poses the owner's Gemini pictures stay the source; Qwen is for small repairs. New prompt: `hero_test/GEMINI_PROMPT_SWOOP_END.txt`; before using it again, reword its negatives and name only the light that is wanted ("the same daylight under dark blue storm clouds").

### 16.5 Dive, turn, landing as three shots (28 Dec 2026): the best way so far on LTX (agent's view, no owner verdict)
LTX-2.5 full, 8 clips on an RTX PRO 6000 S (Japan, $1.38/h): about 190 to 240 s per 73 to 97 frames, 11 minutes to load the model alone. Prompts `hero_test/pass.txt`, `bank.txt`, queue `q_bank.sh`, edit `rough_edit.sh`. The owner's banked-turn picture has another camera than keyframe 2, so it became its own shot.

| Clip | Picture | Result |
|---|---|---|
| **P 2** | keyframe 2 as start | **best swoop**: beat, rise, tip over, plunge past the camera; first 0.5 s frozen, fast part blurred |
| P 1 | same, other seed | alive, but hovers upright; end blurred |
| **B 2** | turn picture as start | best turn between 1 and 3 s; first second slow |
| B 1 | same, other seed | good climb at the end; body stretches in the middle |
| M 1, M 2 | turn picture in the middle, strength 1.0 | place perfect, but hangs over 1 s in the pose; M 2 has the best entrance |
| M 3, M 4 | same, strength 0.6 and 0.4 | still hangs: looser does not help |

- **The place held in all 8 clips** once the prompt kept the camera in one spot (still in six clips, turning "only a little" in P 1 and P 2) and named what stays in place. The clips were also shorter and had fewer actions than in 16.3.
- **A picture in the middle of a shot makes the creature pose there**, at any strength tested. Use a picture as the start and, when the end pose must be sure, another as the last frame (16.7). Cut off the first half to full second.
- **Shots of 3 to 4 seconds, one or two actions, two seeds.** Cut out the best 1 to 2 seconds of each.
- **Screen direction joins shots:** he leaves to the left, the next shot enters from the right flying left.
- Two takes that pass through the same picture can be joined there; speed the hang up 2 to 3 times.
- Still to solve: he turns left, but lands facing right; wing colour differs between the shots; nose near the stones; soft face at speed.

### 16.6 The lost hour (28 Dec 2026): use `render/studio_box/shoot.py` for every rented round
The first try at the new landing brought **no clips**. A picture got stuck between the relay and the box at 02:20 UTC; the start script ignored it, and the watcher then hid every error until its 65 minutes were over. The box destroyed itself at 60 minutes. Shared Vast credit went from 8.72 to 6.81. Whether anything rendered is unknown: no log was fetched.
- `shoot.py` checks that every file has arrived, prints each state, fetches each clip as soon as it is done, and always destroys the box at the end.
- It stops the round when the box is not up in 8 minutes, a file fails 3 times, the box is silent for 4 minutes, the models are not ready in 18 minutes, or no clip comes for 14 minutes. First tested with simulated failures; in real use since 28 Dec (§16.7). **For MAGI-2 raise two limits: `READY_MIN=25 CLIP_MIN=30`**, as in the rounds of 31 Dec. One take needs about 17 minutes, so the 14-minute limit would destroy the box during the first take.
- Never send errors to `/dev/null` in a paid run. Look at the first clip before trusting the rest.

### 16.7 New landing (28 Dec 2026): four clips, rough edit 2
First real round with `shoot.py`: box up to destroyed in 24 minutes (Japan, RTX PRO 6000 S, $1.34/h), 190 to 203 s per 73 frames, all four fetched. One machine in Switzerland could not start its container and was dropped after 5 minutes; the runner now sees that error itself. Prompt `touch.txt`, queue `q_touch.sh`, edit `rough_edit_2.sh`.

| Clip | Pictures | Result |
|---|---|---|
| **T 1** | braking picture as start | **best touchdown**: feet first, dust, low crouch with the nose off the stones, rises with open wings; walks to the camera and one wing turns grey after 2 s |
| **E 2** | start, and landed picture as last frame | **best finish**: tail settles, wings fold, proud stand; nose on the stones 0.75 to 1.4 s |
| E 1 | same, other seed | drops without hovering; nose on the stones 0.6 to 1.5 s |
| T 2 | start only | head stays high, but the neck grows far too long |

- **A picture as the last frame gives a sure end pose** and causes no hanging. A start picture alone gives the better action. Make both and cut from one to the other.
- **Hide a join in the same view by cutting closer** (here 1.5 times), at the moment both takes do the same thing (wings folding). The enlargement costs some sharpness.
- "Head stays high" in the prompt was followed in 1 of 4 clips.

### 16.8 HappyWan (29 Dec 2026): closed, cannot run on Vast
Full research, prices, terms and prompt rules: `docs/HAPPYWAN_RESEARCH_2026-12-29.md`. Hosted only; a test needs the owner's yes. Console-trial clips are for judging the model only: no commercial use, and never given to a third party. Prompt rules we adopt for LTX now: key action = move, direction, force, reaction; the next shot opens in the direction where the last one ended; place anchored to fixed objects; light source named.

### 16.9 MAGI-2 (31 Dec 2026): full model off (licence), preview tested
Details: `docs/MAGI2_RESEARCH_2026-12-31.md`. The full model's licence forbids any business use, tests included, without written permission. The August preview is Apache 2.0 and fits a 96 GB card. **Our test: better movement than LTX-2.5 on the dragon's turn and landing in the agent's view, not blind; the body held in both turns, but the neck grew in two of three landings; use LTX for short, quick shots and when the last picture must be exact.** Always 10 s, about 17 min and $0.39 per small clip; its 1080p finish gives a knitted texture, so do not pay for it (since 2 Jan 2027 our scripts leave it out; `FINISH=1` makes it. `magi_test/files.txt` still downloads its 13.5 GB: take the line `magi2_refiner` out before renting, the small clips do not load it). Write one single impact, damage that stays, and an action for the last seconds. It also blew up a readable "2026" and formed a readable "2027" in one uncut shot from text alone: **test the hardest story link first, in one shot, with an invented person, before any likeness work.** New rentals still need the owner's yes. **Check the licence of every new open model before renting for it.** Prompt rules added for creatures: name the anatomy ("two large leathery bat-like wings"), give every effect a target it hits, give the background its own motion, state the shot size.

**New Year test, 31 Dec 2026 (two 9:16 takes, about $1.30 with loading, NVIDIA RTX PRO 6000 at $1.34/h):** the two takes differ in text and seed (2711, 2712), so one pair does not prove which words helped.
- **Grey previz first, before any paid take.** Built free in three.js after test A, when the owner asked why there was none, it showed three layout faults of an upright shot (person hides the middle of the numbers, trail behind the body, feet cut at the end) while they cost nothing to fix.
- **Repeat body direction in every time block.** "Keeps walking" once was not enough: she turned round. "Face and chest towards us" in each block kept her front-on.
- **State the starting condition of anything that changes.** "Dark and unlit" plus "only at this moment ... catches fire" stopped the trail from burning before its cause.
- **Give the end size as a share of the picture height** ("about a quarter"). "Very wide" alone made the person a dot.
- **Stop a running take as soon as the one before it shows a prompt fault**: correct the prompt and restart; it cost about one minute here.
- **Readable numbers that must explode: start a second clip from a picture in which they already explode.** Wherever the model had to form the number from the text, it gave a sign that is written or fades in: all five takes, three from text alone and two from a start picture of the person (at best half a second of burst first). A start picture of the explosion at its peak cannot fade in and also brings the face back sharp.
- **Join the two clips in overexposure, not in a white fade** (`render/studio_box/flash_join.py`): raise the exposure so the brightest parts burn out first, cut while white, let it fall over about 0.5 s. Cut where the person has nearly the same size in both clips, and match clothes and jewellery in both start pictures.
- **Sharpening a small MAGI-2 clip: use SeedVR2 7B** (`render/studio_box/sharpen/seedvr2.sh`), tested 1 Jan 2027 at 512x896 -> 1088x1904. It kept the face, prop and movement and made eyes, hair, jewellery and fabric crisper. LTX-2.5 as a detail pass (`ltx_detail_pass.py`, noise 0.42 / 0.63 / 0.80) kept the person but stayed soft; LTX's own x2 enlarger with its full second stage changed the person in the wide shot and the shape of the prop. Do not use the LTX enlarger on real people.
- **Look at the face frame by frame near a join.** It smeared about 0.15 s before the flash; cutting earlier fixed it.
- **Count download traffic in the rental estimate.** Some hosts bill about $12 per TB, so about 100 GB of models costs over $1, more than the GPU time. Check `inet_down_cost` and download only what the test needs (SeedVR2 alone: 17 GB).
- **Fit our own track to the film, not the film to the track.** Find the loud attacks in the track and the brightness jumps in the film, slide the sections so they meet, and join sections where the sound is most alike (0.16 s crossfade). Put the last hit 0.2 s after the outro starts: that is when the logo appears.
- **Small hand actions (opening a lighter, a wrist toss): one action per shot, prop large in the start picture (advice, not tried yet).** With a tiny closed lighter in a waist-up picture, one of two takes never opened it and the other popped open within a frame or two. Four exact actions in one 10 s clip: the last ones get dropped (the fire trail was missing in both).
- **Describe a throw by direction:** hand and object move the same way; name where the fingers open. "Tosses it over her shoulder" alone gave an arm coming forward and an object flying back. The take with the step-by-step text (and another seed) had the right direction but a large wind-up.
- **One throw = say so:** one swing, one lighter leaves the open hand, the hand comes down and stays. Without it the arm went up twice and a second flame appeared.

**New Year film 2026 to 2027: accepted by the owner as it is (1 Jan 2027).** 21 s, 9:16, two MAGI-2 clips, SeedVR2, own music, studio outro. Accepted with three known faults: the flame goes out at the release and relights; ground, rubble and clothes change behind the flash; 12.5 pictures per second. Its first half also has no fire trail, which the owner's story had. Private and not published: written consent of the person shown, a legal check on the lighter and the owner's publishing approval are still open.

**Wording check before every paid take (added 1 Jan 2027).** Our own MAGI-2 prompts of 31 Dec and 1 Jan broke rules of this standard that were four days to a month old: "on a tripod", "drops", "with his full weight", "explode", and the negatives "no cut", "without turning" and "without looking back". A second agent found it on 1 Jan; the agent who wrote the prompts, and who reviewed these records the same day, had not. The scripts were reworded at once (`magi_test/magi.py`, `magi_l2.py`, `nye_test/magi_nye.py`, the last one in three more places on 2 Jan). The private New Year prompt files carry "no cut" and "explode" as well, the two that made the accepted film included; they were not reworded. The LTX text `hero_test/touch.txt` (28 Dec, seven hours after the rule) says "drops" too; it stays as it is, as the record of the four clips in 16.7. **No take has been made with the new text;** the results above belong to the old text, and `docs/MAGI2_RESEARCH_2026-12-31.md` names its commit. Before a paid take, search the prompt file and read every hit; reword it or keep it with a reason:
```bash
grep -n -i -E "tripod|\bdrops\b|full weight|explo|\bno [a-z]+|\b(not|never|nothing|without)\b|n't\b|larger than|cinematic|moody|\blens\b|[0-9] ?mm\b" <prompt file>
```
On the old scripts this finds every line named above; on the reworded ones it leaves one prompt line, the dragon "several times larger than a horse" (`magi.py`, see §13 on size comparisons); the other hits are code and description. The search does not know every bad word. Look by eye for words that draw a thing or a light nobody wants: "crown" gave a metal crown, "low golden sun" a sunset (§16.4), "round lamps" headlights on the back of a car (`docs/KNOWLEDGE_CONSOLIDATION_2027-01-01.md`, section 6). The dragon text still says "warm low sun from the left". (Search widened twice on 2 Jan 2027: the first version missed "explosion", "not", "never" and "nothing", the second "cinematic" and "moody".) **Older prompt files keep their old wording (checked 2 Jan 2027; the list is not complete):** negatives in `render/studio_box/hero_test/` (`*PROMPT*.txt`), `render/studio_box/exact_test/portal.py`, `render/studio_box/queue_test/run.py` and `render/h3_extra_jobs.json`; "cinematic" in `render/studio_box/exact_test/plates.json`. Their results belong to that wording. Reword a copy before using one again.

**Working order that came out of it (use it for the next film of this kind):**
1. Grey previz, free, approved by the owner. 2. Start pictures, approved by the owner. 3. One take per action; stop it at the first prompt fault. 4. Owner approves the small take. 5. SeedVR2 on the approved takes only. 6. Join in overexposure, after the sharpening (`flash_join.py`; since 2 Jan 2027 it takes any size, both clips the same, before that only 512x896). 7. Own music fitted to the hits, then the outro. 8. `qa_gate.py`, with the faults written down.
- **Search our own notes before a paid test.** SeedVR2 was already in `docs/METHOD_model_judging_2026-12-05.md` as the sharpener for hero films; I tested LTX first and paid for its large downloads.
- **Spending limits include downloads and disk.** The sharpness test was promised at most $1.50 and cost $1.65.
- **Consent first, not last.** Ask for the person's written consent when the photos arrive; now it holds up a dated film on its own day.
- **An accepted fault stays on the record.** Acceptance by the owner does not turn the gate's "defects" into "none".
- **What we still do not know about MAGI-2 (1 Jan 2027):** whether a take repeats with the same seed, whether 30 or 40 steps look like 50 and 50 like the maker's 100, how to reach clean 25 pictures a second, whether it holds a product or a label, and whether our wording rules, all learned on LTX, matter on it. Full sheet with every fault and workaround: `docs/KNOWLEDGE_CONSOLIDATION_2027-01-01.md`, section 3.1.

### 16.10 SANA-Video 2.5 (31 Dec 2026): not used
Details: `docs/SANA_VIDEO_2.5_RESEARCH_2026-12-31.md`. The fast version was trained with MiniMax H3 and NVIDIA's pages disagree on its licence, so it counts as H3 material (section 6). By the maker's figures it is about level with LTX-2.5 distilled on 5 s clips at 8 steps (5.0 against 5.3 s), 1.4 times faster on 15 s clips (14.7 against 20.8 s), and takes 2.9 s for a 5 s clip at 4 steps. In one person's blind test it won 5 of 20 pairs against MiniMax H3, and it was weak at action shots. Adopted for every model comparison: **same prompt and seeds, order shuffled, choose in motion before looking at the key.** Check the licence of a distilled model's teacher too.

**Hot machines (31 Dec 2026).** A Singapore box (machine 160874) sat at 84 to 86 °C and ran at 870 to 1027 of 2430 MHz: 47 s per step instead of about 19. Vast shows no temperature in the offers. In the first 2 to 3 minutes of the first clip read `nvidia-smi --query-gpu=clocks.sm,temperature.gpu,power.draw --format=csv`; if the clock is below half of the maximum and the step time keeps rising, destroy the box and take another machine (other `machine_id`). Count the paid traffic too: about 144 GB of models cost $0.40 there and about $0.20 in Japan.

### 16.11 LTX-2.5 repeats and clip length (31 Dec 2026)
Details: `docs/LTX25_REPEATS_AND_CLIP_LENGTH_2026-12-31.md`. Too many seconds for the action written in the prompt can make LTX play it again. **Set the length from the action, never "to be safe"**; the free Duration Predictor (under 4 MB, ComfyUI) gives a second opinion. Speech on customer request: voice file first, generated audio off. People and creatures always from a start picture. In QA look for actions that play twice and doubled subjects.
