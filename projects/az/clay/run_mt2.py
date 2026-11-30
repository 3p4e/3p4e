#!/usr/bin/env python3
"""AZ motion-transfer run v2 (owner 30 Nov, after draft 1: blades erased from the guide, hilt only, v4 LoRA): 27 reference segments x 9:16 + 16:9, in four batched stages, resume-safe.
1 clay (make_clay.py)  2 grey pass: IC-LoRA Layout-to-Render + AZ LoRA, no image  3 first frame: Qwen colourises the grey
pass's frame 0 (ComfyUI)  4 final: same + that first frame.  Output /workspace/mt/final/<id>_<v|h>.mp4"""
import json, os, subprocess, time, urllib.request
W="/workspace"; H=f"{W}/hf"; C=f"{W}/clay"; O=f"{W}/mt2"; CO=f"{C}/out2"; [os.makedirs(f"{O}/{d}",exist_ok=True) for d in ("grey","kf_in","kf","final")]; os.makedirs(CO,exist_ok=True)
S=json.load(open(f"{C}/shots.json"))
CLOSE={"01","02","08","24","26"}
ACT={"01":"holds the hilt upright in both fists at chest height just below his chin, staring into the lens","02":"sweeps his forearm across his face",
"03":"whips the hilt over his head and brings it down across his chest","04":"thrusts the hilt out to his side and flips it behind his forearm",
"05":"in a low stance raises the hilt above his head in a guard and cuts down","06":"spins on the spot with the hilt whipping behind him",
"07":"twirls the hilt in front of his body while stepping sideways","08":"swings the hilt toward the camera","09":"turns and steps while twirling the hilt close to the camera",
"10":"jumps with one knee raised and runs forward cutting spinning slashes","11":"drops into a low lunge and springs up spinning","12":"holds the hilt behind him and beckons with his open left palm",
"13":"performs a jumping spin kick and lands in a crouch","14":"twirls the hilt around his head and stops with it behind his neck","15a":"stands in a deep wide stance holding the hilt horizontally at chest height",
"15b":"stands in a deep wide stance holding the hilt horizontally at chest height","16":"twirls the hilt in figure-eights on both sides of his body","17":"whirls the hilt over his head close to the camera",
"18":"runs, his black boots stepping across pale gravel","19":"spins and cuts horizontal slashes","20":"spins the hilt and jumps with one knee raised","21":"cuts two low slashes and jumps",
"22":"bends low sweeping the hilt along the ground and spins back up","23":"slashes and freezes in a low stance pointing forward","24":"looks down, then slowly lifts his eyes to the lens",
"25":"stands small in the middle of the clearing holding the hilt","26":"holds the hilt upright in both fists at chest height just below his chin, staring into the lens"}
def prompt(s): return (f"azrl, a lean bald man in a charcoal sleeveless training shirt and black trousers, in a sunny park with tall trees and a pale gravel path, "
                      f"{ACT[s]}. He holds a short double hilt, about 55 cm long, gunmetal and brushed silver with thin gold rings, gripped in his hands; nothing extends beyond it. Realistic daylight footage, natural proportions.")
def log(*a): print(time.strftime("%H:%M:%S"),*a,flush=True)
def ltx(clay,out,frames,w,h,ck,img=None,p=""):
    cmd=["uv","run","python","-m","ltx_pipelines.ic_lora","--transformer-path",f"{H}/diffusion_models/ltx-2.5-22b-distilled-transformer-bf16.safetensors",
     "--text-encoder-path",f"{H}/text_encoders/gemma4-12b-with-proj-ltx-2.5-bf16.safetensors","--video-vae-path",f"{H}/vae/ltx-2.5-video-vae-bf16.safetensors",
     "--audio-vae-path",f"{H}/vae/ltx-2.5-audio-vae-bf16.safetensors","--spatial-upsampler-path",f"{H}/latent_upscale_models/ltx-2.5-latent-spatial-upscaler-x2-bf16-1.0.safetensors",
     "--lora",f"{H}/ic/ltx-2.5-22b-ic-lora-layout-to-render-1.0.safetensors","1.0","--lora",os.environ.get("AZ_LORA_CLOSE" if ck=="02000" else "AZ_LORA_WIDE"),"1.0",
     "--video-conditioning",clay,"1.0","--stage-2-ic-lora","--prompt",p,"--width",str(w),"--height",str(h),"--num-frames",str(frames),"--frame-rate","24","--seed","42","--output-path",out]
    if img: cmd[cmd.index("--prompt"):cmd.index("--prompt")]=["--image",img,"-1","1.0"]
    r=subprocess.run(cmd,cwd=f"{W}/LTX-2",capture_output=True,text=True)
    if r.returncode or not os.path.exists(out): log("LTX_FAIL",out,r.stderr[-1200:]); return False
    return True
def nframes(f): return int(subprocess.run(["ffprobe","-v","error","-count_frames","-select_streams","v","-show_entries","stream=nb_read_frames","-of","csv=p=0",f],capture_output=True,text=True).stdout.strip())
JOBS=[(s["id"],a) for s in S for a in ("v","h")]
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
KP=("Turn this grey render into a realistic daylight photograph, keeping exactly the same man, face, head shape, pose, hands, hilt position, camera angle "
    "and framing. He is a bald man with light stubble in a charcoal sleeveless training shirt and black trousers. He holds a short double hilt, about 55 cm long, gunmetal and brushed silver with thin gold rings, gripped in his hands; nothing extends beyond it. "
    "The background becomes a sunny park with tall dark-green trees, blue sky and a pale gravel path. Natural colours, sharp focus.")
KP+=os.environ.get("KP_EXTRA","")  # e.g. fill instruction for frames whose grey padding bands survived
jobs=[{"src":f"{O}/kf_in/{sid}_{a}.png","dst":f"{O}/kf/{sid}_{a}.png","prompt":KP} for sid,a in JOBS if os.path.exists(f"{O}/kf_in/{sid}_{a}.png")]
json.dump(jobs,open(f"{O}/kf_jobs.json","w")); subprocess.run(["python3",f"{C}/kf_edit.py",f"{O}/kf_jobs.json"])
subprocess.run(["pkill","-f","[m]ain.py --listen"]); time.sleep(5)
# 4 final
for sid,a in JOBS:
    out=f"{O}/final/{sid}_{a}.mp4"; clay=f"{CO}/c{sid}_{a}.mp4"; kf=f"{O}/kf/{sid}_{a}.png"
    if os.path.exists(out) or not os.path.exists(kf): continue
    t=time.time(); ok=ltx(clay,out,nframes(clay),*dims[a],"02000" if sid in CLOSE else "02500",img=kf,p=prompt(sid)); log("FINAL",sid,a,ok,round(time.time()-t),"s")
log("MT_DONE")
