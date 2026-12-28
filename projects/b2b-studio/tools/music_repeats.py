# Reports which films on the studio site share a soundtrack. usage: run in an empty folder holding catalog.json (the site's v5/data/catalog.json). Needs ffmpeg, numpy.
import json,subprocess,numpy as np,concurrent.futures as cf,hashlib
d=json.load(open('catalog.json'));F=d['films'];SR=8000
def get(f):
    u='https://bigdogma.tech'+f['s'] if f['s'].startswith('/') else f['s']
    raw=subprocess.run(['ffmpeg','-v','error','-t','22','-i',u,'-vn','-ac','1','-ar',str(SR),'-f','s16le','-'],capture_output=True,timeout=200).stdout
    return f['id'],np.frombuffer(raw,np.int16).astype(np.float32)
with cf.ThreadPoolExecutor(12) as ex: A=dict(ex.map(get,F))
def feat(x):
    n=1024;h=512
    if len(x)<SR*5: return None
    S=np.array([np.abs(np.fft.rfft(x[i:i+n]*np.hanning(n))) for i in range(0,len(x)-n,h)])
    B=np.log1p(np.array([b.sum(1) for b in np.array_split(S,32,axis=1)]).T)
    return B-B.mean(0)
Fe={k:feat(v) for k,v in A.items()}
def sim(a,b):
    best=0
    for lag in range(-80,81,2):
        x=a[max(lag,0):];y=b[max(-lag,0):];m=min(len(x),len(y),230)
        if m<90: continue
        p=x[:m]-x[:m].mean(0);q=y[:m]-y[:m].mean(0)
        best=max(best,float((p*q).sum()/np.sqrt((p*p).sum()*(q*q).sum()+1e-9)))
    return best
ids=[k for k,v in Fe.items() if v is not None]
par={k:k for k in ids}
def find(k):
    while par[k]!=k: k=par[k]
    return k
for i,a in enumerate(ids):
    for b in ids[i+1:]:
        if sim(Fe[a],Fe[b])>0.85: par[find(a)]=find(b)
G={}
for k in ids: G.setdefault(find(k),[]).append(k)
G=sorted(G.values(),key=len,reverse=True)
json.dump(G,open('groups.json','w'))
print('films',len(F),'with audio analysed',len(ids),'distinct tracks',len(G))
print('group sizes',[len(g) for g in G if len(g)>1])
for n,g in enumerate(G[:8]): 
    if len(g)>1: print(n+1,len(g),g[:6])
