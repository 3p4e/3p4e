import subprocess
import os,sys; S=sys.argv[1]; F=os.path.dirname(os.path.abspath(__file__))+'/../../../brand/fonts'; B=0.41; W,H=1080,1920
shots=[("az5/ign/ign_lit.mp4",0.0,6),("az5/low/low_lit.mp4",0.0,4),("az3/spin_w_cut.mp4",0.0,8),("az5/stare_crop.mp4",0.0,6),("az5/low/low_pose.mp4",0.0,5)]
CARD=4
def run(a): subprocess.run(a,check=True)
ins=[];fc=[];t=0;cuts=[]
for i,(f,ss,nb) in enumerate(shots):
    t1=round((t+nb*B)*24)/24; d=t1-t; cuts.append((t,t1)); t=t1
    ins+=["-ss",str(ss),"-t",f"{d:.4f}","-i",f"{S}/{f}"]
    fc.append(f"[{i}:v]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},fps=24,setsar=1,trim=duration={d:.4f},setpts=PTS-STARTPTS[v{i}]")
body=t; cd=round(CARD*B*24)/24; total=body+cd
n=len(shots)
ins+=["-f","lavfi","-t",f"{cd:.4f}","-i",f"color=c=0x0b0b0d:s={W}x{H}:r=24"]
lines=[(f"{F}/Oswald-700.ttf","AI could.",96,"white",H//2-120,.05),(f"{F}/Oswald-400.ttf","BIG DOGMA · AI STUDIO | MK",44,"0xf2c14e",H//2+10,.2),(f"{F}/Oswald-400.ttf","Every frame generated with AI",30,"0x9a9a9a",H//2+80,.35)]
card=",".join(f"drawtext=fontfile={f}:text='{tx}':fontsize={s}:fontcolor={c}:x=(w-tw)/2:y={y}:alpha='min(1,max(0,(t-{a})/0.25))'" for f,tx,s,c,y,a in lines)
fc.append(f"[{n}:v]drawbox=x=(iw-200)/2:y={H//2-170}:w=200:h=6:color=0xf2c14e:t=fill,{card},fade=t=out:st={cd-0.35:.3f}:d=0.35[vc]")
fc.append("".join(f"[v{i}]" for i in range(n))+f"[vc]concat=n={n+1}:v=1:a=0[cat]")
FH=f"{F}/Oswald-700.ttf"; FR=f"{F}/Oswald-400.ttf"
cap=lambda tx,a,b:f"drawtext=fontfile={FH}:text='{tx}':fontsize=64:fontcolor=white:borderw=4:bordercolor=black@0.55:x=(w-tw)/2:y=210:enable='between(t,{a:.3f},{b:.3f})'"
fc.append("[cat]"+",".join([cap("AI could never…",0.25,cuts[0][1]),cap("AI could.",cuts[1][0],cuts[2][1]),
  f"drawtext=fontfile={FR}:text='AI-generated':fontsize=28:fontcolor=white@0.85:box=1:boxcolor=black@0.35:boxborderw=8:x=w-tw-40:y=90:enable='lt(t,{body:.3f})'"])+"[v]")
fc.append(f"[{n+1}:a]atrim=0.23:{0.23+total:.3f},asetpts=PTS-STARTPTS,afade=t=in:d=0.15,afade=t=out:st={total-1.2:.3f}:d=1.2,loudnorm=I=-14:TP=-1.5[a]")
ins+=["-i",f"{S}/china_auto/music/gloshine_show.wav"]
run(["ffmpeg","-v","error","-y",*ins,"-filter_complex",";".join(fc),"-map","[v]","-map","[a]","-c:v","libx264","-crf","19","-preset","medium","-pix_fmt","yuv420p","-c:a","aac","-b:a","160k","-ar","48000","-movflags","+faststart",f"{S}/reel/az_energy_staff_reel.mp4"])
print("cuts",[(round(a,2),round(b,2)) for a,b in cuts],"total",round(total,2))
