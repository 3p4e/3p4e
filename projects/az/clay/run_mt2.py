#!/usr/bin/env python3
"""AZ motion-transfer run v2 (owner 30 Nov, after draft 1: blades erased from the guide, hilt only, v4 LoRA): 27 reference segments x 9:16 + 16:9, in four batched stages, resume-safe.
1 clay (make_clay.py)  2 grey pass: IC-LoRA Layout-to-Render + AZ LoRA, no image  3 first frame: Qwen colourises the grey
pass's frame 0 (ComfyUI)  4 final: same + that first frame.  Output /workspace/mt/final/<id>_<v|h>.mp4"""
import json, os, subprocess, time, urllib.request
W="/workspace"; H=f"{W}/hf"; C=f"{W}/clay"; O=os.environ.get("MT_OUT",f"{W}/mt2"); CO=f"{C}/out2"; [os.makedirs(f"{O}/{d}",exist_ok=True) for d in ("grey","kf_in","kf","final")]; os.makedirs(CO,exist_ok=True)
S=json.load(open(f"{C}/shots.json"))
CLOSE={"01","02","08","24","26"}
ACT={"01":"holds the grip upright in both fists at chest height just below his chin, staring into the lens","02":"sweeps his forearm across his face",
"03":"whips the grip over his head and brings it down across his chest","04":"thrusts the grip out to his side and flips it behind his forearm",
"05":"in a low stance raises the grip above his head in a guard and cuts down","06":"spins on the spot with the grip whipping behind him",
"07":"twirls the grip in front of his body while stepping sideways","08":"swings the grip toward the camera","09":"turns and steps while twirling the grip close to the camera",
"10":"jumps with one knee raised and runs forward cutting spinning slashes","11":"drops into a low lunge and springs up spinning","12":"holds the grip behind him and beckons with his open left palm",
"13":"performs a jumping spin kick and lands in a crouch","14":"twirls the grip around his head and stops with it behind his neck","15a":"stands in a deep wide stance holding the grip horizontally at chest height",
"15b":"stands in a deep wide stance holding the grip horizontally at chest height","16":"twirls the grip in figure-eights on both sides of his body","17":"whirls the grip over his head close to the camera",
"18":"runs, his black boots stepping across pale gravel","19":"spins and cuts horizontal slashes","20":"spins the grip and jumps with one knee raised","21":"cuts two low slashes and jumps",
"22":"bends low sweeping the grip along the ground and spins back up","23":"slashes and freezes in a low stance pointing forward","24":"looks down, then slowly lifts his eyes to the lens",
"25":"stands small in the middle of the clearing holding the grip","26":"holds the grip upright in both fists at chest height just below his chin, staring into the lens"}
GRIP = "He holds a short dark metal grip, the size of a flashlight handle, in both hands."      # positive wording only (owner 1 Dec)
def prompt(s): return (f"azrl, a slim man with a closely shaved head with short dark stubble and a warm relaxed expression, in a charcoal sleeveless "
                      f"training shirt and black trousers, in a sunny park with tall trees and a pale gravel path, {ACT[s]}. {GRIP} "
                      f"Realistic daylight footage, natural proportions.")
def log(*a): print(time.strftime("%H:%M:%S"),*a,flush=True)
def ltx(clay,out,frames,w,h,ck,img=None,p=""):
    cmd=["uv","run","python","-m","ltx_pipelines.ic_lora","--transformer-path",f"{H}/diffusion_models/ltx-2.5-22b-distilled-transformer-bf16.safetensors",
     "--text-encoder-path",f"{H}/text_encoders/gemma4-12b-with-proj-ltx-2.5-bf16.safetensors","--video-vae-path",f"{H}/vae/ltx-2.5-video-vae-bf16.safetensors",
     "--audio-vae-path",f"{H}/vae/ltx-2.5-audio-vae-bf16.safetensors","--spatial-upsampler-path",f"{H}/latent_upscale_models/ltx-2.5-latent-spatial-upscaler-x2-bf16-1.0.safetensors",
     "--lora",f"{H}/ic/ltx-2.5-22b-ic-lora-layout-to-render-1.0.safetensors","1.0","--lora",os.environ.get("AZ_LORA_CLOSE" if ck=="02000" else "AZ_LORA_WIDE"),os.environ.get("AZ_STR","1.0"),
     "--video-conditioning",clay,"1.0","--stage-2-ic-lora","--prompt",p,"--width",str(w),"--height",str(h),"--num-frames",str(frames),"--frame-rate","24","--seed","42","--output-path",out]
    if img: cmd[cmd.index("--prompt"):cmd.index("--prompt")]=["--image",img,"-1",os.environ.get("KF_ST","0.5")]   # 0.5: pose and scene from the first frame, face from the AZ LoRA
    r=subprocess.run(cmd,cwd=f"{W}/LTX-2",capture_output=True,text=True)
    if r.returncode or not os.path.exists(out): log("LTX_FAIL",out,r.stderr[-1200:]); return False
    return True
def nframes(f): return int(subprocess.run(["ffprobe","-v","error","-count_frames","-select_streams","v","-show_entries","stream=nb_read_frames","-of","csv=p=0",f],capture_output=True,text=True).stdout.strip())
ONLY=[x for x in os.environ.get("ONLY","").split(",") if x]
JOBS=[(s["id"],a) for s in S for a in ("v","h") if not ONLY or s["id"] in ONLY]
dims={"v":(704,1280),"h":(1280,704)}
# 1 clay
for s in S:
    if not os.path.exists(f"{CO}/c{s['id']}_h.mp4"):
        subprocess.run([f"{W}/LTX-2/.venv/bin/python","make_clay2.py",f"ref/r{s['id']}.mp4",f"out2/c{s['id']}_v.mp4",f"out2/c{s['id']}_h.mp4"],cwd=C,capture_output=True)
        log("CLAY",s["id"],os.path.exists(f"{CO}/c{s['id']}_h.mp4"))
# 2 grey pass
for sid,a in JOBS:
    out=f"{O}/grey/{sid}_{a}.mp4"; clay=f"{CO}/c{sid}_{a}.mp4"
    if os.path.exists(out) or not os.path.exists(clay): continue
    t=time.time(); ok=ltx(clay,out,nframes(clay),*dims[a],"02000" if sid in CLOSE else "02500",p=prompt(sid)); log("GREY",sid,a,ok,round(time.time()-t),"s")
    if ok: subprocess.run(["ffmpeg","-v","error","-y","-i",out,"-frames:v","1",f"{O}/kf_in/{sid}_{a}.png"])
# 3 first frames (ComfyUI + Qwen)
subprocess.Popen(["python3","main.py","--listen","127.0.0.1","--port","8188"],cwd=f"{W}/ComfyUI",stdout=open(f"{W}/comfy.log","w"),stderr=subprocess.STDOUT)
for i in range(120):
    try: urllib.request.urlopen("http://127.0.0.1:8188/system_stats",timeout=5); break
    except Exception: time.sleep(5)
KP=("Turn this grey render into a realistic daylight photograph with exactly the same pose, hands, camera angle and framing. "
    "A slim man with a closely shaved head with short dark stubble, in a charcoal sleeveless training shirt and black trousers. " + GRIP + " "
    "The background is a sunny park with tall dark-green trees, blue sky and a pale gravel path. Natural colours, sharp focus.")
KP+=os.environ.get("KP_EXTRA","")  # e.g. fill instruction for frames whose grey padding bands survived
# 3a 9:16 first frames: colourise the grey frame (pose, framing, clothes, scene; the face comes from the AZ LoRA in the video pass)
jobs=[{"src":f"{O}/kf_in/{sid}_v.png","dst":f"{O}/kf/{sid}_v.png","prompt":KP} for sid,a in JOBS if a=="v" and os.path.exists(f"{O}/kf_in/{sid}_v.png")]
json.dump(jobs,open(f"{O}/kf_jobs.json","w")); subprocess.run(["python3",f"{C}/kf_edit.py",f"{O}/kf_jobs.json"])
# 3b 16:9 first frames from the 9:16 ones (same pose and look in both formats): place the 9:16 frame where its crop sits
#    in the 16:9 frame, let Qwen extend the park to the sides, paste the original centre back with a soft seam
import cv2, numpy as np
os.makedirs(f"{O}/kf_canvas",exist_ok=True); os.makedirs(f"{O}/kf_raw",exist_ok=True)
KH=("Extend this park photograph to the left and to the right: continue the sunny park with tall dark-green trees, blue sky, grass and the pale gravel path "
    "into the grey areas, matching the light and perspective. The man and everything in the centre stay exactly as they are.")
place={}
for sid,a in JOBS:
    if a!="h" or not os.path.exists(f"{O}/kf/{sid}_v.png"): continue
    mp=json.load(open(f"{CO}/c{sid}_map.json")); rw,rh=mp["ref"]; sh=mp["h"]["s"]; ox,oy=mp["h"]["ox"],mp["h"]["oy"]
    cw=704/mp["v"]["s"]; x=int(round(ox+mp["v"]["x0"][0]*sh)); w=int(round(cw*sh)); hgt=int(round(rh*sh)); y=int(round(oy))
    can=cv2.imread(f"{O}/kf_in/{sid}_h.png"); v=cv2.resize(cv2.imread(f"{O}/kf/{sid}_v.png"),(w,hgt),interpolation=cv2.INTER_AREA)
    can[y:y+hgt,x:x+w]=v; cv2.imwrite(f"{O}/kf_canvas/{sid}_h.png",can); place[sid]=(x,y,w,hgt)
jobs=[{"src":f"{O}/kf_canvas/{sid}_h.png","dst":f"{O}/kf_raw/{sid}_h.png","prompt":KH} for sid in place]
json.dump(jobs,open(f"{O}/kf_jobs_h.json","w")); subprocess.run(["python3",f"{C}/kf_edit.py",f"{O}/kf_jobs_h.json"])
for sid,(x,y,w,hgt) in place.items():
    if not os.path.exists(f"{O}/kf_raw/{sid}_h.png") or os.path.exists(f"{O}/kf/{sid}_h.png"): continue
    out=cv2.imread(f"{O}/kf_raw/{sid}_h.png").astype(np.float32); can=cv2.imread(f"{O}/kf_canvas/{sid}_h.png").astype(np.float32)
    m=np.zeros(out.shape[:2],np.float32); f=24; m[y:y+hgt,x+f:x+w-f]=1; m=cv2.GaussianBlur(m,(0,0),f/2)[...,None]
    cv2.imwrite(f"{O}/kf/{sid}_h.png",(can*m+out*(1-m)).clip(0,255).astype(np.uint8))
log("KF_H_DONE")
subprocess.run(["pkill","-f","[m]ain.py --listen"]); time.sleep(5)
# 4 final
for sid,a in JOBS:
    out=f"{O}/final/{sid}_{a}.mp4"; clay=f"{CO}/c{sid}_{a}.mp4"; kf=f"{O}/kf/{sid}_{a}.png"
    if os.path.exists(out) or not os.path.exists(kf): continue
    t=time.time(); ok=ltx(clay,out,nframes(clay),*dims[a],"02000" if sid in CLOSE else "02500",img=kf,p=prompt(sid)); log("FINAL",sid,a,ok,round(time.time()-t),"s")
log("MT_DONE")
