import os,re,shutil,glob
ST='/opt/stacks/bigdogma-site/site'; PI='/opt/stacks/ai-studio-pitch/site'; B='/opt/bd_work/removed_20261225/pages'
def spans(c,tag):
    st=[]; out=[]
    for m in re.finditer(r'<(/?)%s\b[^>]*>'%tag,c):
        if not m.group(1): st.append(m.start())
        elif st: out.append((st.pop(),m.end()))
    return out
def save(p,c):
    bk=B+p; os.makedirs(os.path.dirname(bk),exist_ok=True)
    if not os.path.exists(bk): shutil.copy2(p,bk)
    t=p+'.tmp_rm'; open(t,'w',errors='surrogateescape').write(c); shutil.copymode(p,t); os.replace(t,p)
p=ST+'/v3.html'; c=open(p,errors='surrogateescape').read()
i=c.find('<div class="howto">')
if i>=0:
    b=[b for a,b in spans(c,'div') if a==i][0]; save(p,c[:i]+c[b:]); print('v3 how-to block removed')
n=0
for p in glob.glob(PI+'/*/zh.html'):
    if not os.path.exists(B+p): continue
    c=open(p,errors='surrogateescape').read()
    if '<ul class="grid" id="fg"></ul>' in c:
        k=c.find('<ul class="grid" id="fg"></ul>')
        a,b=min((x for x in spans(c,'section') if x[0]<=k<x[1]),key=lambda x:x[1]-x[0])
        c=c[:a]+c[b:]; c=re.sub(r'<a href="#films"[^>]*>[^<]*</a>','',c); save(p,c); n+=1; print('zh',p[len(PI)+1:])
print('empty film sections removed',n)
