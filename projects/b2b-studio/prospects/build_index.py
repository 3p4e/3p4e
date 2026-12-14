#!/usr/bin/env python3
"""Build INDEX.md and index.json from the YAML headers of every prospect dossier.

    python3 build_index.py          # writes INDEX.md + index.json next to this script
    python3 build_index.py --check  # validation only, exit 1 on problems

Keyframe/video agents read index.json (sorted: priority, then fit_score desc) and update film_status in the dossier headers.
"""
import json, re, sys, pathlib, yaml

ROOT = pathlib.Path(__file__).resolve().parent
REQUIRED = ["id", "company", "country", "sector", "growth_tier", "fit_score", "priority", "website",
            "recommended_package", "already_pitched_check", "film_status"]
TIERS, PRIOS = {"A", "B", "C"}, {"P1", "P2", "P3", "HOLD"}  # HOLD = disqualified pending re-verification (sorts last)
STATUSES = ["research_done", "brief_approved", "kf_in_progress", "kf_approved", "video_in_progress", "film_qc", "pitch_sent"]
# Optional learning/science metadata: absent fields keep every legacy dossier valid. When an offer
# is declared, controlled values and downstream review gates prevent silent clearance by omission.
LEARNING_OFFERS = {"not_applicable", "curriculum_explainer", "childrens_story", "mechanical_simulation",
                   "scientific_process", "chemistry_visualisation", "biological_interaction", "anatomy_visualisation",
                   "teacher_training", "institutional_recruitment"}
LEARNING_VALUES = {
    "learner_age_band": {"not_applicable", "early_childhood", "primary", "lower_secondary", "upper_secondary",
                         "higher_education", "adult", "all_ages"},
    "story_rights_status": {"not_applicable", "not_required", "unknown", "pending", "cleared", "blocked"},
    "scientific_review_status": {"not_applicable", "not_required", "required_unassigned", "reviewer_assigned",
                                 "in_review", "approved_with_scope", "changes_required", "rejected"},
    "safeguarding_status": {"not_applicable", "not_required", "required_unassessed", "in_review",
                            "cleared_with_controls", "blocked"},
    "accessibility_status": {"not_applicable", "required_unassessed", "in_review", "cleared_with_controls"},
    "localisation_status": {"not_applicable", "not_required", "required_unassessed", "in_review", "cleared"},
}
LEARNING_REQUIRED = ["subject_domain", "learner_age_band", "learning_objective", "story_rights_status",
                     "scientific_review_status", "safeguarding_status", "accessibility_status", "localisation_status"]
# personal-data guard: e-mail addresses (other than generic role boxes) and phone-like numbers must not be in the repo
EMAIL = re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+")
GENERIC = re.compile(r"^(info|office|contact|hello|sales|marketing|press|media|pr|support|kontakt|inf\.unit)@", re.I)
PHONE = re.compile(r"(?<!\d)\+\d[\d ()\-]{7,}\d")


def load(path):
    text = path.read_text(encoding="utf-8")
    m = re.match(r"^---\n(.*?)\n---\n", text, re.S)
    if not m:
        return None, text, ["no YAML header"]
    try:
        meta = yaml.safe_load(m.group(1)) or {}
    except yaml.YAMLError as e:
        return None, text, [f"bad YAML: {e}"]
    return meta, text, []


def check(meta, text, path):
    errs = [f"missing {k}" for k in REQUIRED if meta.get(k) in (None, "", [])]
    if str(meta.get("growth_tier")) not in TIERS: errs.append(f"growth_tier={meta.get('growth_tier')!r}")
    if str(meta.get("priority")) not in PRIOS: errs.append(f"priority={meta.get('priority')!r}")
    if meta.get("film_status") not in STATUSES: errs.append(f"film_status={meta.get('film_status')!r}")
    if path.parent.name != meta.get("sector"): errs.append(f"folder {path.parent.name} != sector {meta.get('sector')}")
    learning = meta.get("learning_offer", "not_applicable")
    if learning not in LEARNING_OFFERS:
        errs.append(f"learning_offer={learning!r}")
    for key, values in LEARNING_VALUES.items():
        value = meta.get(key)
        if value not in (None, "") and value not in values:
            errs.append(f"{key}={value!r}")
    if learning != "not_applicable" and learning in LEARNING_OFFERS:
        errs += [f"missing learning/science {k}" for k in LEARNING_REQUIRED if meta.get(k) in (None, "", [])]
        downstream = meta.get("film_status") in STATUSES[1:]
        if downstream and meta.get("story_rights_status") not in ("cleared", "not_required"):
            errs.append("learning/science brief approval requires cleared/not_required story rights")
        if downstream and meta.get("scientific_review_status") not in ("approved_with_scope", "not_required"):
            errs.append("learning/science brief approval requires approved_with_scope/not_required scientific review")
        if downstream and meta.get("safeguarding_status") not in ("cleared_with_controls", "not_required"):
            errs.append("learning/science brief approval requires cleared_with_controls/not_required safeguarding")
        if meta.get("film_status") in ("film_qc", "pitch_sent"):
            if meta.get("accessibility_status") != "cleared_with_controls":
                errs.append("learning/science final QC requires cleared_with_controls accessibility")
            if meta.get("localisation_status") not in ("cleared", "not_required"):
                errs.append("learning/science final QC requires cleared/not_required localisation")
    for e in EMAIL.findall(text):
        if not GENERIC.match(e) and not e.endswith((".png", ".jpg", ".webp")): errs.append(f"personal e-mail? {e}")
    for p in PHONE.findall(text): errs.append(f"phone number? {p}")
    if "## 7. FILM BRIEF" not in text: errs.append("no film brief section")
    return errs


def main():
    rows, problems = [], {}
    for path in sorted(ROOT.glob("*/*.md")):
        if path.name.startswith("_") or path.parent.name.startswith("_"):
            continue
        meta, text, errs = load(path)
        if meta is not None:
            errs += check(meta, text, path)
            rows.append(dict(meta, path=str(path.relative_to(ROOT))))
        if errs:
            problems[str(path.relative_to(ROOT))] = errs
    rows.sort(key=lambda r: ("Z" if str(r.get("priority")) == "HOLD" else str(r.get("priority", "P9")), -int(r.get("fit_score") or 0), str(r.get("id"))))
    ids = [r.get("id") for r in rows]
    for d in {i for i in ids if ids.count(i) > 1}:
        problems.setdefault("(duplicates)", []).append(f"id {d} used twice")
    for p, e in problems.items():
        print(f"WARN {p}: {'; '.join(e)}", file=sys.stderr)
    if "--check" in sys.argv:
        sys.exit(1 if problems else 0)

    json.dump({"generated_from": "prospects/*/*.md YAML headers", "count": len(rows), "prospects": rows},
              open(ROOT / "index.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1, default=str)
    out = ["# Prospect index (generated by build_index.py, do not edit by hand)", "",
           f"{len(rows)} dossiers. Order: priority, then fit score. Keyframe/video agents: take them top-down (README §6).", "",
           "| # | Priority | Fit | Tier | Company | Country | Sector | Package | Film status | Dossier |",
           "|---|---|---|---|---|---|---|---|---|---|"]
    for i, r in enumerate(rows, 1):
        out.append(f"| {i} | {r.get('priority')} | {r.get('fit_score')} | {r.get('growth_tier')} | {r.get('company')} | "
                   f"{r.get('country')} | {r.get('sector')} | {r.get('recommended_package')} | {r.get('film_status')} | "
                   f"[{r.get('id')}]({r['path']}) |")
    by = {}
    for r in rows: by.setdefault(r.get("sector"), []).append(r)
    out += ["", "## By sector", ""] + [f"- **{s}**: {len(v)} ({', '.join(x['company'] for x in v)})" for s, v in sorted(by.items())]
    tiers = {t: sum(1 for r in rows if str(r.get('growth_tier')) == t) for t in "ABC"}
    out += ["", f"Tiers: A {tiers['A']} · B {tiers['B']} · C {tiers['C']}", ""]
    (ROOT / "INDEX.md").write_text("\n".join(out), encoding="utf-8")
    print(f"{len(rows)} dossiers indexed, {len(problems)} with warnings")


if __name__ == "__main__":
    main()
