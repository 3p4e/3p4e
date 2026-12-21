# AMD Developer Cloud: First Stroke setup and cost estimate (prepared 21 Dec 2026)

Status: PREPARED ONLY. No credits claimed by Claude, no VM created, nothing spent. Builds on AMD_LTX_TEST.md (compatibility
test bundle) and setup_amd_rocm.sh (ROCm check, ComfyUI, LTX-2.5 models). Owner: "No higgs", card has no funds, so the free
AMD credit is the only route right now.

## Claim links (owner does this, needs the AMD login)
- Step-by-step from AMD: https://www.amd.com/en/developer/resources/technical-articles/2026/how-to-claim-amd-cloud-credits.html
- AMD Developer Cloud page: https://www.amd.com/en/developer/resources/cloud-access/amd-developer-cloud.html
- AMD AI Developer Program (member portal, sign in as inf.unit@bigdogma.tech): https://www.amd.com/en/developer/ai-dev-program.html
- Path per AMD: member portal -> Member Perks -> Request Cloud Credits -> log in or create the AMD Developer Cloud account.
  Credits are deposited within 3 business days. The "Claim Your Cloud Credits" button in the 16 Dec AMD email (studio inbox uid 90) leads to the same place.
- Expiry is unclear: one AMD article says 30 days after activation, an older one says 10 days after approval. Read the terms in the account the day credits land and plan to finish inside the shorter window.
- Do not add a card or enable paid overage.

## Cost estimate (ESTIMATES, not measured; AMD says $100 is about 50 GPU hours, so about $2/h for one MI300X)
| Step | Time | Cost |
|---|---|---|
| VM create, ROCm check, ComfyUI, 38 GB LTX-2.5 models (setup_amd_rocm.sh) | 45-60 min | $1.5-2 |
| Compatibility shot amd_a01 (proves LTX-2.5 runs on ROCm) | 10-15 min | $0.4-0.5 |
| First Stroke keyframes: photoreal restyle of 5 previz stills (image model, extra download) | 30-45 min | $1-1.5 |
| First Stroke fs01 one-shot, then fs02-fs05 | 30-45 min | $1-1.5 |
| Review loops and re-rolls buffer | 30-60 min | $1-2 |
| Total First Stroke | about 3-4 h | about $6-8 (cap at $12) |
Later, if speed matches our RTX 6000 Ada runs (about 88 s per clip): car video, 189 clips, about 4.7 h, about $10. All fits inside $100.
Powered-off GPU VMs can keep costing credit: drain outputs, then DESTROY the VM.

## Risk
LTX-2.5 on ROCm is not confirmed anywhere I could find. AMD documents ComfyUI with Wan 2.2 on MI300X (Docker, ROCm 7.2). So the compatibility
shot comes first. If LTX fails, fallback is Wan 2.2 (second video model) on the same box, with the same keyframes and previz timing.

## Sequence and gates
1. Owner claims credits and activates the AMD Developer Cloud account. Owner tells me when MI300X capacity shows in the console.
2. Secure access: owner creates an API token in the AMD Developer Cloud console; I ask for it through the secure credential form (never in chat, never committed). A token alone shows CPU sizes until credits land.
3. Owner approves creating ONE MI300X VM (image PyTorch 2.10 ROCm 7.2, Ubuntu 24.04). I run setup_amd_rocm.sh and the amd_a01 compatibility shot, drain outputs, show it.
4. Keyframes: photoreal restyle of the previz stills (tools/cinebox films/first_stroke, render/previz). Owner approves each keyframe visually.
5. fs01 one-shot via ltx_batch.py with technogym/first_stroke_jobs.json, owner approves, then fs02-fs05, pull and checksum each clip.
6. Drain everything, verify checksums, owner OK, destroy the VM, confirm in the console, report hours and credit used.
