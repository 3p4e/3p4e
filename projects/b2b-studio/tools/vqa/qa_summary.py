import json, collections
R = json.load(open("/opt/bd_work/vqa/report.json"))
HIDDEN = set(open("/opt/bd_work/backup_qa_hide_20261206/ids.txt").read().split())
ADH = ("prompt", "contradict", "despite", "although", "specif", "violat", "inconsistent with", "where the prompt")
def worst(r):
    s = [d.get("sev_final") or 0 for d in r.get("defects") or []]
    return max(s) if s else 0
rows = []
for r in R:
    if r.get("grade") not in ("F", "D") and not r.get("trim"): continue
    w = worst(r); ds = sorted(r.get("defects") or [], key=lambda d: -(d.get("sev_final") or 0))
    top = ds[0] if ds else {}
    act = "removed" if r["id"] in HIDDEN else ("trim" if r.get("trim") else ("rerender" if r.get("grade") == "F" else "keep"))
    adh = w >= 3 and any(a in (top.get("what") or "").lower() for a in ADH)
    rows.append({"id": r["id"], "k": r["kind"], "g": r["grade"], "w": w, "n": len(ds), "t": top.get("type") or "", "d": (top.get("what") or "")[:110],
                 "s": top.get("t"), "site": bool(r.get("site")), "pages": len(r.get("pages") or []), "a": act, "adh": adh,
                 "trim": r.get("trim")})
grades = collections.Counter(r.get("grade") for r in R)
kinds = {k: dict(collections.Counter(r["grade"] for r in R if r["kind"] == k)) for k in ("studio", "pitch", "pitch_excerpt")}
types = collections.Counter(d.get("type") for r in R if r.get("grade") == "F" for d in r.get("defects") or [])
out = {"total": len(R), "grades": dict(grades), "kinds": kinds, "types": types.most_common(10), "rows": rows}
json.dump(out, open("/opt/bd_work/vqa/qa_summary.json", "w"), ensure_ascii=False, separators=(",", ":"))
print(len(rows), "rows", grades, collections.Counter(x["a"] for x in rows), sum(x["adh"] for x in rows), "adherence-only sev3")
