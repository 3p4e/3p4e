import json,subprocess,os,multiprocessing as mp,numpy as np
A=json.load(open("auto.json")); av=json.load(open("av.json"))
def card_start(p,d):
    raw=subprocess.run(["ffmpeg","-v","error","-i",p,"-vf","fps=8,scale=96:54,format=gray","-f","rawvideo","-"],capture_output=True).stdout
    a=np.frombuffer(raw,np.uint8).reshape(-1,96*54).astype(int)
    def card(f):
        m=np.median(f); return m<25 and (np.abs(f-m)<=4).mean()>0.72
    i=len(a)-1; last=None; gap=0
    while i>=0:
        if card(a[i]): last=i; gap=0
        else:
            gap+=1
            if gap>5 or (last is None and gap>2): break
        i-=1
    return None if last is None else last/8
def one(m):
    try:
        r=A[m]; p=f"films/{m}.mp4"; d=r["dur"]; port=r["h"]>r["w"]
        W,H=r["w"]//2*2,r["h"]//2*2
        if min(W,H)<720: k=720/min(W,H); W,H=int(W*k)//2*2,int(H*k)//2*2
        cs=card_start(p,d); end=d if cs is None else max(0.5,cs-0.45)
        total=end-0.6+6.0
        outro="outro_9x16.mp4" if port else "outro_16x9.mp4"
        fc=(f"[0:v]trim=0:{end:.3f},setpts=PTS-STARTPTS,scale={W}:{H}:flags=lanczos,setsar=1,fps=24,format=yuv420p[b];"
            f"[1:v]scale={W}:{H}:force_original_aspect_ratio=decrease,pad={W}:{H}:(ow-iw)/2:(oh-ih)/2:color=0x0D0D0F,setsar=1,fps=24,format=yuv420p[o];"
            f"[b][o]xfade=transition=fade:duration=0.6:offset={end-0.6:.3f}[v];"
            f"[2:a]atrim=0:{total:.3f},loudnorm=I=-16:TP=-1.5:LRA=7,afade=t=in:d=0.6,afade=t=out:st={total-1.6:.3f}:d=1.6[a]")
        out=f"new/{m}.mp4"
        subprocess.run(["ffmpeg","-y","-v","error","-i",p,"-i",outro,"-stream_loop","-1","-i","bed.wav","-filter_complex",fc,"-map","[v]","-map","[a]","-t",f"{total:.3f}",
            "-c:v","libx264","-threads","2","-crf","21","-preset","fast","-pix_fmt","yuv420p","-c:a","aac","-b:a","128k","-ar","48000","-movflags","+faststart",out+".tmp.mp4"],check=True,capture_output=True)
        os.rename(out+".tmp.mp4",out)
        subprocess.run(["ffmpeg","-v","error","-y","-ss",f"{max(0,end-0.75):.3f}","-i",p,"-frames:v","1","-vf","scale=480:-1",f"pre/{m}.png"],capture_output=True)
        return m,{"src_dur":d,"card_start":cs,"body":round(end,2),"total":round(total,2),"port":port}
    except Exception as e:
        return m,{"error":str(getattr(e,"stderr",b"") or e)[-300:]}
if __name__=="__main__":
    os.makedirs("new",exist_ok=True); os.makedirs("pre",exist_ok=True)
    done=json.load(open("build.json")) if os.path.exists("build.json") else {}
    with mp.Pool(3) as P:
        for i,(m,r) in enumerate(P.imap_unordered(one,[m for m in av if m not in done])):
            done[m]=r; json.dump(done,open("build.json","w"))
            if i%20==19: print(i+1,flush=True)
    print("done",len(done),"errors",sum("error" in r for r in done.values()))
