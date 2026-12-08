# Research: paid adult video generation, LTX-2.5 22B distilled, and viable Wan routes

> Research date: 2026-12-09. No generation, rental, download, or paid API call was
> performed for this note. This is a technical and terms-of-use assessment, not
> legal advice. Provider terms and prices must be rechecked before spending.

## 1. Decision

**LTX-2.5 22B distilled is disqualified for this project's explicit adult-video
route.** The problem is contractual, not a prompt, quantization, GPU, or filter
problem.

The LTX-2.x Community License incorporates Lightricks' Acceptable Use Policy
(AUP) by reference, including when using model Outputs. The current AUP applies
to hosted and on-premises Products and has a section titled **“Do Not Generate
Sexually Explicit Content”**, covering depictions or requests for sexual
intercourse/sex acts and sexual fetish or fantasy content. Downloading the
weights, running ComfyUI locally, using a third-party gateway, or paying for API
access does not remove that restriction.

**Do not spend on LTX API credits or run an explicit LTX smoke test for this
project.** Existing LTX benchmarks in this repository remain useful for permitted
SFW work, but they are not evidence of permission for this use case.

Sources:

- [LTX-2.x Community License, including Attachment A](https://github.com/Lightricks/LTX-2/blob/main/LICENSE-2_x)
- [Lightricks Acceptable Use Policy](https://static.lightricks.com/legal/ltx-acceptable-use-policy.pdf)
- [Official LTX-2.5 model card](https://huggingface.co/Lightricks/LTX-2.5)

## 2. What LTX-2.5 distilled offers technically

These facts explain why it was attractive, but do not change the no-go verdict:

- Official 22B distilled transformer; fixed 8-step schedule / predefined sigmas,
  CFG=1.
- Text- and image-to-video with synchronized audio; split transformer, Gemma 4
  12B text encoder, video/audio VAEs, and optional upscalers.
- Frame count must be `8n+1`; width and height must be divisible by 32.
- Official low-VRAM route uses BF16 weights with FP8 casting and CPU offload;
  Comfy INT8 ConvRot checkpoints are ComfyUI-only.
- Repository doc 67 measured **2.3–2.9 min/clip** on an RTX A6000 48GB across
  640×640@97f and 1280×704@169f in a separate, permitted workload. That is not
  an adult-content benchmark.

Official hosted list prices, before retries, storage, tax, or rejected outputs:

| Variant | Resolution | Per second | 5s arithmetic | 10s arithmetic | 20s arithmetic |
|---|---:|---:|---:|---:|---:|
| LTX-2.5 Fast | 720p | $0.09 | $0.45 | $0.90 | $1.80 |
| LTX-2.5 Fast | 1080p | $0.13 | $0.65 | $1.30 | $2.60 |
| LTX-2.5 Fast | 1440p | $0.19 | $0.95 | $1.90 | $3.80 |
| LTX-2.5 Fast | 4K | $0.30 | $1.50 | $3.00 | $6.00 |
| LTX-2.5 Pro | 720p | $0.12 | $0.60 | $1.20 | $2.40 |
| LTX-2.5 Pro | 1080p | $0.17 | $0.85 | $1.70 | $3.40 |

These are cost calculations only, not valid duration/settings combinations and
not an offer of adult generation. Check endpoint limits before any permitted
use. Source: [official LTX API pricing](https://ltx.io/model/api/pricing).

## 3. Paid-route and infrastructure findings

| Route | Current status | Evidence and consequence |
|---|---|---|
| **LTX API or self-hosted LTX** | **NO-GO for explicit adult content** | AUP expressly prohibits sexually explicit content and applies to outputs and on-premises use. |
| **RunPod GPU rental** | **NO-GO** | Terms list “pornography or graphic adult content” among unauthorized content and also reject obscene/lewd content. [RunPod Terms](https://www.runpod.io/legal/terms-of-service) |
| **Existing Vast.ai stack** | **HOLD — not cleared** | Prohibited Activities item 21 covers knowingly posting, transmitting, uploading, linking to, sending, or storing “obscene” content. This is not explicit permission for lawful adult production. Obtain written clarification before using it. [Vast.ai Terms](https://vast.ai/terms) |
| **Venice Wan 2.2 Enhanced API** | **Technical candidate; commercial/explicit use unresolved** | Model docs label it open-weight and “Uncensored,” but Venice ToS grants the service/API license for “personal, non-commercial use” and contains a User Content representation involving pornographic content. Do not treat the marketing label as commercial permission; get written clarification. [Model docs](https://docs.venice.ai/models/wan-2-2-enhanced) · [Venice ToS](https://venice.ai/legal/tos) |
| **Self-hosted Wan 2.2 on owned or expressly cleared infrastructure** | **Best research candidate** | Apache-2.0 model licence and official I2V weights. Still requires lawful content, adult subjects, consent/likeness rights, and infrastructure permission. No explicit-output quality claim is made yet. [Official model card](https://huggingface.co/Wan-AI/Wan2.2-I2V-A14B) |

**No paid hosted route is currently verified for commercial explicit production.**
The next procurement question is therefore provider permission, not model price.

## 4. Wan 2.2 technical candidate

The official Wan 2.2 family provides two useful research tiers:

| Checkpoint | Role | Official hardware/performance evidence |
|---|---|---|
| **Wan2.2-TI2V-5B** | Lower-cost T2V/I2V smoke route | 720p, 24fps; official RTX 4090 I2V benchmark **524.8s / 22.8GB** for its tested workload. Model-card text describes a 5-second 720p generation in under 9 minutes. |
| **Wan2.2-I2V-A14B** | Higher-capacity I2V candidate | 480p/720p; two experts, about 27B total and 14B active per denoising step. Official single-GPU 720p benchmarks: **H100 1055.9s / 59.7GB** and **A100/A800 2810.9s / 59.7GB**. Model card says single-GPU inference needs at least 80GB VRAM. |

Both are published under Apache-2.0; the model card says Wan claims no rights in
generated content, subject to law and the licence. This avoids LTX's explicit
content clause, but does not certify that a given checkpoint will produce useful
adult motion, preserve identity, or pass anatomy gates.

Self-host cost must be calculated as:

`GPU hourly price × (setup + render + retrieval + verification hours) + storage + egress`

Do not compare a bare per-second API price with render time alone; setup,
downloads, failed takes, and idle time decide the real cost per accepted clip.

## 5. Venice price reference — only if its terms are clarified

Venice's official Wan 2.2 Enhanced page currently documents asynchronous I2V,
silent output, 5s/8s durations, and 480p/720p:

| Duration | 480p | 720p |
|---|---:|---:|
| 5s | $0.20 | $0.40 |
| 8s | $0.32 | $0.64 |

The page says prices were quoted through `POST /video/quote` on 2026-12-03 and
must be re-quoted before queueing. Three 5s 720p probes would cost **$1.20** at
that list price, but **should not be queued for explicit content or commercial
production while the ToS conflict remains unresolved**.

## 6. Rights and identity gate

- All depicted subjects must be unambiguously adults.
- No minors, age ambiguity, sexual violence, coercion, or non-consensual content.
- Do not create explicit content using a real, identifiable person's likeness
  without explicit documented consent and the necessary releases.
- The inherited DD card is real-photo-derived. **Hold it out of explicit tests**
  until consent, provenance, and intended-publication rights are documented.
  Initial pipeline tests should use fully synthetic adult characters.
- Record model/version, checkpoint hash, input provenance, consent/release IDs,
  provider permission, and AI-generation disclosure for every production asset.

## 7. Gated research plan

### Gate A — clear the route before spending

1. Use fully synthetic adult references for the first tests.
2. Obtain written provider confirmation covering lawful adult content and the
   intended commercial use, or use owned infrastructure.
3. Recheck the model licence and venue/publication rules on the test date.
4. Restore disk headroom first: no large weight download or media pull while
   root is nearly full. Use an external/model volume and keep at least 20GB free
   on root.

### Gate B — fix the still plates before video

The existing blockers remain: painterly rather than photoreal output, an extra
person, and mangled hands. Require:

- photoreal register against the project reference;
- exactly the intended number of clearly adult subjects;
- full-resolution hand/anatomy review;
- identity/provenance gate passed where applicable.

### Gate C — smallest useful motion probe

1. Prefer a non-explicit motion smoke to validate the runner and metrics without
   uploading sensitive plates.
2. Once route and rights are cleared, render **three 5-second 720p I2V clips**
   from one approved plate with fixed seeds and one primary motion per clip.
3. Pull and inspect each clip immediately; do not let a batch run ahead of
   retrieval.
4. Stop after three failures; diagnose plate, motion, then model—in that order.

### Gate D — acceptance before scale

Reuse repository analysis where meaningful:

- correct codec, dimensions, fps, duration, and decodability;
- start-frame correlation ≥0.90 and consecutive-frame correlation >0.8;
- mean motion >0.6, with a five-frame contact strip;
- intended adult-subject count holds through the clip;
- no identity drift, extra people, scene replacement, or anatomy collapse;
- human review of beginning/middle/end at full resolution;
- cost per **accepted** clip, not cost per generated clip.

## 8. Immediate recommendation

1. **Remove LTX-2.5 from this project's explicit-video route.**
2. **Do not buy LTX, RunPod, Venice, or Vast generation for this use yet.**
3. Ask Vast/Venice for written adult-commercial clarification, or select owned
   hardware / a provider that expressly permits the intended lawful use.
4. In parallel, repair the keyframes using fully synthetic adult characters.
5. After clearance, smoke **Wan2.2-TI2V-5B** for operational fit; test
   **Wan2.2-I2V-A14B** only if the 5B route passes the basic pipeline but fails
   the quality gates.

The research outcome is therefore a controlled pivot, not a cancelled project:
LTX is out; Wan 2.2 is testable once infrastructure permission and identity
rights are proven.