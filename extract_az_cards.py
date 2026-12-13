import cv2
import numpy as np
from pathlib import Path
import json
import hashlib

uploads = Path('/a0/usr/uploads')
output_dir = Path('media/ddaz_gen_probe/az_real_cards_v3')
output_dir.mkdir(parents=True, exist_ok=True)

manifest = []

pelvic_hints = {
    'MVIMG_20261024_154055.jpg': {'y_rel': 0.65, 'x_center': 0.5},
    'MVIMG_20261024_154102.jpg': {'y_rel': 0.64, 'x_center': 0.5},
    'MVIMG_20261024_163423.jpg': {'y_rel': 0.68, 'x_center': 0.5},
    'MVIMG_20261024_165421.jpg': {'y_rel': 0.65, 'x_center': 0.5},
    'MVIMG_20261024_165429.jpg': {'y_rel': 0.62, 'x_center': 0.5},
    'MVIMG_20261024_165434.jpg': {'y_rel': 0.61, 'x_center': 0.37},
}

for f in sorted(uploads.glob('MVIMG_20261024_*.jpg')):
    img = cv2.imread(str(f))
    if img is None:
        continue
    h, w = img.shape[:2]
    
    hint = pelvic_hints.get(f.name, {'y_rel': 0.65, 'x_center': 0.5})
    pelvic_y = int(h * hint['y_rel'])
    pelvic_x = int(w * hint['x_center'])
    
    crop_size = int(h / 6)
    crop_size = min(crop_size, w, h)
    
    gx_start = max(0, pelvic_x - crop_size // 2)
    gy_start = max(0, pelvic_y - crop_size // 2)
    gx_end = min(w, gx_start + crop_size)
    gy_end = min(h, gy_start + crop_size)
    
    if gx_end - gx_start < crop_size:
        gx_start = max(0, gx_end - crop_size)
    if gy_end - gy_start < crop_size:
        gy_start = max(0, gy_end - crop_size)
    
    crop = img[gy_start:gy_end, gx_start:gx_end]
    if crop.size == 0:
        print(f'{f.name}: crop failed')
        continue
    
    crop_512 = cv2.resize(crop, (512, 512), interpolation=cv2.INTER_AREA if crop.shape[0] > 512 else cv2.INTER_CUBIC)
    
    out_name = 'AZp_real_v3_' + f.stem + '.png'
    out_path = output_dir / out_name
    cv2.imwrite(str(out_path), crop_512, [cv2.IMWRITE_PNG_COMPRESSION, 1])
    
    with open(out_path, 'rb') as fp:
        sha256 = hashlib.sha256(fp.read()).hexdigest()
    
    manifest.append({
        'file': out_name,
        'source': f.name,
        'source_dims': str(w) + 'x' + str(h),
        'pelvic_center_est': '(' + str(pelvic_x) + ', ' + str(pelvic_y) + ')',
        'crop_region': 'y=' + str(gy_start) + ':' + str(gy_end) + ', x=' + str(gx_start) + ':' + str(gx_end),
        'crop_size': crop_size,
        'sha256': sha256,
        'y_rel': hint['y_rel'],
        'state': 'soft'
    })
    print(f.name + ' -> ' + out_name)
    print('  Pelvic est: (' + str(pelvic_x) + ', ' + str(pelvic_y) + ') at y_rel=' + str(hint['y_rel']))
    print('  Crop: ' + str(crop_size) + 'x' + str(crop_size) + ' at y=' + str(gy_start) + ':' + str(gy_end) + ', x=' + str(gx_start) + ':' + str(gx_end))

with open(output_dir / 'manifest.json', 'w') as fp:
    json.dump(manifest, fp, indent=2)
print('Saved ' + str(len(manifest)) + ' cards to ' + str(output_dir))
