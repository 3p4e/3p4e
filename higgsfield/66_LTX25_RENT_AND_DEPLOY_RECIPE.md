# LTX-2.5 22B Distilled — Instance Rent + Deploy Recipe (PROVEN)

> Captured 2026-11-19 after the Abracadabra Tier 1 arc. Every step below is
> evidence-based — it produced a running batch on box
> 61503907 (A100-PCIE-40GB, Japan, $0.40/hr). Do NOT deviate from this recipe.

## Prerequisites

- Vast.ai API key in `.a0proj/secrets.env`
- SSH key at `/root/.ssh/vast_karsus` (private) + `.pub`
- 24 keyframes in `media/abracadabra_render/kf_portrait/` (544×736 PNG)
- Jobfile `tools/vast/jobfiles/abra_t1_ltx25_jobs.json`
- Credit ≥ $5

## Step 1 — Rent (use the proven script)

```bash
cd /a0/usr/projects/vast
VASTAI_API=$(grep '^VASTAI_API=' .a0proj/secrets.env | cut -d= -f2 | tr -d '"' | tr -d "'") \nLABEL=abra-ltx25-render MINVRAM=40000 MINCC=800 MAXPRICE=0.80 DISK=200 \nIMAGE=pytorch/pytorch:2.6.0-cuda12.8-cudnn9-devel \n/opt/venv/bin/python tools/vast/rent_k6_v3.py
```

**WHY THIS SCRIPT WORKS** (and ad-hoc API calls fail):
- Uses plain `image` + `runtype: ssh` — NOT `template_hash_id`
- Filters `compute_cap >= 800` (Ampere+) — excludes Turing/Blackwell
- Excludes known-bad GPUs ("Q RTX 8000")
- Polls until SSH is ready, writes `.abra_ltx25_box.json`

**FAILURES TO AVOID** (all happened this session):
| Failure | Cause |
|---|---|
| "predicate mismatch for view asks_accept" | Used `template_hash_id` — wrong API shape |
| OOM on RTX 3090 | 24GB VRAM < 42GB needed (nvfp4 DiT 17.4 + bf16 TE 24.5) |
| Can't download models (Asian host) | China/Korea hosts can't reach HF or hf-mirror |
| Slow provisioning (China) | ~0.4MB/s bandwidth — 90 min for uv sync |

**REQUIRED GPU CLASS**: ≥40GB VRAM, Ampere+, US/JP/EU host.
Cheapest proven: A100-PCIE-40GB at ~$0.40/hr.

## Step 2 — Provision Environment

```bash
# SSH to box
ssh -i /root/.ssh/vast_karsus -p <PORT> root@<HOST>

# Clone LTX-2 and install
cd /workspace
git clone https://github.com/Lightricks/LTX-2.git
cd LTX-2
uv sync
PY=/workspace/LTX-2/.venv/bin/python
```

**CRITICAL — CUDA COMPAT SHIM** (driver 560 vs torch cu132):

```bash
apt-get update -qq && apt-get install -y -qq cuda-compat-13-2
echo '/usr/local/cuda-13.2/compat' > /etc/ld.so.conf.d/cuda-compat.conf
ldconfig
export LD_LIBRARY_PATH=/usr/local/cuda-13.2/compat:$LD_LIBRARY_PATH

# Verify
$PY -c "import torch; print(torch.cuda.is_available(), torch.cuda.get_device_name(0))"
# Must print: True NVIDIA A100-PCIE-40GB
```

**Without this shim, torch reports `cuda=False` even though `device_count=1`.**
Every batch launch must include `env LD_LIBRARY_PATH=/usr/local/cuda-13.2/compat:...`

## Step 3 — Download Models (aria2 multi-connection)

**Source**: `comfyicu/LTX-2.5` (public, no auth needed).
**Tool**: `aria2c -x16 -s16 -c` — 5-10× faster than curl on throttled hosts.

```bash
apt-get install -y -qq aria2
mkdir -p /workspace/models/ltx25/{diffusion_models,text_encoders,vae,loras,latent_upscale_models}

BASE=https://huggingface.co/comfyicu/LTX-2.5/resolve/main

# Download all 6 files in parallel (aria2)
aria2c -x16 -s16 -c -d /workspace/models/ltx25/diffusion_models \n  "$BASE/diffusion_models/ltx-2.5-22b-distilled-transformer-nvfp4.safetensors" &
aria2c -x16 -s16 -c -d /workspace/models/ltx25/text_encoders \n  "$BASE/text_encoders/gemma4-12b-with-proj-ltx-2.5-bf16.safetensors" &
aria2c -x16 -s16 -c -d /workspace/models/ltx25/vae \n  "$BASE/vae/ltx-2.5-video-vae-bf16.safetensors" &
aria2c -x16 -s16 -c -d /workspace/models/ltx25/vae \n  "$BASE/vae/ltx-2.5-audio-vae-bf16.safetensors" &
aria2c -x16 -s16 -c -d /workspace/models/ltx25/loras \n  "$BASE/loras/ltx-2.5-22b-distilled-lora-450-bf16.safetensors" &
aria2c -x16 -s16 -c -d /workspace/models/ltx25/latent_upscale_models \n  "$BASE/latent_upscale_models/ltx-2.5-latent-spatial-upscaler-x2-bf16-1.0.safetensors" &
wait
```

**Sizes**: transformer 17.4GB, TE 24.5GB, LoRA 8.3GB, VAEs 1.7GB, upscaler 0.9GB.
**Total**: ~53GB. At 12MB/s ≈ 75 min. Monitor: `ls -lh /workspace/models/ltx25/*/`.

## Step 4 — Upload Keyframes + Jobfile

**ALWAYS use single scp — NEVER chunked b64** (b64 corrupts PNGs silently).

```bash
# From local machine
tar czf /tmp/kf_portrait.tar.gz -C /a0/usr/projects/vast/media/abracadabra_render/kf_portrait .
scp -i /root/.ssh/vast_karsus -P <PORT> /tmp/kf_portrait.tar.gz root@<HOST>:/workspace/
scp -i /root/.ssh/vast_karsus -P <PORT> \n  /a0/usr/projects/vast/tools/vast/jobfiles/abra_t1_ltx25_jobs.json \n  root@<HOST>:/workspace/

# On box
mkdir -p /workspace/stills && tar xzf /workspace/kf_portrait.tar.gz -C /workspace/stills/
ls /workspace/stills/*.png | wc -l  # Must print 24
```

## Step 5 — Batch Runner

The runner reads the jobfile and calls `ltx_pipelines.distilled` per job.

```bash
cat > /workspace/run_ltx25_tier1.py << 'EOF'
#!/usr/bin/env python3
import json, subprocess, os, sys

BOX = json.load(open(os.path.expanduser("/a0/usr/projects/vast/.abra_ltx25_box.json")))
PY = "/workspace/LTX-2/.venv/bin/python"
MODELS = "/workspace/models/ltx25"
STILLS = "/workspace/stills"
OUT = "/workspace/out_ltx25"
os.makedirs(OUT, exist_ok=True)

TE = f"{MODELS}/text_encoders/gemma4-12b-with-proj-ltx-2.5-bf16.safetensors"
DIT = f"{MODELS}/diffusion_models/ltx-2.5-22b-distilled-transformer-nvfp4.safetensors"
LORA = f"{MODELS}/loras/ltx-2.5-22b-distilled-lora-450-bf16.safetensors"
VAE = f"{MODELS}/vae/ltx-2.5-video-vae-bf16.safetensors"
UPS = f"{MODELS}/latent_upscale_models/ltx-2.5-latent-spatial-upscaler-x2-bf16-1.0.safetensors"

jobs = json.load(open("/workspace/abra_t1_ltx25_jobs.json"))
env = dict(os.environ, LD_LIBRARY_PATH="/usr/local/cuda-13.2/compat:" + os.environ.get("LD_LIBRARY_PATH",""))

for i, j in enumerate(jobs):
    clip = j["id"]
    prompt = j["prompt"]
    kf = os.path.join(STILLS, j["start_frame"])
    seed = j.get("seed", 4200 + i)
    out = os.path.join(OUT, f"{clip}.mp4")
    if os.path.exists(out) and os.path.getsize(out) > 1000000:
        print(f"[SKIP] {clip} exists")
        continue
    print(f"[RENDER] {i+1}/{len(jobs)} {clip} kf={j['start_frame']} seed={seed}", flush=True)
    cmd = [PY, "-m", "ltx_pipelines.distilled",
        "--distilled-checkpoint-path", DIT,
        "--gemma-root", TE,
        "--prompt", prompt,
        "--output-path", out,
        "--seed", str(seed),
        "--lora", LORA, "0.5",
        "--quantization", "nvfp4-prequant",
        "--offload", "OffloadMode.CPU",
        "--height", "736", "--width", "544",
        "--num-frames", "97", "--frame-rate", "24",
        "--image", kf, "0", "0.8"]
    r = subprocess.run(cmd, env=env, capture_output=True, text=True, timeout=1200)
    if r.returncode != 0:
        print(f"  FAIL: {r.stderr[-500:]}", flush=True)
    else:
        sz = os.path.getsize(out) if os.path.exists(out) else 0
        print(f"  OK: {sz} bytes", flush=True)
print("BATCH DONE", flush=True)
EOF
```

**CRITICAL CLI ARGUMENTS** (evidence-based from `ltx_pipelines.distilled --help`):
- `--quantization nvfp4-prequant` — the ONLY mode that fits 40GB with bf16 TE
- `--offload OffloadMode.CPU` — enum literal, NOT lowercase, NOT bare CPU
- `--lora PATH 0.5` — two positional args after --lora
- `--image KF 0 0.8` — keyframe path, start frame, strength
- NO `--negative`, NO `--steps`, NO `--cfg` — distilled mode fixes 8 steps CFG=1.0

## Step 6 — Launch

```bash
nohup env LD_LIBRARY_PATH=/usr/local/cuda-13.2/compat:$LD_LIBRARY_PATH \n  /workspace/LTX-2/.venv/bin/python /workspace/run_ltx25_tier1.py \n  > /workspace/ltx25_tier1.log 2>&1 &
```

## Step 7 — Monitor

```bash
# Every 7 min
tail -5 /workspace/ltx25_tier1.log
nvidia-smi --query-gpu=utilization.gpu,memory.used --format=csv,noheader
ls -lh /workspace/out_ltx25/ | wc -l
```

## Failure Log (this session)

| # | Box | GPU | $/hr | Failure | Lesson |
|---|---|---|---|---|---|
| 1 | 61361863 | A100 | 0.40 | 80GB disk < 49GB models + env | Check disk ≥ 200GB |
| 2 | 61392222 | A100 | 0.71 | Template resolves to /jupyter, no sshd | Never trust templates |
| 3 | 61405265 | 3090 | 0.28 | China host ~0.4MB/s bandwidth | Only US/JP/EU hosts |
| 4 | 61478737 | 3090 | 0.24 | 24GB VRAM < 42GB needed | 3090 can't run 22B |
| 5 | 61493813 | RTX 8000 | 0.20 | Korea host can't reach HF | US hosts only |
| 6 | 61500869 | A100 | 0.40 | (rate-limited during attempts) | API needs cooldown |
| 7 | **61503907** | **A100** | **0.40** | **WORKING** | **This recipe** |

**Total session burn**: ~$8 in failures before the working recipe.
**Working recipe cost**: ~$0.40/hr × ~6h = ~$2.40 for 24 clips.