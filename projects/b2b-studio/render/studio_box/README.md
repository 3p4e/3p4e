# Studio box: one Vast box for the whole generation workflow (25 Dec 2026)

**Status: written, not yet run on a GPU box.** The Blender stage is tested on a processor. HiDream setup follows our 5 Dec bake-off scripts; LTX uses `clean_box`.

| Stage | Engine | When |
|---|---|---|
| Exact 3D | Blender 5.3.1 | mechanics, molecules, client CAD: every part must keep its shape. Its frames are the keyframes |
| Keyframes | HiDream-O1-Image (MIT), full model | photoreal scenes from text |
| Keyframe edits | Qwen-Image-Edit-2511 (official product photo into a new scene), `showcase/kf_showcase.py` | products; not part of this first setup |
| Motion | LTX-2.5 distilled (`clean_box`) | everything that needs people, nature, atmosphere |

**Box:** 48 GB RTX 6000 Ada, L40S or similar, driver 560+, 180 GB disk, 700+ Mbit/s, allowed territory. Not the RTX PRO 5000/6000 generation: our pinned PyTorch is built for CUDA 12.6.
**First run:** `workflow.sh setup all`, `blender atp`, `blender gearbox`, `keyframes jobs/test_keyframes.json`, `ltx jobs/ab_blender_vs_ltx.json`. Pull everything, check it, destroy the box.
**Rules:** pre-rent checklist and self-destroy cap from `VIDEO_STANDARD_PRACTICE.md`, section 7. No account keys on the box.
