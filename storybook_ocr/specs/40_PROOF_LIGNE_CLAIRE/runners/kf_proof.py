#!/usr/bin/env python3
"""Proof keyframes: HiDream-O1 (2048x1152) + Ming (2560x1440) from the spec files, then 1536x864 crops for LTX.
usage: kf_proof.py hidream|ming"""
import json, os, sys, time, subprocess, glob, shutil
from PIL import Image
M=sys.argv[1]; OUT=f"/workspace/bake/kf/{M}"; os.makedirs(OUT,exist_ok=True)
PY="/workspace/venv_img/bin/python"
spec=json.load(open(f"/workspace/{'o1' if M=='hidream' else 'ming'}_kf_spec.json"))
def log(*a): print(time.strftime('%H:%M:%S'),*a,flush=True)
def crop(src,dst,w=1536,h=864):
    im=Image.open(src).convert('RGB'); r=max(w/im.width,h/im.height)
    im=im.resize((round(im.width*r),round(im.height*r)),Image.LANCZOS)
    l,t=(im.width-w)//2,(im.height-h)//2; im.crop((l,t,l+w,t+h)).save(dst)
for k in spec['keyframes']:
    name=k['file'].replace('_ming.png','.png')  # LTX jobs expect sNN_start.png
    dst=f"{OUT}/{name}"
    if os.path.exists(dst): continue
    t0=time.time()
    if M=='hidream':
        cmd=[PY,'inference.py','--model_path','/workspace/hf/hidream','--prompt',k['prompt'],'--output_image',dst,
             '--height','1152','--width','2048','--model_type','full','--seed',str(k['seed'])]
        cwd='/workspace/HiDream-O1-Image'
        r=subprocess.run(cmd,cwd=cwd,capture_output=True,text=True)
    else:
        tmp=f"/workspace/bake/tmp_ming_{name}"; os.makedirs(tmp,exist_ok=True)
        cmd=[PY,'infer.py','--model','/workspace/hf/ming','--task','text-to-image','--prompt',k['prompt'],
             '--width','2560','--height','1440','--seed',str(k['seed']),'--output-dir',tmp,'--local-files-only']
        cwd='/workspace/Ming-Image'
        r=subprocess.run(cmd,cwd=cwd,capture_output=True,text=True)
        outs=sorted(glob.glob(f'{tmp}/**/*.png',recursive=True),key=os.path.getmtime)
        if outs: shutil.copy(outs[-1],dst)
    if os.path.exists(dst):
        crop(dst,f"/workspace/v3bundle/kf/{M}_{name}")
        log('OK',M,name,f'{time.time()-t0:.0f}s')
    else:
        log('FAIL',M,name,r.returncode,(r.stderr or r.stdout)[-1500:])
log('KF_END',M)
