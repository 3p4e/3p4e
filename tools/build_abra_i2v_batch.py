#!/usr/bin/env python3
"""Build 35 I2V jobfiles for the Abracadabra per-item magic clips.

Reuses the PROVEN I2V graph (job_i2v_proof.json) verbatim; changes only:
  - LoadImage  -> the per-item composited keyframe
  - positive prompt -> the spec's continuation-form ltx_prompt
  - noise seed -> a stable per-item seed in the 830000 family
  - output prefix -> i2v_<item id>

Reads:  projects/abracadabra-menu/clip_specification.json
Writes: projects/abracadabra-menu/render/i2v_jobs/job_<n>.json
"""
import copy
import json
import os

PROJ = "/a0/usr/projects/vast"
MENU = os.path.join(PROJ, "projects/abracadabra-menu")
TEMPLATE = os.path.join(MENU, "render/job_i2v_proof.json")
SPEC = os.path.join(MENU, "clip_specification.json")
KF_DIR = os.path.join(PROJ, "media/abracadabra_render/i2v_keyframes")
OUT = os.path.join(MENU, "render/i2v_jobs")

SEED_BASE = 830000


def main():
    os.makedirs(OUT, exist_ok=True)
    tpl = json.load(open(TEMPLATE))
    spec = json.load(open(SPEC))
    clips = spec["clips"]

    # locate the nodes we must mutate
    img_node = None
    pos_node = None
    seed_node = None
    save_node = None
    for nid, node in tpl.items():
        ct = node["class_type"]
        if ct == "LoadImage":
            img_node = nid
        elif ct == "CLIPTextEncode" and node["inputs"].get("text", "").strip():
            pos_node = nid
        elif ct == "RandomNoise":
            seed_node = nid
        elif "Save" in ct or "SaveVideo" in ct or ct == "VHS_VideoCombine":
            save_node = nid

    print("nodes -> image:", img_node, "prompt:", pos_node, "seed:", seed_node, "save:", save_node)
    if not all([img_node, pos_node, seed_node]):
        raise SystemExit("could not locate required nodes in template")

    made = []
    missing_kf = []
    for idx, c in enumerate(clips):
        cid = c["id"]
        kf_name = f"kf_abra_{idx:02d}_{cid}.png"
        kf_path = os.path.join(KF_DIR, kf_name)
        if not os.path.exists(kf_path):
            missing_kf.append(kf_name)
            continue

        job = copy.deepcopy(tpl)
        job[img_node]["inputs"]["image"] = kf_name
        job[pos_node]["inputs"]["text"] = c["ltx_prompt"].strip()
        job[seed_node]["inputs"]["noise_seed"] = SEED_BASE + idx

        if save_node:
            ins = job[save_node]["inputs"]
            for k in ("filename_prefix", "prefix"):
                if k in ins:
                    ins[k] = f"i2v_{idx:02d}_{cid}"

        p = os.path.join(OUT, f"job_{idx:02d}_{cid}.json")
        json.dump(job, open(p, "w"), ensure_ascii=False, indent=1)
        made.append((cid, p, c["effect"]))

    print(f"jobfiles written: {len(made)}")
    if missing_kf:
        print("MISSING KEYFRAMES:", missing_kf)
    for cid, p, eff in made[:4]:
        print(f"  {cid:34s} effect={eff}")
    print("total:", len(made), "| missing kf:", len(missing_kf))


if __name__ == "__main__":
    main()
