import os, json, traceback
import numpy as np
import torch
from PIL import Image, ImageDraw, ImageFilter
from diffusers import StableDiffusionXLPipeline, StableDiffusionXLImg2ImgPipeline
from insightface.app import FaceAnalysis

OUT = '/workspace/out'
os.makedirs(OUT, exist_ok=True)
cfg = json.load(open('/workspace/lustify_v7/unet/config.json'))
assert cfg.get('in_channels') == 4, f"BAD_UNET_CHANNELS {cfg.get('in_channels')}"
print('PIPE_LOADING', flush=True)
pipe = StableDiffusionXLPipeline.from_pretrained('/workspace/lustify_v7', torch_dtype=torch.float16)
pipe.load_lora_weights('/workspace/lora', weight_name='gay_sdxl.safetensors', adapter_name='gay')
pipe.set_adapters(['gay'], adapter_weights=[0.8])
img2img = StableDiffusionXLImg2ImgPipeline.from_pretrained('/workspace/lustify_v7', torch_dtype=torch.float16)
pipe.to('cuda')
img2img.to('cuda')

app = FaceAnalysis(name='antelopev2', root='/workspace')
app.prepare(ctx_id=0, det_size=(640, 640))

neg = ('woman, female, girl, feminine, breasts, vagina, third person, extra person, crowd, '
       'extra limbs, deformed hands, bad anatomy, painterly, cartoon, anime, illustration, '
       '3d render, watermark, text, blurry, low quality')
plates = {
    'a_wide':  (1024, 1024,
        'Gay NSFW SDXL, rating:explicit, 2boys, male_focus, photorealistic cinematic wide shot, '
        'two adult men having passionate gay sex on a bed in a warmly lit bedroom, exactly two adult men, '
        'realistic male bodies, sweat, 35mm film, high detail'),
    'b_close': (896, 1152,
        'Gay NSFW SDXL, rating:explicit, 2boys, male_focus, photorealistic close-up, '
        'two adult men having passionate gay sex, exactly two adult men, faces and bare male shoulders, '
        'man on left kissing man on right, warm lamp light, realistic skin texture, sweat, 85mm lens, high detail'),
    'c_wide2': (1024, 1024,
        'Gay NSFW SDXL, rating:explicit, 2boys, male_focus, photorealistic cinematic wide shot from the foot of the bed, '
        'two adult men making love in an intimate embrace, exactly two adult men, bare male backs, '
        'warm tungsten light, realistic anatomy, 35mm film, high detail'),
}
cards = {'dd': '/workspace/stills/dd_primary.jpg', 'az': '/workspace/stills/az_primary.jpg'}

def detect(img_pil):
    arr = np.array(img_pil.convert('RGB'))
    fs = app.get(arr)
    fs = sorted(fs, key=lambda f: f.bbox[0])
    return [(f.bbox, arr.shape[1], arr.shape[0]) for f in fs]

def oval_mask(w, h, sx=0.30, sy=0.34, blur=14):
    m = Image.new('L', (w, h), 0)
    d = ImageDraw.Draw(m)
    cx, cy = w / 2.0, h * 0.48
    d.ellipse((cx - sx * w, cy - sy * h, cx + sx * w, cy + sy * h), fill=255)
    return m.filter(ImageFilter.GaussianBlur(radius=blur))

def lock_face(base, bbox, card_path, scene_prompt, strength=0.50):
    W, H = base.size
    x1, y1, x2, y2 = [int(v) for v in bbox]
    fw, fh = max(8, x2 - x1), max(8, y2 - y1)
    side = max(fw, fh)
    pad = int(0.35 * side)
    X1, Y1 = max(0, x1 - pad), max(0, y1 - pad)
    X2, Y2 = min(W, x2 + pad), min(H, y2 + pad)
    cw, ch = X2 - X1, Y2 - Y1
    crop_base = base.crop((X1, Y1, X2, Y2)).convert('RGB')
    card = Image.open(card_path).convert('RGB').resize((fw, fh))
    mask = oval_mask(cw, ch)
    init = crop_base.copy()
    init.paste(card, (x1 - X1, y1 - Y1), oval_mask(fw, fh, sx=0.48, sy=0.48, blur=4))
    out = img2img(scene_prompt, negative_prompt=neg, image=init, strength=strength,
                  num_inference_steps=25, guidance_scale=5.5,
                  generator=torch.Generator('cuda').manual_seed(77)).images[0]
    ow, oh = out.size
    out = out.resize((cw, ch)) if (ow, oh) != (cw, ch) else out
    result = base.copy()
    result.paste(out, (X1, Y1), mask)
    return result

g = torch.Generator('cuda').manual_seed(20261210)
for seed in (101, 202):
    g.manual_seed(seed)
    for pname, (W, H, prompt) in plates.items():
        raw_fp = os.path.join(OUT, f'{pname}_s{seed}_raw.png')
        if not os.path.exists(raw_fp):
            im = pipe(prompt, negative_prompt=neg, num_inference_steps=30, guidance_scale=6.0,
                      height=H, width=W, generator=g).images[0]
            im.save(raw_fp)
            print('RAW_SAVED', raw_fp, flush=True)
        fs = detect(Image.open(raw_fp))
        print('FACES', pname, seed, len(fs), flush=True)
        if len(fs) == 2:
            cur = Image.open(raw_fp)
            cur = lock_face(cur, fs[0][0], cards['dd'], 'photorealistic face of an adult man, realistic skin, warm light, high detail')
            cur = lock_face(cur, fs[1][0], cards['az'], 'photorealistic face of an adult man, realistic skin, warm light, high detail')
            lock_fp = os.path.join(OUT, f'{pname}_s{seed}_locked.png')
            cur.save(lock_fp)
            print('LOCKED_SAVED', lock_fp, flush=True)
        else:
            print('SKIP_FACE_COUNT', pname, seed, len(fs), flush=True)
print('ALL_DONE', flush=True)
