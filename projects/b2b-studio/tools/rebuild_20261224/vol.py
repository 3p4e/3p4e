import json,subprocess,os,concurrent.futures as cf
def one(m):
    p=f"new/{m}.mp4"; t=p+".v.mp4"
    subprocess.run(["ffmpeg","-y","-v","error","-i",p,"-map","0:v","-map","0:a","-c:v","copy","-af","volume=-1.5dB","-c:a","aac","-b:a","128k","-ar","48000","-movflags","+faststart",t],check=True); os.replace(t,p)
with cf.ThreadPoolExecutor(4) as ex: list(ex.map(one,json.load(open("ready.json"))))
