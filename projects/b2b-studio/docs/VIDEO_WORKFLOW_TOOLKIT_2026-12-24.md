# Video workflow toolkit: every tool, skill, plugin and connector in one map (24 Dec 2026)

Owner request: put wireframe, low-poly previz and every plugin, skill and connector we researched, tried or may try into ONE workflow.
This file is the map. The method itself is in `WIREFRAME_VIDEO_METHODOLOGY.md`; the base rules are in `VIDEO_STANDARD_PRACTICE.md`; evidence is in
`PREVIZ_AND_REVIEW_WORKFLOW_2026-12-21.md`, `VIDEO_PIPELINE_REVIEW_2026-12-22.md`, `TOOLS_AND_SKILLS_OPTIONS_2026-12-21.md`,
`SKILLS_INSTALLED_2026-12-21.md` and `HIGGS_VIDEO_ANALYSIS_METHOD_2026-12-24.md`.
Standing rules win over every row: no mail or paid call without owner approval, back up before updates, never print secrets, positive prompts,
premium and non-slop, no private data in the repo, H3 files never leave our servers.

Status words: **USE** (in routine use) | **ADOPTED** (set up, use when the task matches) | **PILOTED** (tested once) | **READY** (installed, not yet run) | **OPTION** (researched, parked) | **EXCLUDED** (owner said no) | **BLOCKED**.

## 1. The workflow in 9 stages, with the tool for each
| Stage | Job | Tools (status) | Gate |
|---|---|---|---|
| 0 Idea | concept, titles, shot table | antialgorithm (ADOPTED, auto), video-shotcraft (ADOPTED, auto), Grill Me (OPTION, plan gates), Prompt Master (OPTION, prompt repair) | owner approves brief |
| 1 Learn | methods from tutorials and docs | youtube-to-agent (ADOPTED; YouTube blocks the cloud server, use pasted transcripts), Context7 and Microsoft Learn docs connectors (USE, library/AMD docs) | owner approves any global install |
| 2 Previz | camera and layout before GPU time | **three.js previz** (`render/previz`: beauty, `clay`, `depth`, `camera`, `wire`, `wirecam`) (USE), Blender (USE when the scene already exists there or parts must be exact), CineBox + cinebox-previz (ADOPTED, fast blocking only), cartoon-3d-short (OPTION, vertical teasers only), sprite-stacking (OPTION, games only), visualize (READY, explainer pages) | reviewer agent, then owner OK |
| 3 Keyframes | photoreal start frames | HiDream-O1 (USE, new scenes), Ming-Image-0.2-Design (ADOPTED, clean product shots), Qwen-Image-Edit-2511 (ADOPTED, repaint a clay frame, edits, official product photo into a scene; 2509 only to repeat older work), Blender (USE, exact parts), Higgsfield image models (EXCLUDED for generation) | owner approves each keyframe |
| 4 Compute | rented GPU | Vast.ai (USE, one box, hard cap, destroy after pulling; full workflow in `render/studio_box`, run 25 Dec), Modal (BLOCKED: card empty, paid use closed), AMD Developer Cloud credits (BLOCKED: form sent 21 Dec, activation pending), KVM4 relay (USE for transfers, never for H3) | owner approves spend |
| 5 Render | clips | **LTX-2.5** (USE, all generated clips), Blender (USE, final picture when every part must be exact), Wan 2.2 (ADOPTED as second model; Fun Control/Camera for guided shots), `ltx_batch.py`, `ab_test.py` (READY), MiniMax H3 (RESTRICTED: Mumbai only, geo-gated, never email/online), Seedance (EXCLUDED) | one-shot first; pull and checksum |
| 6 QA | find slop before anyone sees it | frame-sheet review at 1-1.5 fps (USE), fresh reviewer agent (USE), **Higgsfield precision analysis per shot** (PILOTED 24 Dec: about 1 credit per shot, caught 2 of 3 known defects, missed a floating bottle), NIM vision audit (USE, earlier), Slop Hunt game and key (USE) | owner decides every removal |
| 7 Edit and finish | splice, end card, audio, captions | ffmpeg skills (ffmpeg-llm: ADOPTED, auto), `splice_shots.py` (USE), ACE-Step music (USE, owned), Remotion/captions skill (OPTION, teasers), HyperFrames connector (OPTION, animated end cards; needs owner present), OpenCut (OPTION, human touch-ups), Reanimate (OPTION, default no) | owner approves final |
| 8 Ship | publish, mail, track | Mumbai VPS + nginx + Cloudflare purge (USE), YouTube Data API/channel (USE, owner's go-ahead per change), `build_email.py` v3 and `send_eml.py` (USE; send only on owner approval), Hostinger Mail and Gmail connectors (USE: read inbox, drafts), brand-voice enforcement skill (ADOPTED, auto), Humanizer / Copywriting / STE (OPTION, copy polish with fact check) | owner approves each send |

## 2. Wireframe and low-poly previz: how they fit
- **Low poly (beauty/depth)** answers "is the shot worth making and does the camera work". Fast, free, CPU; also the source of exact depth.
- **Wireframe (`wire`, `wirecam`)** is an edge-style guide for the same camera path: lighter than depth, easy to read for layout, and the natural candidate for a Canny-type control. Camera-only versions for client products.
- **Clay (`clay`)** feeds LTX-2.5 Layout-To-Render, the adapter made for previz input. First candidate; depth and edge guides are the fallback (methodology, section 5).
- All guides, previz stills and clay frames are guides, never keyframes or deliverables.

## 3. Connectors and plugins available in this workspace (what we do with each)
| Connector | Use here | Notes |
|---|---|---|
| Hostinger Mail MCP | read, search, file mail; sends only with approval | SMTP send of big mails runs from Mumbai via `send_eml.py` |
| Gmail MCP | AMD and vendor mail checks | read first, never send without approval |
| Google Drive | owner notes and token files (read only) | never copy secrets into the repo |
| Higgs MCP | **only** `video_analysis_*`, `balance`, `transactions`, `media_upload/confirm` for QA | generation tools EXCLUDED |
| HyperFrames (HeyGen) | OPTION for end cards | tools need the owner's panel flow |
| ElevenLabs | OPTION for voice; films are music only | paid; owner approval |
| Hugging Face | model repos and weights lookup | read |
| Supabase, Vercel, Zapier, Wix, Shopify, Adobe Express, Canva, Figma, Gamma, Lucid, Postman, Todoist and others | available, NOT evaluated for this workflow | evaluate only on a concrete need |
| Browser/Playwright | screenshots, site checks, email previews (USE) | Chromium is preinstalled |

## 4. Open trials (what we will try next, in order, all owner-gated)
1. A/B test, stage 1: A text-only and A2 text-only in the same pipeline against F clay with Layout-To-Render (9 clips; A2 still to be built). Stage 2 only if F fails: B depth-camera, E edges, optional Wan Fun Camera. Decides whether any guide goes into production.
2. Higgsfield analysis over the 40 branded films and every new render (about 1 credit per shot) as a standing QA pass; add to CLAUDE.md auto-use if the owner agrees.
3. Prompt Master on 5 prompts; Humanizer + Copywriting on 2 email drafts; STE on one runbook (all free, reversible).
4. HyperFrames for an animated end card; OpenCut only when its headless mode ships.
5. AMD compatibility shot (LTX-2.5 on ROCm unproven); Wan 2.2 is the fallback.

## 5. Things that must stay true when tools are combined
- A tool that uploads media to a third party (Higgs analysis, YouTube) gets only files that are already public or owner-approved, never H3 files or client private material.
- Every automated finding (analysis, vision audit, reviewer agent) is a candidate; a person decides before anything is removed or re-rendered.
- One standard per job: three.js previz (Blender only where the scene already exists there or parts must be exact), LTX-2.5 (not several engines), v3 motion email (not older looks).
