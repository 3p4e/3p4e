#!/usr/bin/env python3
"""Thin-limb 720p driver + Wan 2.2 Fun VACE (LightX2V 4-step) two-person clip renderer.

Verified on RTX A6000 48GB (2026-12-12, box 65485957):
- Cropping thick 16 px full-body stick figures to waist-up bled red hip/spine bars onto skin.
- Native 1280x720 4-5 px limbs aligned to the plate's InsightFace head centers produce
  clean skin (zero red/green lines) with healthy motion (diff mean ~0.86, 0 frozen frames).
- Wan 2.2 Fun VACE high+low fp8 + LightX2V 4-step LoRA renders 81 frames in ~410 s.

Run on the ComfyUI box:
  /venv/main/bin/python tools/vast/run_ddaz_vace_720p.py \
      --plate plate_ddaz_unified.png --driver-out drive_thin_720p.mp4 --prefix vace_ddaz_720p
Inputs expected in $COMFY/input/:
  plate_ddaz_unified.png (from tools/vast/build_ddaz_unified_plate.py)
Models expected in ComfyUI standard folders:
  diffusion_models/wan2.2_fun_vace_{high,low}_noise_14B_fp8_scaled.safetensors
  loras/wan2.2_i2v_lightx2v_4steps_lora_v1_{high,low}_noise.safetensors
  text_encoders/umt5_xxl_fp8_e4m3fn_scaled.safetensors
  vae/wan_2.1_vae.safetensors
"""
import argparse
import cv2
import json
import os
import shutil
import time
import urllib.error
import urllib.request

import numpy as np

COMFY = os.environ.get('COMFY', '/opt/workspace-internal/ComfyUI')
API = os.environ.get('COMFY_API', 'http://127.0.0.1:8188')


def call(path, body=None):
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(API + path, data=data, headers={'Content-Type': 'application/json'})
    try:
        return json.loads(urllib.request.urlopen(req, timeout=600).read().decode())
    except urllib.error.HTTPError as e:
        raise RuntimeError(f'HTTP {e.code}: ' + e.read().decode()[:1500])


def wait_done(pid, label):
    t0 = time.time()
    for _ in range(360):
        h = call('/history/' + pid)
        if pid in h:
            if h[pid]['status'].get('status_str') == 'error':
                raise RuntimeError(label + ' ' + str(h[pid])[-800:])
            if h[pid]['status']['completed']:
                print(label + '_DONE', round(time.time() - t0, 1), flush=True)
                return h[pid]
        time.sleep(5)
    raise RuntimeError(label + ' timeout')


def build_thin_driver(plate_path, out_path):
    yunet = os.environ.get('YUNET_MODEL', '/workspace/face_detection_yunet_2023mar.onnx')
    if not os.path.exists(yunet):
        yunet = 'tools/models/face_detection_yunet_2023mar.onnx'
    det = cv2.FaceDetectorYN.create(yunet, '', (320, 320), 0.45, 0.3, 5000)
    img = cv2.imread(plate_path)
    det.setInputSize((img.shape[1], img.shape[0]))
    _, dets = det.detect(img)
    faces = sorted([f for f in (dets if dets is not None else []) if f[2] < 250], key=lambda f: f[0])[:2]
    assert len(faces) == 2, f'expected 2 plate faces, got {len(faces)}'
    centers = [(int(f[0] + f[2] / 2), int(f[1] + f[3] / 2), int(f[2])) for f in faces]
    print('PLATE_FACE_CENTERS', centers, flush=True)
    vw = cv2.VideoWriter(out_path, cv2.VideoWriter_fourcc(*'mp4v'), 16, (1280, 720))
    for i in range(81):
        t = i / 16.0
        c = np.zeros((720, 1280, 3), dtype=np.uint8)
        for k, (cx, cy, fw) in enumerate(centers):
            dx = int(round(3 * np.sin(t * 1.1 + k)))
            dy = int(round(2 * np.sin(t * 1.6 + k)))
            x, y, r = cx + dx, cy + dy, max(18, int(fw * 0.44))
            cv2.circle(c, (x, y), r, (0, 0, 255), 3)
            neck_y = y + int(r * 1.08)
            sh_y = neck_y + 48
            cv2.line(c, (x, neck_y), (x, sh_y + 40), (255, 255, 255), 4)
            cv2.line(c, (x - 140, sh_y), (x + 140, sh_y), (0, 255, 0), 5)
            cv2.line(c, (x - 140, sh_y), (x - 160 + dx, sh_y + 175), (0, 220, 0), 4)
            cv2.line(c, (x - 160 + dx, sh_y + 175), (x - 150 + dx, sh_y + 335), (0, 255, 0), 4)
            cv2.line(c, (x + 140, sh_y), (x + 160 + dx, sh_y + 175), (0, 220, 0), 4)
            cv2.line(c, (x + 160 + dx, sh_y + 175), (x + 150 + dx, sh_y + 335), (0, 255, 0), 4)
            for jx, jy in [(x - 140, sh_y), (x + 140, sh_y), (x, neck_y)]:
                cv2.circle(c, (jx, jy), 5, (255, 255, 0), -1)
        vw.write(c)
    vw.release()
    print('THIN_DRIVER_SAVED', out_path, flush=True)


def loader(name):
    return {'class_type': 'UNETLoader', 'inputs': {'unet_name': name, 'weight_dtype': 'fp8_e4m3fn'}}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--plate', default='plate_ddaz_unified.png', help='filename inside ComfyUI/input/')
    ap.add_argument('--driver-out', default='/workspace/out/drive_thin_720p.mp4')
    ap.add_argument('--prefix', default='vace_ddaz_720p')
    ap.add_argument('--seed', type=int, default=20261214)
    ap.add_argument('--keep-driver', action='store_true', help='Use an existing driver at --driver-out without overwriting it')
    args = ap.parse_args()

    os.makedirs('/workspace/out', exist_ok=True)
    if not args.keep_driver:
        build_thin_driver(os.path.join(COMFY, 'input', args.plate), args.driver_out)
    shutil.copy2(args.driver_out, f'{COMFY}/input/{os.path.basename(args.driver_out)}')

    s2 = {
        '1': loader('wan2.2_fun_vace_high_noise_14B_fp8_scaled.safetensors'),
        '2': loader('wan2.2_fun_vace_low_noise_14B_fp8_scaled.safetensors'),
        '3': {'class_type': 'LoraLoaderModelOnly', 'inputs': {'model': ['1', 0], 'lora_name': 'wan2.2_i2v_lightx2v_4steps_lora_v1_high_noise.safetensors', 'strength_model': 1.0}},
        '4': {'class_type': 'LoraLoaderModelOnly', 'inputs': {'model': ['2', 0], 'lora_name': 'wan2.2_i2v_lightx2v_4steps_lora_v1_low_noise.safetensors', 'strength_model': 1.0}},
        '5': {'class_type': 'ModelSamplingSD3', 'inputs': {'model': ['3', 0], 'shift': 5.0}},
        '6': {'class_type': 'ModelSamplingSD3', 'inputs': {'model': ['4', 0], 'shift': 5.0}},
        '7': {'class_type': 'CLIPLoader', 'inputs': {'clip_name': 'umt5_xxl_fp8_e4m3fn_scaled.safetensors', 'type': 'wan'}},
        '8': {'class_type': 'VAELoader', 'inputs': {'vae_name': 'wan_2.1_vae.safetensors'}},
        '9': {'class_type': 'CLIPTextEncode', 'inputs': {'clip': ['7', 0], 'text': 'Two shirtless adult men standing side by side against a plain warm beige studio wall, subtle natural breathing and gentle body sway, looking at camera, steady camera, photorealistic footage, sharp detailed faces, consistent identity'}},
        '10': {'class_type': 'CLIPTextEncode', 'inputs': {'clip': ['7', 0], 'text': 'woman, female, third person, extra people, cartoon, anime, morphing, flicker, deformed hands, text, watermark, logo, .com, url'}},
        '11': {'class_type': 'LoadVideo', 'inputs': {'file': os.path.basename(args.driver_out)}},
        '11c': {'class_type': 'GetVideoComponents', 'inputs': {'video': ['11', 0]}},
        '12': {'class_type': 'LoadImage', 'inputs': {'image': args.plate}},
        '13': {'class_type': 'WanVaceToVideo', 'inputs': {'positive': ['9', 0], 'negative': ['10', 0], 'vae': ['8', 0], 'width': 1280, 'height': 720, 'length': 81, 'batch_size': 1, 'strength': 1.0, 'control_video': ['11c', 0], 'reference_image': ['12', 0]}},
        '14': {'class_type': 'KSamplerAdvanced', 'inputs': {'model': ['5', 0], 'add_noise': 'enable', 'noise_seed': args.seed, 'steps': 4, 'cfg': 1.0, 'sampler_name': 'euler', 'scheduler': 'simple', 'positive': ['13', 0], 'negative': ['13', 1], 'latent_image': ['13', 2], 'start_at_step': 0, 'end_at_step': 2, 'return_with_leftover_noise': 'enable'}},
        '15': {'class_type': 'KSamplerAdvanced', 'inputs': {'model': ['6', 0], 'add_noise': 'disable', 'noise_seed': args.seed, 'steps': 4, 'cfg': 1.0, 'sampler_name': 'euler', 'scheduler': 'simple', 'positive': ['13', 0], 'negative': ['13', 1], 'latent_image': ['14', 0], 'start_at_step': 2, 'end_at_step': 4, 'return_with_leftover_noise': 'disable'}},
        '16': {'class_type': 'VAEDecode', 'inputs': {'samples': ['15', 0], 'vae': ['8', 0]}},
        '17': {'class_type': 'CreateVideo', 'inputs': {'images': ['16', 0], 'fps': 16.0}},
        '18': {'class_type': 'SaveVideo', 'inputs': {'video': ['17', 0], 'filename_prefix': args.prefix, 'format': 'mp4', 'codec': 'h264'}},
    }
    wait_done(call('/prompt', {'prompt': s2})['prompt_id'], 'STAGE2_VACE')
    vid = sorted([os.path.join(COMFY, 'output', f) for f in os.listdir(COMFY + '/output') if f.startswith(args.prefix) and f.endswith('.mp4')])[-1]
    dst = f'/workspace/out/{args.prefix}.mp4'
    shutil.copy2(vid, dst)
    print('VACE_SAVED', dst, flush=True)


if __name__ == '__main__':
    main()
