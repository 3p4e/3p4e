#!/usr/bin/env python3
"""Owner 2026-12-25 "Remove all flagged films": take them off studio + pitch pages. Files are moved, pages backed up. usage: remove.py [--dry]"""
import os,re,json,sys,shutil,collections
DRY="--dry" in sys.argv; ST='/opt/stacks/bigdogma-site/site'; PI='/opt/stacks/ai-studio-pitch/site'; B='/opt/bd_work/removed_20261225'
rm=set(json.load(open('/opt/bd_work/rm_list.json')))
def target(page,u):
    u=u.split('?')[0].split('#')[0]
    for h,root in (('https://bigdogma.tech/',ST),('https://pitch.bigdogma.tech/',PI)):
        if u.startswith(h): return root+u[len(h)-1:]
    if '://' in u: return None
    root=ST if page.startswith(ST) else PI
    return os.path.normpath(root+u if u.startswith('/') else os.path.join(os.path.dirname(page),u))
REF=re.compile(r'''["'(]([^"'()\s<>]+\.mp4[^"'()\s<>]*)''')
def spans(c,tag):
    st=[]; out=[]
    for m in re.finditer(r'<(/?)%s\b[^>]*>'%tag,c):
        if not m.group(1): st.append(m.start())
        elif st: out.append((st.pop(),m.end()))
    return out
stats=collections.Counter(); left=[]; empties=[]; emptyhero=[]
for root in (ST,PI):
    for r,_,fs in os.walk(root):
        for f in fs:
            if not f.endswith(('.html','.json','.js')): continue
            p=os.path.join(r,f); c=o=open(p,errors='surrogateescape').read()
            if p==ST+'/films/added.json':
                ids={os.path.basename(x)[:-4] for x in rm if x.startswith(ST)}
                d=json.loads(c); n=len(d)
                for k in ids: d.pop(k,None)
                if len(d)!=n: c=json.dumps(d,separators=(',',':')); stats['added.json ids']+=n-len(d)
            else:
                sc=spans(c,'script')
                # 1) strings inside scripts (hero film lists)
                cuts=[]
                for a,b in sc:
                    for m in re.finditer(r'''(["'])([^"'\s<>]+\.mp4[^"'\s<>]*)\1''',c[a:b]):
                        if target(p,m.group(2)) in rm:
                            s,e=a+m.start(),a+m.end()
                            t=re.match(r'\s*,\s*',c[e:])
                            if t: e+=t.end()
                            cuts.append((s,e)); stats['script list entry']+=1
                for s,e in sorted(cuts,reverse=True): c=c[:s]+c[e:]
                if cuts: c=re.sub(r'''(["']),\s*\]''',r'\1]',c)
                if cuts and re.search(r'intro\s*:\s*\[\s*\]',c): emptyhero.append(p)
                # 2) page elements
                while True:
                    hit=None
                    for m in REF.finditer(c):
                        if target(p,m.group(1)) not in rm: continue
                        for tag in ('li','figure','video'):
                            cont=[(a,b) for a,b in spans(c,tag) if a<=m.start()<b]
                            if cont: hit=(min(cont,key=lambda x:x[1]-x[0]),tag); break
                        if hit: break
                    if not hit: break
                    (a,b),tag=hit; c=c[:a]+c[b:]; stats[tag+' removed']+=1
                left+=[(p,m.group(1)) for m in REF.finditer(c) if target(p,m.group(1)) in rm]
            if c!=o:
                stats['pages edited']+=1
                e=len(re.findall(r'<(ul|ol)\b[^>]*>\s*(?:<!--[^>]*-->\s*)*</\1>',c))-len(re.findall(r'<(ul|ol)\b[^>]*>\s*(?:<!--[^>]*-->\s*)*</\1>',o))
                if e>0: empties.append((p,e))
                if not DRY:
                    bk=B+'/pages'+p; os.makedirs(os.path.dirname(bk),exist_ok=True)
                    if not os.path.exists(bk): shutil.copy2(p,bk)
                    t=p+'.tmp_rm'; open(t,'w',errors='surrogateescape').write(c); shutil.copymode(p,t); os.replace(t,p)
for x in sorted(rm):
    if os.path.exists(x):
        stats['files moved']+=1
        if not DRY:
            d=B+'/files'+x; os.makedirs(os.path.dirname(d),exist_ok=True); os.rename(x,d)
rel=lambda p:p.replace(PI,'PITCH/…').replace(ST,'STUDIO')
print(dict(stats)); print('refs left',len(left),[(os.path.basename(a),b) for a,b in left[:8]])
print('emptied lists',len(empties),sorted({os.path.basename(a) for a,_ in empties})); print('emptied hero lists',len(emptyhero))
print('DRY' if DRY else 'DONE')
