#!/usr/bin/env python3
"""Build a two-person identity-locked waist-up plate via solo SDXL LoRAs + tight matting.

Why this exists (verified 2026-12-12 on RTX A6000 48GB):
- Post-hoc InsightFace inswapper_128 on full-body 720p (69x89 px faces) fails SFace
  identity (DD 0.138 / AZ 0.072 vs floor 0.50).
- Loading both DD and AZ SDXL LoRAs globally in one prompt blends the right face toward DD.
- Rendering each person SOLO with their own LoRA locks each face cleanly (DD 0.587,
  AZ 0.512); tight per-person GrabCut matting onto ONE uniform studio wall removes the
  split-screen seam without touching a single face pixel.

Run on the ComfyUI box:
  /venv/main/bin/python tools/vast/build_ddaz_unified_plate.py
Inputs expected on box:
  $COMFY/models/checkpoints/juggernautXL_version6Rundiffusion.safetensors
  $COMFY/models/loras/{dd_ohwx,az_ohwx}.safetensors
  $COMFY/models/controlnet/OpenPoseXL2.safetensors
Output:
  /workspace/out/plate_ddaz_unified.png  (gated locally with tools/gate_proof.py)
"""
import argparse
import cv2
import glob
import json
import os
import shutil
import time
import urllib.error
import urllib.request

import numpy as np
from insightface.app import FaceAnalysis

COMFY = os.environ.get('COMFY', '/opt/workspace-internal/ComfyUI')
API = os.environ.get('COMFY_API', 'http://127.0.0.1:8188')


def call(path, body=None):
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(API + path, data=data, headers={'Content-Type': 'application/json'})
    try:
        return json.loads(urllib.request.urlopen(req, timeout=600).read().decode())
    except urllib.error.HTTPError as e:
        raise RuntimeError(f'HTTP {e.code}: ' + e.read().decode()[:600])


def skeleton(cx, flip, out_path):
    c = np.zeros((720, 1280, 3), dtype=np.uint8)
    cv2.circle(c, (cx, 195), 95, (0, 0, 255), -1)
    cv2.line(c, (cx, 290), (cx, 520), (255, 255, 255), 10)
    cv2.line(c, (cx - 165, 335), (cx + 165, 335), (0, 255, 0), 16)
    cv2.line(c, (cx - 165 * flip, 335), (cx - 205 * flip, 500), (0, 200, 0), 12)
    cv2.line(c, (cx - 205 * flip, 500), (cx - 215 * flip, 680), (0, 255, 0), 12)
    cv2.line(c, (cx + 165 * flip, 335), (cx + 205 * flip, 500), (0, 200, 0), 12)
    cv2.line(c, (cx + 205 * flip, 500), (cx + 90 * flip, 650), (0, 255, 0), 12)
    cv2.line(c, (cx - 90, 520), (cx + 90, 520), (255, 0, 0), 16)
    cv2.line(c, (cx - 90, 520), (cx - 100, 715), (255, 0, 0), 12)
    cv2.line(c, (cx + 90, 520), (cx + 100, 715), (255, 0, 0), 12)
    cv2.imwrite(out_path, c)
    return os.path.basename(out_path)


def render_solo(who, cx, flip, lora, token, seed, strength):
    name = skeleton(cx, flip, f'{COMFY}/input/sk_{who}.png')
    prompt_text = (
        f'photorealistic waist-up photograph of one adult man, {token}, standing on the '
        f'{"left" if cx < 640 else "right"} side of an empty plain warm beige studio wall, '
        'shirtless, natural skin texture, detailed eyes, looking at camera, soft even light, 85mm lens'
    )
    neg = 'woman, female, girl, second person, extra person, deformed hands, bad anatomy, cartoon, painting, watermark, text, logo'
    g = {
        '1': {'class_type': 'CheckpointLoaderSimple', 'inputs': {'ckpt_name': 'juggernautXL_version6Rundiffusion.safetensors'}},
        '2': {'class_type': 'LoraLoader', 'inputs': {'model': ['1', 0], 'clip': ['1', 1], 'lora_name': lora, 'strength_model': strength, 'strength_clip': 0.9}},
        '3': {'class_type': 'CLIPTextEncode', 'inputs': {'clip': ['2', 1], 'text': prompt_text}},
        '4': {'class_type': 'CLIPTextEncode', 'inputs': {'clip': ['2', 1], 'text': neg}},
        '5': {'class_type': 'LoadImage', 'inputs': {'image': name}},
        '6': {'class_type': 'ControlNetLoader', 'inputs': {'control_net_name': 'OpenPoseXL2.safetensors'}},
        '7': {'class_type': 'ControlNetApplyAdvanced', 'inputs': {'positive': ['3', 0], 'negative': ['4', 0], 'control_net': ['6', 0], 'image': ['5', 0], 'strength': 0.85, 'start_percent': 0.0, 'end_percent': 0.85}},
        '8': {'class_type': 'EmptyLatentImage', 'inputs': {'width': 1280, 'height': 720, 'batch_size': 1}},
        '9': {'class_type': 'KSampler', 'inputs': {'model': ['2', 0], 'positive': ['7', 0], 'negative': ['7', 1], 'latent_image': ['8', 0], 'seed': seed, 'steps': 30, 'cfg': 5.5, 'sampler_name': 'dpmpp_2m_sde', 'scheduler': 'karras', 'denoise': 1.0}},
        '10': {'class_type': 'VAEDecode', 'inputs': {'samples': ['9', 0], 'vae': ['1', 2]}},
        '11': {'class_type': 'SaveImage', 'inputs': {'images': ['10', 0], 'filename_prefix': f'unified_{who}'}},
    }
    t0 = time.time()
    pid = call('/prompt', {'prompt': g})['prompt_id']
    deadline = time.time() + 1800
    while time.time() < deadline:
        h = call('/history/' + pid)
        if pid in h:
            if h[pid]['status'].get('status_str') == 'error':
                raise RuntimeError(str(h[pid])[-600:])
            if h[pid]['status']['completed']:
                break
        time.sleep(1.5)
    else:
        raise RuntimeError(f"ComfyUI poll timeout for {pid}")
    out = sorted(glob.glob(f'{COMFY}/output/unified_{who}_*.png'))[-1]
    print(f'SOLO_DONE {who} {time.time() - t0:.1f}s {out}', flush=True)
    return cv2.imread(out)


def person_matte(app, img, x0, x1):
    sub = img[:, x0:x1].copy()
    h, w = sub.shape[:2]
    gc = np.full((h, w), cv2.GC_PR_BGD, dtype=np.uint8)
    gc[0:15, :] = cv2.GC_BGD
    gc[:, 0:15] = cv2.GC_BGD
    gc[:, -15:] = cv2.GC_BGD
    cx = (x1 - x0) // 2
    gc[90:300, cx - 70:cx + 70] = cv2.GC_FGD
    gc[300:700, cx - 140:cx + 140] = cv2.GC_FGD
    gc[15:70, cx - 80:cx + 80] = cv2.GC_PR_FGD
    gc[70:715, cx - 175:cx + 175] = cv2.GC_PR_FGD
    bgd = np.zeros((1, 65), np.float64)
    fgd = np.zeros((1, 65), np.float64)
    cv2.grabCut(sub, gc, None, bgd, fgd, 6, cv2.GC_INIT_WITH_MASK)
    m = np.where((gc == cv2.GC_FGD) | (gc == cv2.GC_PR_FGD), 1, 0).astype(np.uint8)
    n, labels, stats, _ = cv2.connectedComponentsWithStats(m)
    if n > 1:
        m = (labels == (1 + np.argmax(stats[1:, cv2.CC_STAT_AREA]))).astype(np.uint8)
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((11, 11), np.uint8))
    full = np.zeros((720, 1280), dtype=np.float32)
    full[:, x0:x1] = m
    return cv2.GaussianBlur(full, (7, 7), 0)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--dd-seed', type=int, default=20261212)
    ap.add_argument('--az-seed', type=int, default=20261213)
    ap.add_argument('--dd-strength', type=float, default=0.90)
    ap.add_argument('--az-strength', type=float, default=1.30)
    ap.add_argument('--out', default='/workspace/out/plate_ddaz_unified.png')
    args = ap.parse_args()

    app = FaceAnalysis(name='antelopev2', root=f'{COMFY}/models/insightface', providers=['CPUExecutionProvider'])
    app.prepare(ctx_id=-1, det_size=(640, 640))
    dd = render_solo('DD', 380, 1, 'dd_ohwx.safetensors', 'ohwx_dd man,', args.dd_seed, args.dd_strength)
    az = render_solo('AZ', 900, -1, 'az_ohwx.safetensors', 'ohwx_az man,', args.az_seed, args.az_strength)

    md = person_matte(app, dd, 150, 600)
    ma = person_matte(app, az, 680, 1180)
    col = np.median(az[60:260, 1190:1270].reshape(-1, 3), axis=0)
    yy, xx = np.mgrid[0:720, 0:1280].astype(np.float32)
    wall = np.clip(col[None, None, :] * (1.0 - 0.025 * ((xx - 640) / 640) ** 2 - 0.02 * (yy / 720))[..., None], 0, 255)
    wall = cv2.GaussianBlur(wall, (0, 0), 20)
    out = wall * (1 - md[..., None]) + dd.astype(np.float32) * md[..., None]
    out = out * (1 - ma[..., None]) + az.astype(np.float32) * ma[..., None]
    os.makedirs(os.path.dirname(args.out), exist_ok=True)
    cv2.imwrite(args.out, out.astype(np.uint8))
    shutil.copy2(args.out, f'{COMFY}/input/plate_ddaz_unified.png')
    print('UNIFIED_PLATE_SAVED', args.out, flush=True)


if __name__ == '__main__':
    main()
