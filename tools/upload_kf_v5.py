import os, glob, subprocess, sys
SRC = 'media/abracadabra_render/kf_v3'
SCP = ['scp','-q','-o','StrictHostKeyChecking=no','-o','UserKnownHostsFile=/dev/null',
       '-o','ConnectTimeout=10','-i','/root/.ssh/vast_karsus','-P','35060']
SSH = ['ssh','-o','StrictHostKeyChecking=no','-o','UserKnownHostsFile=/dev/null',
       '-o','ConnectTimeout=10','-i','/root/.ssh/vast_karsus','-p','35060',
       'root@ssh5.vast.ai']
# what's already there
have = set()
try:
    out = subprocess.run(SSH + ['ls /workspace/k6_keyframes_v5/'], capture_output=True, text=True, timeout=40)
    have = set(x.strip() for x in out.stdout.split() if x.strip().endswith('.png'))
except Exception as e:
    print('list failed', e, flush=True)
print('already on box:', len(have), flush=True)
done = 0
for variant in ('day','night'):
    files = sorted(glob.glob(os.path.join(SRC, variant, 'kf_*.png')))
    assert len(files) == 35, (variant, len(files))
    for i, f in enumerate(files):
        name = f'k6kf_{variant}_{i:02d}.png'
        if name in have:
            continue
        remote = f'root@ssh5.vast.ai:/workspace/k6_keyframes_v5/{name}'
        for attempt in (1,2,3):
            try:
                subprocess.run(SCP + [f, remote], check=True, stderr=subprocess.DEVNULL, timeout=120)
                done += 1
                print(f'up {name} ({done})', flush=True)
                break
            except Exception as e:
                print(f'retry {attempt} {name} {e}', flush=True)
print('UPLOAD COMPLETE', done, flush=True)
