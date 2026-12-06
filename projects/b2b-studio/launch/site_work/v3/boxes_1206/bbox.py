import sys,subprocess
# exact bounding box of the title (pixels brighter than 40) in a 1280x546 frame
def bbox(path, ss=None):
    cmd=["ffmpeg","-loglevel","error"]+(["-ss",ss] if ss else [])+["-i",path,"-frames:v","1","-vf","scale=1280:546,format=gray","-f","rawvideo","-"]
    d=subprocess.run(cmd,capture_output=True).stdout; W,H=1280,546
    rows=[y for y in range(H) if max(d[y*W:(y+1)*W])>40]
    cols=[x for x in range(W) if max(d[x::W][:H])>40]
    return [cols[0],rows[0],cols[-1]+1,rows[-1]+1]
for p in sys.argv[1:]: print(p.split('/')[-1], bbox(p))
