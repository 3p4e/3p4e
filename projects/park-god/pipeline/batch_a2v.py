#!/usr/bin/env python3
"""LTX-2.5 audio+image -> video (lip-sync). Audio tokens frozen; original wav muxed in.
jobs.json: {"fps":24,"negative":..,"jobs":[{"id","start","audio","prompt","seed","frames","strength"}]}"""
import json, os, shutil, sys, time, urllib.request
BASE="http://127.0.0.1:"+os.environ.get("PORT","8199"); B="/workspace/park"; OUT="/workspace/out"; os.makedirs(OUT,exist_ok=True)
C=os.environ["COMFY"]; cfg=json.load(open(f"{B}/jobs.json"))
UNET="ltx-2.5-22b-distilled-transformer-comfy-int8-convrot.safetensors"
TE="gemma4-12b-with-proj-ltx-2.5-comfy-int8-convrot.safetensors"
VVAE="ltx-2.5-video-vae-bf16.safetensors"; AVAE="ltx-2.5-audio-vae-bf16.safetensors"
SIG="1.0, 0.99375, 0.9875, 0.98125, 0.975, 0.909375, 0.725, 0.421875, 0.0"
def log(*a): print(time.strftime("%H:%M:%S"),*a,flush=True)
def graph(j):
    for k in ("start","audio"): shutil.copy(f"{B}/kf/{j[k]}",f"{C}/input/{j[k]}")
    F=j["frames"]; fps=cfg["fps"]
    return {
     "1":{"class_type":"LoadImage","inputs":{"image":j["start"]}},
     "2":{"class_type":"UNETLoader","inputs":{"unet_name":UNET,"weight_dtype":"default"}},
     "3":{"class_type":"VAELoader","inputs":{"vae_name":VVAE}},
     "3a":{"class_type":"VAELoader","inputs":{"vae_name":AVAE}},
     "4":{"class_type":"CLIPLoader","inputs":{"clip_name":TE,"type":"ltxv"}},
     "5":{"class_type":"CLIPTextEncode","inputs":{"text":j["prompt"],"clip":["4",0]}},
     "6":{"class_type":"CLIPTextEncode","inputs":{"text":cfg["negative"],"clip":["4",0]}},
     "7":{"class_type":"LTXVConditioning","inputs":{"positive":["5",0],"negative":["6",0],"frame_rate":fps}},
     "20":{"class_type":"LTXVPreprocess","inputs":{"image":["1",0],"img_compression":18}},
     "21":{"class_type":"EmptyLTXVLatentVideo","inputs":{"width":j.get("w",1280),"height":j.get("h",704),"length":F,"batch_size":1}},
     "22":{"class_type":"LTXVImgToVideoInplace","inputs":{"vae":["3",0],"image":["20",0],"latent":["21",0],"strength":j.get("strength",0.8),"bypass":False}},
     "30":{"class_type":"LoadAudio","inputs":{"audio":j["audio"]}},
     "31":{"class_type":"TrimAudioDuration","inputs":{"audio":["30",0],"start_index":0.0,"duration":F/fps}},
     "32":{"class_type":"LTXVAudioVAEEncode","inputs":{"audio":["31",0],"audio_vae":["3a",0]}},
     "33":{"class_type":"SolidMask","inputs":{"value":0.0,"width":1024,"height":1024}},
     "34":{"class_type":"SetLatentNoiseMask","inputs":{"samples":["32",0],"mask":["33",0]}},
     "35":{"class_type":"LTXVConcatAVLatent","inputs":{"video_latent":["22",0],"audio_latent":["34",0]}},
     "40":{"class_type":"RandomNoise","inputs":{"noise_seed":j["seed"]}},
     "41":{"class_type":"CFGGuider","inputs":{"model":["2",0],"positive":["7",0],"negative":["7",1],"cfg":1.0}},
     "42":{"class_type":"KSamplerSelect","inputs":{"sampler_name":"euler_ancestral"}},
     "43":{"class_type":"ManualSigmas","inputs":{"sigmas":SIG}},
     "44":{"class_type":"SamplerCustomAdvanced","inputs":{"noise":["40",0],"guider":["41",0],"sampler":["42",0],"sigmas":["43",0],"latent_image":["35",0]}},
     "45":{"class_type":"LTXVSeparateAVLatent","inputs":{"av_latent":["44",0]}},
     "50":{"class_type":"VAEDecodeTiled","inputs":{"samples":["45",0],"vae":["3",0],"tile_size":512,"overlap":64,"temporal_size":128,"temporal_overlap":32}},
     "51":{"class_type":"CreateVideo","inputs":{"images":["50",0],"audio":["31",0],"fps":fps}},
     "52":{"class_type":"SaveVideo","inputs":{"video":["51",0],"filename_prefix":"a2v_"+j["id"],"format":"auto","codec":"auto"}}}
info=json.load(urllib.request.urlopen(BASE+"/object_info",timeout=120)); first=True
for j in cfg["jobs"]:
    dst=f"{OUT}/{j['id']}.mp4"
    if os.path.exists(dst) and os.path.getsize(dst)>100000: continue
    wf=graph(j)
    if first:
        miss=[x["class_type"] for x in wf.values() if x["class_type"] not in info]
        bad=[(n,x["class_type"],k) for n,x in wf.items() if x["class_type"] in info for k in x["inputs"]
             if k not in set(info[x["class_type"]]["input"].get("required",{}))|set(info[x["class_type"]]["input"].get("optional",{}))]
        log("VALIDATE",miss,bad); first=False
        if miss: sys.exit(2)
        for n,ct,k in bad: wf[n]["inputs"].pop(k)   # drop unknown widget names (e.g. codec) rather than die
    t0=time.time()
    try: pid=json.load(urllib.request.urlopen(urllib.request.Request(BASE+"/prompt",data=json.dumps({"prompt":wf}).encode(),headers={"Content-Type":"application/json"}),timeout=120))["prompt_id"]
    except urllib.error.HTTPError as e: log("SUBMIT_ERR",j["id"],e.read().decode()[:1500]); continue
    done=None
    while time.time()-t0<1500:
        time.sleep(8)
        try: h=json.load(urllib.request.urlopen(BASE+"/history/"+pid,timeout=30))
        except Exception: continue
        if pid in h and (h[pid].get("status",{}).get("completed") or h[pid].get("status",{}).get("status_str")=="error"): done=h[pid]; break
    if not done or done["status"].get("status_str")=="error": log("FAIL",j["id"],json.dumps((done or {}).get("status",{}))[:1500]); continue
    for o in done["outputs"].values():
        for v in (o.get("videos") or o.get("images") or []):
            p=os.path.join(C+"/output",v.get("subfolder",""),v["filename"])
            if p.endswith(".mp4"): shutil.copy(p,dst)
    log("DONE",j["id"],int(time.time()-t0),"s",os.path.exists(dst))
