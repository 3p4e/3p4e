#!/usr/bin/env python3
"""Render provisional nude keyframes on box 65529577, gate faces with SFace (>=0.50),
and extract provisional DDp/AZp groin reference cards + manifest.
"""
import glob
import hashlib
import json
import os
import time
import urllib.error
import urllib.request

import cv2
import numpy as np

COMFY = '/opt/workspace-internal/ComfyUI'
API = 'http://127.0.0.1:8188'
OUT = '/workspace/out/gen_keyframes'
CARD_DIR = '/workspace/out/gen_cards'
os.makedirs(OUT, exist_ok=True)
os.makedirs(CARD_DIR, exist_ok=True)

GATE = '/workspace/gate'
DD_CEN = np.load(f'{GATE}/faces/dd/centroid.npz')['centroid']
AZ_CEN = np.load(f'{GATE}/faces/az/centroid.npz')['centroid']
DD_CEN = DD_CEN / np.linalg.norm(DD_CEN)
AZ_CEN = AZ_CEN / np.linalg.norm(AZ_CEN)

DET = cv2.FaceDetectorYN.create(f'{GATE}/tools/models/face_detection_yunet_2023mar.onnx', '', (320, 320), 0.6, 0.3, 5000)
REC = cv2.FaceRecognizerSF.create(f'{GATE}/tools/models/face_recognition_sface_2021dec.onnx', '')


def sface_gate(img):
    h, w = img.shape[:2]
    scale = min(1.0, 1280.0 / max(h, w))
    small = cv2.resize(img, (round(w * scale), round(h * scale)), interpolation=cv2.INTER_AREA) if scale < 1 else img
    DET.setInputSize((small.shape[1], small.shape[0]))
    _, faces = DET.detect(small)
    if faces is None:
        return []
    faces = faces.copy()
    faces[:, :14] /= scale
    out = []
    for f in faces:
        e = REC.feature(REC.alignCrop(img, f)).flatten()
        e = e / np.linalg.norm(e)
        px = int(min(f[2], f[3]))
        sdd, saz = float(e @ DD_CEN), float(e @ AZ_CEN)
        who = 'DD' if sdd >= saz else 'AZ'
        out.append({'px': px, 'dd': round(sdd, 3), 'az': round(saz, 3), 'who': who,
                    'best': round(max(sdd, saz), 3), 'pass': max(sdd, saz) >= 0.50 and px >= 112,
                    '_bbox': [float(v) for v in f[:4]]})
    return out


def call(path, body=None):
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(API + path, data=data, headers={'Content-Type': 'application/json'})
    try:
        return json.loads(urllib.request.urlopen(req, timeout=600).read().decode())
    except urllib.error.HTTPError as e:
        raise RuntimeError(f'HTTP {e.code}: ' + e.read().decode()[:600])


def make_skeleton(variant, path):
    """832x1216 full-body standing skeleton; head centered at (416, 155), crotch at y=690."""
    c = np.zeros((1216, 832, 3), dtype=np.uint8)
    cx = 416
    cv2.circle(c, (cx, 155), 78, (0, 0, 255), -1)
    cv2.line(c, (cx, 233), (cx, 690), (255, 255, 255), 9)
    cv2.line(c, (cx - 145, 295), (cx + 145, 295), (0, 255, 0), 13)
    # legs
    cv2.line(c, (cx - 85, 690), (cx - 105, 930), (255, 0, 0), 12)
    cv2.line(c, (cx - 85, 690), (cx + 85, 690), (255, 0, 0), 14)
    if variant == 'front_soft':
        cv2.line(c, (cx - 105, 930), (cx - 110, 1140), (255, 0, 0), 11)
        cv2.line(c, (cx + 85, 690), (cx + 105, 930), (255, 0, 0), 12)
        cv2.line(c, (cx + 105, 930), (cx + 110, 1140), (255, 0, 0), 11)
        cv2.line(c, (cx - 145, 295), (cx - 195, 490), (0, 200, 0), 11)
        cv2.line(c, (cx - 195, 490), (cx - 185, 685), (0, 255, 0), 10)
        cv2.line(c, (cx + 145, 295), (cx + 195, 490), (0, 200, 0), 11)
        cv2.line(c, (cx + 195, 490), (cx + 185, 685), (0, 255, 0), 10)
    elif variant == 'three_quarter':
        cv2.line(c, (cx - 105, 930), (cx - 150, 1135), (255, 0, 0), 11)
        cv2.line(c, (cx + 85, 690), (cx + 95, 930), (255, 0, 0), 12)
        cv2.line(c, (cx + 95, 930), (cx + 105, 1145), (255, 0, 0), 11)
        cv2.line(c, (cx - 145, 295), (cx - 185, 480), (0, 200, 0), 11)
        cv2.line(c, (cx - 185, 480), (cx - 175, 675), (0, 255, 0), 10)
        cv2.line(c, (cx + 145, 295), (cx + 165, 480), (0, 200, 0), 11)
        cv2.line(c, (cx + 165, 480), (cx + 155, 670), (0, 255, 0), 10)
    else:  # semi
        cv2.line(c, (cx - 105, 930), (cx - 125, 1135), (255, 0, 0), 11)
        cv2.line(c, (cx + 105, 930), (cx + 125, 1135), (255, 0, 0), 11)
        cv2.line(c, (cx - 145, 295), (cx - 205, 485), (0, 200, 0), 11)
        cv2.line(c, (cx - 205, 485), (cx - 195, 680), (0, 255, 0), 10)
        cv2.line(c, (cx + 145, 295), (cx + 205, 485), (0, 200, 0), 11)
        cv2.line(c, (cx + 205, 485), (cx + 195, 680), (0, 255, 0), 10)
    cv2.imwrite(path, c)
    return os.path.basename(path)


SPECS = [
    ('lustifySDXLNSFWSFW_v20.safetensors', 'front_soft', 'soft hanging flaccid circumcised penis, dark trimmed pubic hair', 101),
    ('lustifySDXLNSFWSFW_v20.safetensors', 'front_soft', 'soft hanging flaccid uncut penis with foreskin, trimmed pubic hair', 102),
    ('lustifySDXLNSFWSFW_v20.safetensors', 'three_quarter', 'soft hanging flaccid penis, three-quarter view, pubic hair', 103),
    ('lustifySDXLNSFWSFW_v20.safetensors', 'semi', 'semi-erect penis, circumcised, natural adult anatomy', 104),
    ('juggernautXL_version6Rundiffusion.safetensors', 'front_soft', 'soft hanging flaccid circumcised penis, trimmed pubic hair', 201),
    ('juggernautXL_version6Rundiffusion.safetensors', 'three_quarter', 'soft hanging flaccid penis, three-quarter view, pubic hair', 202),
]


def render(who, token, lora, strength, ckpt, variant, gen_desc, seed):
    sk_name = make_skeleton(variant, f'{COMFY}/input/sk_gen_{who}_{variant}_{seed}.png')
    prompt = (
        f'photorealistic full-body nude studio photograph of one nude adult man, {token} '
        f'standing completely naked facing the camera in the center of a plain warm beige seamless studio wall, '
        f'head to mid-shin visible, feet near bottom edge, arms relaxed at his sides away from his groin, '
        f'{gen_desc}, visible navel, defined hips, natural skin texture, detailed eyes, soft even studio light, 85mm lens'
    )
    neg = (
        'clothed, underwear, briefs, boxers, pants, shorts, towel, woman, female, girl, second person, extra person, '
        'extra limbs, extra penis, deformed genitals, fused legs, hands covering groin, deformed hands, '
        'cartoon, painting, illustration, 3d render, plastic skin, watermark, text, logo, cropped head'
    )
    g = {
        '1': {'class_type': 'CheckpointLoaderSimple', 'inputs': {'ckpt_name': ckpt}},
        '2': {'class_type': 'LoraLoader', 'inputs': {'model': ['1', 0], 'clip': ['1', 1], 'lora_name': lora, 'strength_model': strength, 'strength_clip': 0.9}},
        '3': {'class_type': 'CLIPTextEncode', 'inputs': {'clip': ['2', 1], 'text': prompt}},
        '4': {'class_type': 'CLIPTextEncode', 'inputs': {'clip': ['2', 1], 'text': neg}},
        '5': {'class_type': 'LoadImage', 'inputs': {'image': sk_name}},
        '6': {'class_type': 'ControlNetLoader', 'inputs': {'control_net_name': 'OpenPoseXL2.safetensors'}},
        '7': {'class_type': 'ControlNetApplyAdvanced', 'inputs': {'positive': ['3', 0], 'negative': ['4', 0], 'control_net': ['6', 0], 'image': ['5', 0], 'strength': 0.80, 'start_percent': 0.0, 'end_percent': 0.80}},
        '8': {'class_type': 'EmptyLatentImage', 'inputs': {'width': 832, 'height': 1216, 'batch_size': 1}},
        '9': {'class_type': 'KSampler', 'inputs': {'model': ['2', 0], 'positive': ['7', 0], 'negative': ['7', 1], 'latent_image': ['8', 0], 'seed': seed, 'steps': 30, 'cfg': 5.5, 'sampler_name': 'dpmpp_2m_sde', 'scheduler': 'karras', 'denoise': 1.0}},
        '10': {'class_type': 'VAEDecode', 'inputs': {'samples': ['9', 0], 'vae': ['1', 2]}},
        '11': {'class_type': 'SaveImage', 'inputs': {'images': ['10', 0], 'filename_prefix': f'gen_{who}_{ckpt[:4]}_{variant}_{seed}'}},
    }
    t0 = time.time()
    pid = call('/prompt', {'prompt': g})['prompt_id']
    deadline = time.time() + 1800
    while time.time() < deadline:
        h = call('/history/' + pid)
        if pid in h:
            if h[pid]['status'].get('status_str') == 'error':
                raise RuntimeError(str(h[pid])[-500:])
            if h[pid]['status']['completed']:
                break
        time.sleep(1.0)
    else:
        raise RuntimeError(f"ComfyUI poll timeout for {pid}")
    out = sorted(glob.glob(f"{COMFY}/output/gen_{who}_{ckpt[:4]}_{variant}_{seed}_*.png"))[-1]
    img = cv2.imread(out)
    gates = sface_gate(img)
    best = max((f['best'] if f['who'] == who else 0.0) for f in gates) if gates else 0.0
    passed = any(f['who'] == who and f['pass'] for f in gates)
    dest = os.path.join(OUT, os.path.basename(out))
    cv2.imwrite(dest, img)
    rec = {'file': dest, 'who': who, 'ckpt': ckpt, 'variant': variant, 'seed': seed,
           'elapsed_s': round(time.time() - t0, 1), 'faces': gates, 'target_best': round(best, 3), 'pass': passed}
    print(f"{who} {ckpt[:4]} {variant} s{seed}: {rec['elapsed_s']}s faces={len(gates)} target={best:.3f} pass={passed}", flush=True)
    return rec


def extract_groin_cards(recs):
    manifest = []
    for r in recs:
        if not r['pass']:
            continue
        img = cv2.imread(r['file'])
        who = r['who']
        # Head center ~ (416, 155); crotch ~ y=690 at 832x1216. Locate via widest hip/skin heuristic around y 580..880
        # Use upper-body head x if detected, else 416
        f = [x for x in r['faces'] if x['who'] == who]
        cx = int(f[0]['_bbox'][0] + f[0]['_bbox'][2] / 2) if f else 416
        cx = max(256, min(832 - 256, cx))
        crop = img[560:1040, cx - 220:cx + 220]  # navel -> mid-thigh, 440x480
        crop = cv2.resize(crop, (512, 512), interpolation=cv2.INTER_CUBIC)
        state = 'erect' if 'erect' in r['variant'] else 'soft'
        name = f"{'DDp' if who == 'DD' else 'AZp'}_{state}_{r['seed']}.png"
        p = os.path.join(CARD_DIR, name)
        cv2.imwrite(p, crop)
        sha = hashlib.sha256(open(p, 'rb').read()).hexdigest()
        manifest.append({'card': name, 'who': who, 'state': state, 'angle': r['variant'],
                         'source': os.path.basename(r['file']), 'sha256': sha, 'provisional': True})
        print('CARD', name, 'sha256', sha[:12], flush=True)
    json.dump(manifest, open(os.path.join(CARD_DIR, 'manifest.json'), 'w'), indent=2)


def main():
    all_recs = []
    for who, token, lora, strength in [('DD', 'ohwx_dd man,', 'dd_ohwx.safetensors', 0.90),
                                       ('AZ', 'ohwx_az man,', 'az_ohwx.safetensors', 1.30)]:
        for ckpt, variant, gen_desc, seed in SPECS:
            s = seed + (1000 if who == 'AZ' else 0)
            try:
                all_recs.append(render(who, token, lora, strength, ckpt, variant, gen_desc, s))
            except Exception as e:
                print('ERR', who, ckpt, e, flush=True)
    json.dump(all_recs, open(os.path.join(OUT, 'gate_results.json'), 'w'), indent=2)
    extract_groin_cards(all_recs)
    print('ALL_DONE passed=', sum(r['pass'] for r in all_recs), '/', len(all_recs), flush=True)


if __name__ == '__main__':
    main()
