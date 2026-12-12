# Modal LTX-2.5 agent handover

Validated 2026-12-13. This is the working connection and operating handover for the Modal route tested by Kimi. It supplements `../VIDEO_STANDARD_PRACTICE.md`; owner approval and visual-review gates still apply.

## 1. What is proven

A single existing Foton start-frame job (`modal_a01`) completed successfully through the established ComfyUI LTX-2.5 distilled graph, not a substitute renderer.

| Item | Verified value |
|---|---|
| Modal profile / workspace | `azu-sozon` |
| App name | `bigdogma-ltx-poc` (ephemeral; stopped after the test) |
| Successful app run | `ap-YzWKv1vVQKzoyzcrkD03Bl` |
| Run URL | `https://modal.com/apps/azu-sozon/main/ap-YzWKv1vVQKzoyzcrkD03Bl` |
| GPU | NVIDIA L40S, 46,068 MiB |
| Container | `pytorch/pytorch:2.8.0-cuda12.6-cudnn9-devel` |
| Torch check | `2.8.0+cu126`, CUDA available |
| First setup + model downloads | 555.8 s |
| Actual shot time | 123.5 s |
| Output | H.264, 1280×704, 121 frames, 24 fps, 5.042 s, 4,762,317 bytes |
| Persistent volume | `bigdogma-ltx-cache`, v2 |
| Output in volume | `outputs/modal_a01.mp4` |

The app stopped normally with zero running tasks. Exact credit consumption was not available from the CLI; do not invent a cost figure. Check the workspace dashboard before further runs.

A representative frame was inspected and was coherent, but that is only a technical proof. It is not full-clip or batch visual acceptance.

## 2. Credentials and account access

The owner supplied a Modal token ID and token secret. **Their values are deliberately absent from this repository, this handover, logs, and committed reports.**

Authorized agents must obtain them from the owner-approved project credential store. Do not ask for them in a public channel, write them into source, or print them. The token configured in the originating Kimi sandbox was stored only in that sandbox's Modal profile; other agents must configure their own environment.

Use the existing profile name `azu-sozon`:

```bash
python3 -m pip install modal==1.7.0
# Interactive setup avoids putting secret values in shell history.
modal token set --profile=azu-sozon --activate --verify
modal profile current
modal app list
```

If non-interactive setup is required, inject `MODAL_TOKEN_ID` and `MODAL_TOKEN_SECRET` from the secret manager and pass them without logging the command or values. Never commit `.modal.toml`.

Modal's current GPU documentation says GPU Functions require a valid payment method on file. The supplied workspace accepted the tested run. Do not add/change a card, buy credits, or enable paid overage without explicit owner approval. Free monthly credits are not permission to spend beyond them.

## 3. Repository entry points

- `render/modal_ltx.py` — Modal app, L40S function, persistent cache and return metrics.
- `render/modal_jobs.json` — exactly one test job; do not mistake it for an approved batch.
- `render/ltx_batch.py` — existing ComfyUI graph/submission code.
- `render/setup_full.sh` — existing ComfyUI/LTX installation and model setup.
- `foton_action/kf/a01.png` — existing approved test input, reused rather than duplicated.

From a fresh checkout:

```bash
git clone https://github.com/3p4e/3p4e.git
cd 3p4e
modal run projects/b2b-studio/render/modal_ltx.py
```

A successful call returns JSON containing byte count, setup seconds, render seconds, GPU name and the volume output path. The app is ephemeral and stops when the local entrypoint finishes.

## 4. Persistent models and output

Do **not** delete or recreate `bigdogma-ltx-cache`. It already contains approximately 38 GB of LTX weights:

```text
hf/diffusion_models/ltx-2.5-22b-distilled-transformer-comfy-int8-convrot.safetensors
hf/text_encoders/gemma4-12b-with-proj-ltx-2.5-comfy-int8-convrot.safetensors
hf/vae/ltx-2.5-video-vae-bf16.safetensors
outputs/modal_a01.mp4
```

The volume mounts at `/models`; `/workspace/hf` links to `/models/hf`. This avoids another full model download on subsequent runs. `setup_full.sh` still performs its idempotent environment checks, so setup time is not zero.

List and retrieve outputs:

```bash
modal volume ls bigdogma-ltx-cache /outputs
modal volume get bigdogma-ltx-cache outputs/modal_a01.mp4 ./modal_a01.mp4
ffprobe -v error -show_entries \
  format=duration,size:stream=codec_name,width,height,r_frame_rate,nb_frames \
  -of json ./modal_a01.mp4
```

The MP4 is intentionally not committed (`*.mp4` is ignored). The originating Kimi sandbox also delivered a local copy named `Modal_LTX_test_a01.mp4`.

## 5. Before any additional render or batch

1. Obtain explicit owner approval for that render scope and any possible spending.
2. Approve each start/end keyframe visually before rendering a batch.
3. Keep the first test to one shot when changing models, image, Torch/CUDA, resolution, frame count or job format.
4. Put additional jobs in a separate job file or a feature branch first; the committed `modal_jobs.json` remains the known-good one-shot case.
5. Preserve unique output IDs and resume-safe behavior. Do not overwrite an accepted clip.
6. Avoid concurrent writes to the same volume file. Use one writer per output path.
7. Review every result across the whole clip using the five-frame protocol; a single good frame is insufficient.
8. Pull each accepted output from the volume and checksum it before changing or deleting any stored asset.
9. Confirm the app has stopped (`modal app list`) and report setup time, render time, outputs and actual credits from the dashboard.

## 6. Operational limits and troubleshooting

- **GPU authorization error:** confirm the workspace billing method and GPU eligibility; stop rather than adding payment details yourself.
- **Repeated 38 GB download:** verify the function mounts `bigdogma-ltx-cache` at `/models` and the `/workspace/hf` symlink exists. Do not start a second downloader for the same file.
- **Torch/CUDA failure:** retain the pinned `2.8.0+cu126` build and constraint behavior in `setup_full.sh`; never let requirements replace Torch silently.
- **No valid MP4:** treat the run as failed even if ComfyUI submitted the graph. Require a file larger than 100 KB and ffprobe validation.
- **Visual defects:** follow the standard five-frame review; technical completion does not make a shot deliverable.
- **Long runs:** the current function timeout is two hours. Split batches into resumable units rather than extending a single unreviewed run.
- **Storage/credits:** volumes and compute can have billing implications after allowances. Check the dashboard and obtain approval before expanding usage.

## 7. Security and cleanup

- Never include token values, `.modal.toml`, credential PDFs, or credential-file contents in Git, tickets, logs or chat handovers.
- Do not delete the model cache or generated assets without the owner's say-so.
- Do not deploy generated clips to a pitch page from this test route without the normal visual and publishing gates.
- Leave unrelated apps, volumes and workspaces untouched.
