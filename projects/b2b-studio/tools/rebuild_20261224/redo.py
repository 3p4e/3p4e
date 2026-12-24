import json,multiprocessing as mp,numpy as np
V=json.load(open("verdicts.json")); C=json.load(open("cut.json"))
ns={"__name__":"b"}; exec(open("build.py").read(),ns)
# cutting function only, with the reviewed segments (the review verdicts are not recomputed)
src=open("cut.py").read(); one_src=src[src.index("def one(m):",src.index("def segments(m):")):src.index('if __name__=="__main__":',src.index("def segments(m):"))]
cns={"json":json,"subprocess":__import__("subprocess"),"os":__import__("os"),"A":ns["A"],"segments":lambda m:[tuple(s) for s in C[m]["segs"]]}; exec(one_src,cns)
def one(m):
    if V[m]["v"]=="CUT": return cns["one"](m)
    return ns["one"](m)
if __name__=="__main__":
    todo=[m for m,v in V.items() if v["v"] in ("CLEAN","CUT")]; err=[]
    with mp.Pool(3) as P:
        for i,(m,r) in enumerate(P.imap_unordered(one,todo)):
            if "error" in r or r.get("short"): err.append((m,r))
            if i%25==24: print(i+1,len(todo),flush=True)
    print("redo done",len(todo),"errors",len(err),err[:2])
