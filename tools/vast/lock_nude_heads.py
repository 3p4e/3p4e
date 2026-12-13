#!/usr/bin/env python3
"""DEPRECATED / SUPERSEDED (2026-12-13): 2.3-2.6x head-blend caused bobblehead & neck halos.
Use tools/modal/modal_ddaz_jugg_v3.py (1:1 inner-face inpaint) instead. Kept for history only.

Lock faces on the rendered full-body nudes by re-rendering each head at high resolution
with its solo SDXL LoRA on JuggernautXL (the proven >=0.55 recipe), Poisson-blending it
back onto the nude body (genitals untouched), and gating with SFace.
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
SRC = '/workspace/out/gen_keyframes'
OUT = '/workspace/out/gen_locked'
CARD_DIR = '/workspace/out/gen_cards'
os.makedirs(OUT, exist_ok=True)
os.makedirs(CARD_DIR, exist_ok=True)

GATE = '/workspace/gate'
DD_CEN = np.load(f'{GATE}/faces/dd/centroid.npz')['centroid']
AZ_CEN = np.load(f'{GATE}/faces/az/centroid.npz')['centroid']
DD_CEN /= np.linalg.norm(DD_CEN)
AZ_CEN /= np.linalg.norm(AZ_CEN)
DET = cv2.FaceDetectorYN.create(f'{GATE}/tools/models/face_detection_yunet_2023mar.onnx', '', (320, 320), 0.6, 0.3, 5000)
REC = cv2.FaceRecognizerSF.create(f'{GATE}/tools/models/face_recognition_sface_2021dec.onnx', '')


def sface(img):
    h, w = img.shape[:2]
    DET.setInputSize((w, h))
    _, faces = DET.detect(img)
    if faces is None:
        return []
    out = []
    for f in faces:
        e = REC.feature(REC.alignCrop(img, f)).flatten()
        e /= np.linalg.norm(e)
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


def render_head(who, token, lora, strength, seed, angle):
    """Render a high-res 640x640 head+neck portrait on JuggernautXL (skips LoRA for tiny crop)."""
    sk = np.zeros((640, 640, 3), dtype=np.uint8)
    cv2.circle(sk, (320, 250), 170, (0, 0, 255), -1)
    cv2.line(sk, (320, 420), (320, 640), (255, 255, 255), 22)
    cv2.line(sk, (110, 580), (530, 580), (0, 255, 0), 28)
    sk_name = f'sk_head_{who}_{angle}_{seed}.png'
    cv2.imwrite(f'{COMFY}/input/{sk_name}', sk)
    ang_txt = 'facing slightly three-quarter to the camera' if 'three_quarter' in angle else 'looking directly at the camera'
    prompt = (
        f'photorealistic head and neck close-up portrait of one adult man, {token} {ang_txt}, '
        'plain warm beige studio wall background, natural skin texture, detailed eyes, short hair, '
        'soft even studio lighting from the left, 85mm lens'
    )
    neg = 'woman, female, girl, extra person, deformed face, cartoon, painting, illustration, watermark, text, logo'
    g = {
        '1': {'class_type': 'CheckpointLoaderSimple', 'inputs': {'ckpt_name': 'juggernautXL_version6Rundiffusion.safetensors'}},
        '2': {'class_type': 'LoraLoader', 'inputs': {'model': ['1', 0], 'clip': ['1', 1], 'lora_name': lora, 'strength_model': strength, 'strength_clip': 0.9}},
        '3': {'class_type': 'CLIPTextEncode', 'inputs': {'clip': ['2', 1], 'text': prompt}},
        '4': {'class_type': 'CLIPTextEncode', 'inputs': {'clip': ['2', 1], 'text': neg}},
        '5': {'class_type': 'LoadImage', 'inputs': {'image': sk_name}},
        '6': {'class_type': 'ControlNetLoader', 'inputs': {'control_net_name': 'OpenPoseXL2.safetensors'}},
        '7': {'class_type': 'ControlNetApplyAdvanced', 'inputs': {'positive': ['3', 0], 'negative': ['4', 0], 'control_net': ['6', 0], 'image': ['5', 0], 'strength': 0.85, 'start_percent': 0.0, 'end_percent': 0.85}},
        '8': {'class_type': 'EmptyLatentImage', 'inputs': {'width': 640, 'height': 640, 'batch_size': 1}},
        '9': {'class_type': 'KSampler', 'inputs': {'model': ['2', 0], 'positive': ['7', 0], 'negative': ['7', 1], 'latent_image': ['8', 0], 'seed': seed, 'steps': 28, 'cfg': 5.5, 'sampler_name': 'dpmpp_2m_sde', 'scheduler': 'karras', 'denoise': 1.0}},
        '10': {'class_type': 'VAEDecode', 'inputs': {'samples': ['9', 0], 'vae': ['1', 2]}},
        '11': {'class_type': 'SaveImage', 'inputs': {'images': ['10', 0], 'filename_prefix': f'head_{who}_{seed}'}},
    }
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
    p = sorted(glob.glob(f'{COMFY}/output/head_{who}_{seed}_*.png'))[-1]
    head = cv2.imread(p)
    gates = sface(head)
    best = max((f['best'] if f['who'] == who else 0.0) for f in gates) if gates else 0.0
    return head, best


def blend_head(body, head, who):
    faces = sface(body)
    bf = next((f for f in faces if f['_bbox'][2] > 60), faces[0] if faces else None)
    hf = sface(head)
    if not hf or bf is None:
        return body, False
    bx, by, bw, bh = bf['_bbox']
    # Expand target head box to include hair + chin + neck
    cx = bx + bw / 2
    cy = by + bh / 2
    tw, th = int(bw * 2.3), int(bh * 2.6)
    x0, y0 = int(cx - tw / 2), int(cy - th * 0.56)
    x0 = max(0, min(body.shape[1] - tw, x0))
    y0 = max(0, min(body.shape[0] - th, y0))
    x1, y1 = x0 + tw, y0 + th
    # Head source crop around its face bbox
    hx, hy, hw, hh = hf[0]['_bbox']
    hcx, hcy = hx + hw / 2, hy + hh / 2
    sw, sh = int(hw * 2.3), int(hh * 2.6)
    sx0 = max(0, min(head.shape[1] - sw, int(hcx - sw / 2)))
    sy0 = max(0, min(head.shape[0] - sh, int(hcy - sh * 0.56)))
    src = head[sy0:sy0 + sh, sx0:sx0 + sw].copy()
    if src.size == 0:
        return body, False
    src = cv2.resize(src, (tw, th), interpolation=cv2.INTER_LANCZOS4)
    mask = np.zeros((th, tw), dtype=np.uint8)
    cv2.ellipse(mask, (tw // 2, int(th * 0.45)), (int(tw * 0.40), int(th * 0.46)), 0, 0, 360, 255, -1)
    center = (x0 + tw // 2, y0 + th // 2)
    out = cv2.seamlessClone(src, body, mask, center, cv2.NORMAL_CLONE)
    return out, True


def main():
    recs = json.load(open(f'{SRC}/gate_results.json'))
    results = []
    head_cache = {}
    manifest = []
    for r in recs:
        who = r['who']
        angle = r['variant']
        hseed = 7001 if who == 'DD' else 8001
        key = (who, 'tq' if 'three_quarter' in angle else 'front')
        if key not in head_cache:
            lora = 'dd_ohwx.safetensors' if who == 'DD' else 'az_ohwx.safetensors'
            strength = 0.90 if who == 'DD' else 1.30
            token = 'ohwx_dd man,' if who == 'DD' else 'ohwx_az man,'
            head_cache[key] = render_head(who, token, lora, strength, hseed, angle)
        head, hbest = head_cache[key]
        body = cv2.imread(r['file'])
        locked, ok = blend_head(body, head, who)
        if not ok:
            print('BLEND_FAIL', r['file'], flush=True)
            continue
        gates = sface(locked)
        best = max((f['best'] if f['who'] == who else 0.0) for f in gates) if gates else 0.0
        passed = any(f['who'] == who and f['pass'] for f in gates)
        dest = os.path.join(OUT, 'locked_' + os.path.basename(r['file']))
        cv2.imwrite(dest, locked)
        if not passed:
            continue
        # Extract groin card: crotch is at ~y=690 on 832x1216
        cx = 416
        crop = locked[570:1010, cx - 200:cx + 200]
        crop = cv2.resize(crop, (512, 512), interpolation=cv2.INTER_CUBIC)
        state = 'erect' if 'erect' in angle else 'soft'
        cname = f"{'DDp' if who == 'DD' else 'AZp'}_{state}_{r['seed']}.png"
        cp = os.path.join(CARD_DIR, cname)
        cv2.imwrite(cp, crop)
        sha = hashlib.sha256(open(cp, 'rb').read()).hexdigest()
        manifest.append({'card': cname, 'who': who, 'state': state, 'angle': angle,
                         'source': os.path.basename(dest), 'sha256': sha, 'sface': best, 'pass': passed, 'provisional': True})
        results.append({'file': dest, 'who': who, 'ckpt': r['ckpt'], 'variant': angle, 'seed': r['seed'],
                        'head_sface': round(hbest, 3), 'body_sface': best, 'pass': passed, 'faces': gates})
        print(f"LOCKED {who} {r['ckpt'][:4]} {angle} s{r['seed']}: head={hbest:.3f} final={best:.3f} pass={passed}", flush=True)
    json.dump(results, open(f'{OUT}/locked_gate.json', 'w'), indent=2)
    json.dump(manifest, open(f'{CARD_DIR}/manifest.json', 'w'), indent=2)
    print('LOCK_DONE passed=', sum(x['pass'] for x in results), '/', len(results), flush=True)


if __name__ == '__main__':
    main()
