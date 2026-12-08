#!/usr/bin/env python3
"""Batch-analyze style reference images via NVIDIA NIM nemotron-vl.

Reads  /a0/usr/uploads/sty_*.webp
Writes /a0/usr/projects/vast/storybook_ocr/specs/STYLE_ANALYSIS_NIM.json
       /a0/usr/projects/vast/storybook_ocr/specs/STYLE_ANALYSIS_NIM.md

Reasoning model: max_tokens must be high (2048) so reasoning completes AND
content returns. Responses may wrap JSON in prose; we extract the first
balanced {...} block.
"""
import base64
import json
import os
import re
import sys
import time
import urllib.request

KEY = os.environ.get("NVIDIA_API_KEY", "")
MODEL = "nvidia/nemotron-3.5-super-vl-120b-a12b"
UPLOAD = "/a0/usr/uploads"
OUT_DIR = "/a0/usr/projects/vast/storybook_ocr/specs"

PROMPT = (
    "Analyze this illustration/animation-style image of a prince riding an eagle at sunset.\n\n"
    "Return a JSON object with EXACTLY these fields:\n"
    '- "style_name": the art/animation style in 2-4 words\n'
    '- "technique": rendering/illustration technique (1 sentence)\n'
    '- "palette": dominant colors (comma list, max 5)\n'
    '- "texture": surface quality (1 sentence)\n'
    '- "mood": emotional tone (1 sentence)\n'
    '- "child_warmth": 1-5 (safe/inviting for a 4-6 year old)\n'
    '- "high_end_finish": 1-5 (premium vs cheap/generic)\n'
    '- "ltx_animation_potential": 1-5 (will clean forms hold in AI video motion?)\n'
    '- "identity_readability": 1-5 (are faces/characters clear enough?)\n'
    '- "overall": 1-5 (weighted judgment)\n'
    '- "verdict": one sentence - keep/reject for a 40-film children storybook corpus\n\n'
    "Return ONLY the JSON object, no markdown fences, no prose."
)


def extract_json(text: str) -> dict:
    """Pull the first balanced {...} block out of model output."""
    if not text:
        raise ValueError("empty content")
    start = text.find("{")
    if start < 0:
        raise ValueError("no opening brace")
    depth = 0
    for i in range(start, len(text)):
        ch = text[i]
        if ch == "{":
            depth += 1
        elif ch == "}":
            depth -= 1
            if depth == 0:
                return json.loads(text[start : i + 1])
    raise ValueError("unbalanced braces")


def analyze(path: str) -> dict:
    data = open(path, "rb").read()
    b64 = base64.b64encode(data).decode()
    body = json.dumps(
        {
            "model": MODEL,
            "messages": [
                {
                    "role": "user",
                    "content": [
                        {"type": "text", "text": PROMPT},
                        {
                            "type": "image_url",
                            "image_url": {"url": f"data:image/webp;base64,{b64}"},
                        },
                    ],
                }
            ],
            "max_tokens": 2048,
            "temperature": 0.2,
        }
    ).encode()
    req = urllib.request.Request(
        "https://integrate.api.nvidia.com/v1/chat/completions",
        data=body,
        headers={"Authorization": f"Bearer {KEY}", "Content-Type": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=180) as r:
        out = json.load(r)
    content = out["choices"][0]["message"].get("content") or ""
    parsed = extract_json(content)
    usage = out.get("usage", {})
    parsed["_tokens"] = usage.get("total_tokens", 0)
    return parsed


def main() -> None:
    if not KEY:
        sys.exit("NVIDIA_API_KEY env var not set")
    imgs = sorted(
        f for f in os.listdir(UPLOAD) if f.startswith("sty_") and f.endswith(".webp")
    )
    print(f"found {len(imgs)} style images", flush=True)
    results = []
    for i, fn in enumerate(imgs, 1):
        path = os.path.join(UPLOAD, fn)
        for attempt in (1, 2, 3):
            try:
                rec = analyze(path)
                rec["file"] = fn
                results.append(rec)
                print(
                    f"[{i}/{len(imgs)}] OK {fn[:52]:52s} "
                    f"overall={rec.get('overall')} {rec.get('style_name','')}",
                    flush=True,
                )
                break
            except Exception as e:
                print(f"[{i}/{len(imgs)}] attempt {attempt} ERR {fn[:40]}: {e}", flush=True)
                if attempt == 3:
                    results.append({"file": fn, "error": str(e)})
                else:
                    time.sleep(4 * attempt)
        time.sleep(0.5)

    os.makedirs(OUT_DIR, exist_ok=True)
    json_path = os.path.join(OUT_DIR, "STYLE_ANALYSIS_NIM.json")
    with open(json_path, "w") as f:
        json.dump(results, f, indent=2, ensure_ascii=False)

    scored = [r for r in results if "overall" in r]
    scored.sort(key=lambda r: r.get("overall", 0), reverse=True)
    md_path = os.path.join(OUT_DIR, "STYLE_ANALYSIS_NIM.md")
    with open(md_path, "w") as f:
        f.write("# Style analysis - NIM nemotron-vl - all uploaded style images\n\n")
        f.write("| rank | file | style | overall | child | finish | ltx | identity | verdict |\n")
        f.write("| --- | --- | --- | --- | --- | --- | --- | --- | --- |\n")
        for rank, r in enumerate(scored, 1):
            f.write(
                f"| {rank} | {r['file']} | {r.get('style_name','')} | "
                f"{r.get('overall')} | {r.get('child_warmth')} | {r.get('high_end_finish')} | "
                f"{r.get('ltx_animation_potential')} | {r.get('identity_readability')} | "
                f"{r.get('verdict','')[:80]} |\n"
            )
        errs = [r for r in results if "error" in r]
        if errs:
            f.write("\n## errors\n")
            for e in errs:
                f.write(f"- {e['file']}: {e['error']}\n")
    total_tokens = sum(r.get("_tokens", 0) for r in results)
    print(f"DONE analyzed={len(scored)} errors={len(results)-len(scored)} tokens={total_tokens}", flush=True)
    print(f"wrote {json_path}", flush=True)
    print(f"wrote {md_path}", flush=True)


if __name__ == "__main__":
    main()
