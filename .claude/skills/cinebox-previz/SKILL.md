---
name: cinebox-previz
description: Plan camera moves and shot timing in free local 3D previz before spending GPU time on LTX 2.5 / WAN 2.2 renders. Use for any film or shot where camera motion matters (glides, tracking, reveals, crossings), when the owner asks for a "low-poly render", "previz", "camera plan" or "storyboard video", and before writing LTX prompts for a new film.
---

# CineBox previz (free, local) for the AI film pipeline

Tool: `tools/cinebox/` (vendored, MIT, pinned commit in `tools/cinebox/UPSTREAM.md`, reviewed 21 Dec 2026). A local C++17 3D
renderer: you write a shot table and a `draw()` function, it renders silent MP4s or single frames. No network, no GPU, no cost.
Richer alternative for hero shots: `projects/b2b-studio/render/previz/` (three.js, detailed models, shadows, portal example).

## Update 22 Dec
See projects/b2b-studio/docs/VIDEO_PIPELINE_REVIEW_2026-12-22.md. CineBox is for fast blocking only. The standard previz is render/previz (three.js), which now exports a grey depth guide (`node render.mjs <shot> depth`).
Use previz only for camera-critical shots (decision rule, section 6 of that file). A depth guide for a client product carries camera motion only, never product shape.

## Where it sits in the pipeline
1. Concept approved (owner) -> shot table with durations and lenses (matches the job file, e.g. fs01..fs05).
2. **Previz here**: `cd tools/cinebox && sh cinebox <film> --preview` (640x360, seconds) -> review contact sheet -> `--full` for 1080p.
3. Independent check: a fresh read-only subagent reviews the contact sheet (subject visible, no clipping, continuity, timing).
4. Owner approves the previz (camera, timing, composition).
5. From the approved previz take: (a) text for the LTX/WAN prompt (camera move, speed, direction, duration) and
   (b) stills via `--frame N` as composition guides. Previz stills are flat blocks, so they are NEVER sent as final keyframes:
   restyle them to premium photoreal keyframes with an image model on a GPU box, owner approves each keyframe, then LTX 2.5 / WAN 2.2.
6. Render on the GPU box under the normal rules (owner approves scope and spend, one-shot test first, pull and checksum, confirm stopped).

## Commands
- `sh cinebox --films` list films; `sh cinebox <film> --list` shot table; `--shot N`, `--frame N` (BMP), `--lens MM`, `--preview`, `--full`, `--out renders/x.mp4`.
- Needs a C++17 compiler; MP4 needs ffmpeg with libx264 (both present on the dev container). Smoke test: `sh tests/smoke.sh`.
- New film: copy `starter/film.cpp` to `films/<name>/film.cpp`, set the id, write `film()` and `draw()`. Example for us: `films/first_stroke/`.
- Output goes to `tools/cinebox/renders/` (git-ignored). Keep the shot numbers identical to the render job ids.

## Rules
- Generic blocks only: never present previz as a client product; no client logos or invented product geometry (see the Technogym handoff section 6).
- Keep it local: never upload previz, notes or credentials to any service. Do not run upstream's `install.sh` (it downloads upstream main);
  update only by reviewing the upstream diff and bumping the pinned commit.
- Previz does not replace the owner's visual approval of keyframes, and it does not authorise any spend.
- Standing studio rules win: no outbound mail, positive prompt wording, films premium and non-slop, music only.
