# AMD Developer Cloud — free MI300X LTX-2.5 compatibility test

Status: prepared only. No credit activation, VM, render, payment method, or paid overage is authorized by this document.

## Account and credit gate

Use the AMD Developer Program account `inf.unit@bigdogma.tech`.

1. Keep the existing PAT in its project credential file. Never commit or print it.
2. Prepare this bundle before selecting **Member Perks → AMD Developer Cloud → Request Cloud Credits**.
3. Redeem the $100 introductory credit only when ready to begin the test. Treat the credit validity window as starting on deposit/activation.
4. Do not attach a card or enable automatic paid usage.
5. Verify that MI300X capacity is visible. A working PAT alone does not expose GPU capacity; the pre-credit API check showed only CPU sizes.
6. Stop for explicit owner approval before creating the VM or spending any credit.

## Approved test shape

- One dedicated MI300X small VM only.
- Marketplace image: **PyTorch 2.10.0 (ROCm 7.2) on Ubuntu 24.04**.
- Image slug observed through the account API: `amddeveloperclou-pytorch2100rocm7`.
- Existing ComfyUI graph and model files, unchanged.
- One image-to-video shot: `amd_a01`, seed 8101, 1280×704, 121 frames, 24 fps, eight steps, CFG 1.0.
- Continuously drain outputs. Do not leave the only copy on the VM.

## Files

From the repository root:

- `projects/b2b-studio/render/setup_amd_rocm.sh` — ROCm verification, ComfyUI setup, model download, service preflight.
- `projects/b2b-studio/render/ltx_batch.py` — existing render graph and batch runner.
- `projects/b2b-studio/render/amd_jobs.json` — one-shot test manifest.
- `projects/b2b-studio/foton_action/kf/a01.png` — representative start frame.

## VM test procedure

### 1. Upload the bundle

Run from a local repository checkout, replacing `<VM_IP>` with the new dedicated VM address:

```bash
ssh root@<VM_IP> 'mkdir -p /workspace/v3bundle/kf'
scp projects/b2b-studio/render/setup_amd_rocm.sh \
    projects/b2b-studio/render/ltx_batch.py root@<VM_IP>:/workspace/
scp projects/b2b-studio/render/amd_jobs.json root@<VM_IP>:/workspace/v3bundle/jobs.json
scp projects/b2b-studio/foton_action/kf/a01.png root@<VM_IP>:/workspace/v3bundle/kf/a01.png
```

### 2. Verify the GPU and install

```bash
ssh root@<VM_IP> 'bash /workspace/setup_amd_rocm.sh'
```

The script deliberately stops if PyTorch is CUDA-only, ROCm is absent, no AMD GPU is visible, the GPU tensor smoke test fails, model downloads fail, or ComfyUI does not become ready.

If the image's ROCm Python is not the default `python3`, locate its supplied environment and rerun with:

```bash
ssh root@<VM_IP> 'PYTHON_BIN=/path/to/rocm/python bash /workspace/setup_amd_rocm.sh'
```

Do not replace the supplied ROCm PyTorch with a CUDA wheel.

### 3. Render exactly one shot

```bash
ssh root@<VM_IP> 'cd /workspace/ComfyUI && python3 /workspace/ltx_batch.py --only amd_a01 2>&1 | tee /workspace/amd_render.log'
```

If a non-default ROCm interpreter was required, use that same interpreter for this command.

### 4. Drain immediately and verify locally

```bash
mkdir -p amd_test_output
scp root@<VM_IP>:/workspace/out/amd_a01.mp4 amd_test_output/
scp root@<VM_IP>:/workspace/amd_render.log amd_test_output/
scp root@<VM_IP>:/workspace/system_stats.json amd_test_output/
ffprobe -v error -show_entries stream=codec_name,width,height,r_frame_rate,nb_frames \
  -show_entries format=duration,size -of json amd_test_output/amd_a01.mp4
ffmpeg -v error -i amd_test_output/amd_a01.mp4 -f null -
ffmpeg -y -i amd_test_output/amd_a01.mp4 -frames:v 1 amd_test_output/amd_a01_frame.png
sha256sum amd_test_output/amd_a01.mp4
```

Expected video contract: H.264-compatible MP4, 1280×704, 121 frames, 24 fps, approximately 5.042 seconds. Codec/container details are verified rather than assumed.

### 5. Approval and teardown gates

- Technical playback is not visual acceptance. Obtain owner approval of the video/representative frame before any additional rendering or deployment.
- Do not create another VM or render another shot without approval.
- Do not destroy the VM immediately after rendering. First confirm all outputs, logs, and checksums are safely drained.
- Powered-off GPU VMs may continue consuming credit. After drainage and owner approval, destroy the dedicated test VM through AMD rather than merely powering it off.
- If credit expiry/exhaustion is imminent, prioritize draining all assets; never rely on the VM remaining available.

## Failure handling

- Preserve `/workspace/amd_setup.log`, `/workspace/comfy.log`, and `/workspace/amd_render.log`.
- Drain logs before any teardown.
- Do not hide a compatibility failure by switching to CPU rendering or installing CUDA packages.
- A successful small tensor test proves ROCm access only; the LTX shot is still required to prove workflow compatibility.
