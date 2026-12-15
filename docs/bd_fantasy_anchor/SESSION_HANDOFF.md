# BD Fantasy Worlds — Session Handoff

**Date:** 2026-12-15  
**Family:** `bd_fantasy_anchor`  
**Deployment:** not performed; offline visual review remains mandatory.

## Scope

Thirty original fantasy-environment concepts were developed for BIG DOGMA studio-background films. The first six concepts entered production: Caldera Vault, Geode Abyss, Orrery Spire, Rainforest Afterlight, Wyrm's Hoard, and Triad Window. Each film has four generated keyframes and three planned start-to-end transitions, for 24 keyframes and 18 shots total.

The committed documentation is the reproducible source of truth for prompts and render parameters. PNG and MP4 binaries are deliberately not committed.

## Creative and brand contract

- Exactly three spacecraft: one larger D hull and two smaller B hulls.
- Preserve hull geometry, proportions, panel language, and recognisable silhouettes. Position, apparent scale, heading, bank, depth, and formation may change.
- Ships never morph into creatures, architecture, letters, or generic triangles.
- Final formation is large D above two smaller B hulls, followed by an exact 0.5-second final-keyframe hold in post.
- No generated lettering; clean vector branding remains a compositing task.
- Environments use original, generic fantasy geology, ecology, architecture, weather, and lighting rather than named or recognisable proprietary designs.

## Production specification

- LTX-2.5 dev through the existing ComfyUI Modal worker.
- 1536 × 864, 49 frames per shot, 24 fps, 30 steps, CFG 3.5.
- Three transitions per film: KF1→KF2, KF2→KF3, KF3→KF4.
- One principal action per shot with real translation, camera movement, and parallax.
- Deterministic seeds: `731000 + film_number × 100 + transition_number`.
- `jobs.json` SHA-256: `fa967226278f180492d282a339c909e6f021f450345582584d3a61811214e1de`.
- First-six keyframe ZIP SHA-256: `2e80fa4c540d5b68b23cd6b5c261e44e5a2998344e006ab89db8100d1a0a0ed1`.

## Modal state and recovery

Workspace: `azu-sozon`  
Application: `bd-offline-film-repair`  
Model volume: `bd-repair-models`  
Work volume: `bd-repair-work`

Volume-root paths:

- `/specs/bd_fantasy_anchor/jobs.json`
- `/keyframes/bd_fantasy_anchor/`
- `/keyframes/bd_fantasy_anchor/APPROVED`
- `/clips/bd_fantasy_anchor/`

The initial corrected application `ap-DWtZPDbJfLGjPRkLMdyXEv` validated and completed `bd01_t1`, then Modal cancelled the input when its local launcher was terminated by a shell timeout. This was not a ComfyUI or model error. The completed clip was downloaded and passed full H.264 decode: 1536 × 864, 49 frames, 24 fps, 2.041667 seconds, 1,733,463 bytes.

The same batch was resumed under application `ap-LW70tXhF2fpT6YYVD0DH3y`. The renderer is resume-safe and skips existing outputs over 100 KB; `bd01_t1` was not re-rendered. The resumed application completed the batch and reached `BATCH_END` on 2026-12-15: **all 18 shots are rendered and validated** (H.264, 1536 × 864, 49 frames, 24 fps, full decode, byte sizes matching the remote file map). All 18 clips and all 24 keyframes were drained from the private work volume. No further Modal compute is needed for this family. Do not submit another writer for this family.

## Verification and approval gates

`asset_manifest.json` records SHA-256 hashes and technical status for all 24 keyframes and all 18 clips. Six offline review films were assembled to the exact contract (3 × 49 frames + 12 KF4 frames = 159 frames / 6.625 s): Caldera Vault, Geode Abyss, Orrery Spire, Rainforest Afterlight, Wyrm's Hoard, and Triad Window. Contact sheets were produced for each film. All of this is technical validation only — **user visual approval of representative frames and motion is still pending, and nothing has been deployed.**

For every completed shot:

1. Download it from the private work volume without deleting the remote asset.
2. Verify codec, dimensions, frame count, duration, and full decode.
3. Review a five-frame strip and actual motion for hull count, silhouette stability, morphing, flicker, occlusion, camera movement, and endpoint fidelity.
4. Assemble only as an offline review candidate: three transitions plus exactly 12 frames of the original KF4 image, yielding 159 frames / 6.625 seconds at 24 fps.
5. Obtain explicit user visual approval before any deployment.

## Commands

Run only when no active writer exists for the family:

```bash
COMMAND=videos FAMILY=bd_fantasy_anchor \
python3 -m modal run -d /path/to/modal_pipeline.py
```

List and retrieve outputs:

```bash
python3 -m modal volume ls bd-repair-work /clips/bd_fantasy_anchor
python3 -m modal volume get bd-repair-work \
  /clips/bd_fantasy_anchor/bd01_t1.mp4 ./bd01_t1.mp4
```

Do not put Modal credentials, token files, private download URLs, or other secrets in Git. Do not deploy these films from this handoff.
