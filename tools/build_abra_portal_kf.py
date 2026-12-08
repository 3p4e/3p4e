import subprocess, os
from pathlib import Path
from PIL import Image, ImageEnhance

PROJ = Path('/a0/usr/projects/vast')
BATCH = PROJ/'media/abracadabra_render/batch'
WAND = PROJ/'projects/abracadabra-menu/assets/video'
OUT = PROJ/'media/abracadabra_render/kf_portal'
OUT.mkdir(parents=True, exist_ok=True)
W,H = 544,736

# item idx -> batch clip (abra_{idx:02d}_*.mp4)
ITEMS = [0,1,2,3,4,5,6,7,9,10,16,18]

def food_frame(idx, t=0.3):
    clips = sorted(BATCH.glob(f'abra_{idx:02d}_*.mp4'))
    if not clips: return None
    tmp = f'/tmp/_food_{idx}.png'
    subprocess.run(['ffmpeg','-y','-ss',str(t),'-i',str(clips[0]),'-frames:v','1','-q:v','2',tmp],capture_output=True)
    return Image.open(tmp).convert('RGBA') if os.path.exists(tmp) else None

def portal_bg(kind):
    src = WAND/f'wand_idle_{kind}.mp4'
    tmp = f'/tmp/_portal_{kind}.png'
    subprocess.run(['ffmpeg','-y','-ss','2.0','-i',str(src),'-frames:v','1','-q:v','2',tmp],capture_output=True)
    im = Image.open(tmp).convert('RGBA').resize((W,H), Image.LANCZOS)
    return im

def crop_to_food(im):
    # center-crop to square-ish, keep the dish
    w,h = im.size
    s = min(w,h)
    l = (w-s)//2; t_ = (h-s)//2
    return im.crop((l,t_,l+s,t_+s))

for kind in ['day','night']:
    bg = portal_bg(kind)
    for idx in ITEMS:
        food = food_frame(idx)
        if not food:
            print(f'MISS food idx={idx}'); continue
        food = crop_to_food(food)
        # scale food to ~46% width
        fw = int(W*0.46)
        fh = int(food.height*fw/food.width)
        food = food.resize((fw,fh), Image.LANCZOS)
        # brightness/contrast match deployed look
        food = ImageEnhance.Brightness(food).enhance(1.05)
        food = ImageEnhance.Contrast(food).enhance(1.08)
        canvas = bg.copy()
        # place food lower-center (portal ring is upper-center)
        px = (W-fw)//2
        py = int(H*0.52) - fh//2
        canvas.alpha_composite(food, (px,py))
        out = OUT/f'kf_{kind}_{idx:02d}.png'
        canvas.convert('RGB').save(out, quality=95)
        print(f'{out.name}: food {fw}x{fh} @({px},{py})')

d = len(list(OUT.glob('kf_day_*.png')))
n = len(list(OUT.glob('kf_night_*.png')))
print(f'PORTAL KF: day={d} night={n} total={d+n}')
