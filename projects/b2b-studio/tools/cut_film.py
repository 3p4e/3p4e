#!/usr/bin/env python3
# cut slop ranges out of a film, dissolve the joins, append the approved outro. usage: cutbuild.py <src> <out> <outro> <W> <H> "a-b,c-d" 
import sys,subprocess
src,out,outro,W,H,rng=sys.argv[1:7]; W=int(W);H=int(H)
segs=[tuple(map(float,s.split("-"))) for s in rng.split(",")]
X=0.4; XO=0.6; OD=6.0
fc=[];vl=[];al=[]
for i,(a,b) in enumerate(segs):
    fc.append(f"[0:v]trim={a}:{b},setpts=PTS-STARTPTS,scale={W}:{H}:flags=lanczos,fps=24,format=yuv420p[v{i}]")
    fc.append(f"[0:a]atrim={a}:{b},asetpts=PTS-STARTPTS,aresample=48000[a{i}]")
cur_v,cur_a="v0","a0"; tl=segs[0][1]-segs[0][0]
for i in range(1,len(segs)):
    d=segs[i][1]-segs[i][0]
    fc.append(f"[{cur_v}][v{i}]xfade=transition=fade:duration={X}:offset={tl-X:.3f}[xv{i}]")
    fc.append(f"[{cur_a}][a{i}]acrossfade=d={X}[xa{i}]")
    cur_v,cur_a=f"xv{i}",f"xa{i}"; tl=tl-X+d
# outro video + music bed from the start of the film
fc.append(f"[1:v]scale={W}:{H},fps=24,format=yuv420p[ov]")
fc.append(f"[{cur_v}][ov]xfade=transition=fade:duration={XO}:offset={tl-XO:.3f}[vout]")
fc.append(f"[0:a]atrim=0:{OD+0.6},asetpts=PTS-STARTPTS,aresample=48000,afade=t=in:d=0.8,afade=t=out:st={OD-1.6:.2f}:d=1.6[bed]")
fc.append(f"[{cur_a}][bed]acrossfade=d={XO}[aout]")
total=tl-XO+OD
subprocess.run(["ffmpeg","-y","-loglevel","error","-i",src,"-i",outro,"-filter_complex",";".join(fc),"-map","[vout]","-map","[aout]","-t",f"{total:.3f}",
 "-c:v","libx264","-crf","18","-preset","fast","-pix_fmt","yuv420p","-c:a","aac","-b:a","160k","-ar","48000","-movflags","+faststart",out],check=True)
print("ok",out,round(total,2))
