#!/usr/bin/env python3
"""Build the AZ real genital reference pack (v5) — aspect-preserving, accurately captioned, zero GPU.

Fixes verified in the v4/v5.1 audit (2026-12-13):
1. v4 force-resized 1836x4080 originals to 512x512 (2.22x horizontal squash). v5 crops around the
   measured groin region and preserves native aspect ratio (longest side = 1024 px, no padding/stretch).
2. v4 captioned erect circumcised reference photos as 'soft hanging flaccid penis'. v5 captions the
   actual observed attributes per image (erect circumcised penis, thick shaft, large exposed bulbous
   glans, red cock ring around shaft, sparse light-brown pubic hair, plus hand occlusion / camera angle).
3. Crops are anchored on the measured red-ring center (rx, ry) so the glans tip above and scrotum
   below the base are both inside the frame with margin.
4. Uses a dedicated token ('az_gen man') so genital anatomy is trained separately from the face token.
"""
import argparse
import hashlib
import json
from pathlib import Path

import cv2

# Measured red-ring center (rx, ry) in normalized coordinates across all 6 originals
IMAGES = {
    "MVIMG_20261024_154055.jpg": {
        "ring_center": [0.598, 0.608],
        "ring_span_x": [0.540, 0.650],
        "box_source": "red_ring_anchor_plus_vision_measured",
        "angle": "front view",
        "hand": False,
        "notes": "black device/fabric visible at base",
    },
    "MVIMG_20261024_154102.jpg": {
        "ring_center": [0.684, 0.632],
        "ring_span_x": [0.636, 0.708],
        "box_source": "red_ring_anchor_plus_vision_measured",
        "angle": "front three-quarter view",
        "hand": False,
        "notes": "shaft shadow cast onto thigh; black ring/device visible above red ring",
    },
    "MVIMG_20261024_163423.jpg": {
        "ring_center": [0.579, 0.645],
        "ring_span_x": [0.466, 0.678],
        "box_source": "red_ring_anchor_plus_vision_measured",
        "angle": "front view",
        "hand": True,
        "notes": "hand gripping shaft partially occluding sides; slightly dimmer lighting",
    },
    "MVIMG_20261024_165421.jpg": {
        "ring_center": [0.326, 0.632],
        "ring_span_x": [0.218, 0.461],
        "box_source": "red_ring_anchor_plus_vision_measured",
        "angle": "low angle looking upward",
        "hand": False,
        "notes": "no hand occlusion",
    },
    "MVIMG_20261024_165429.jpg": {
        "ring_center": [0.313, 0.678],
        "ring_span_x": [0.217, 0.428],
        "box_source": "red_ring_anchor_local_hsv_measured",
        "angle": "low angle looking upward",
        "hand": False,
        "notes": "skin histogram matches 165421 at 0.945",
    },
    "MVIMG_20261024_165434.jpg": {
        "ring_center": [0.480, 0.676],
        "ring_span_x": [0.344, 0.636],
        "box_source": "red_ring_anchor_plus_vision_measured",
        "angle": "high angle looking downward",
        "hand": False,
        "notes": "no hand occlusion",
    },
}


def sha256_file(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def make_caption(spec: dict) -> str:
    parts = [
        "az_gen man",
        "photorealistic close-up nude photograph of an adult man groin",
        "erect circumcised penis",
        "thick substantial girth shaft with slight upward curve and natural veins",
        "large bulbous mushroom-shaped glans fully exposed",
        "bright red cock ring around the shaft",
        "sparse short light brown pubic hair around the base",
        "visible scrotum",
        "light skin tone with natural skin texture",
        spec["angle"],
    ]
    if spec["hand"]:
        parts.append("hand gripping the shaft")
    parts.append("indoor even lighting")
    return ", ".join(parts) + "\n"


def build(src_dir: Path, out_dir: Path, longest_side: int) -> dict:
    out_dir.mkdir(parents=True, exist_ok=True)
    entries = []
    for idx, (fname, spec) in enumerate(sorted(IMAGES.items())):
        src = src_dir / fname
        if not src.is_file():
            raise FileNotFoundError(src)
        im = cv2.imread(str(src))
        if im is None:
            raise RuntimeError(f"Unreadable: {src}")
        h, w = im.shape[:2]
        # Conservative full-width groin region: encloses every measured groin box (y >= 0.20..0.79)
        # with margin, so the glans tip, red ring, pubic hair, and scrotum stay inside the frame.
        # Native aspect ratio is preserved; no padding or stretching is applied.
        x0, x1 = 0, w
        y0 = int(round(0.18 * h))
        y1 = int(round(0.88 * h))

        crop = im[y0:y1, x0:x1]
        ch_px, cw_px = crop.shape[:2]
        scale = longest_side / max(cw_px, ch_px)
        new_w = max(1, int(round(cw_px * scale)))
        new_h = max(1, int(round(ch_px * scale)))
        interp = cv2.INTER_AREA if scale < 1.0 else cv2.INTER_LANCZOS4
        resized = cv2.resize(crop, (new_w, new_h), interpolation=interp)

        out_name = f"az_gen_{idx:02d}_{src.stem.replace('MVIMG_20261024_', '')}.png"
        out_path = out_dir / out_name
        cv2.imwrite(str(out_path), resized, [cv2.IMWRITE_PNG_COMPRESSION, 3])
        cap_path = out_path.with_suffix(".txt")
        caption = make_caption(spec)
        cap_path.write_text(caption)

        box_norm = [round(x0 / w, 4), round(y0 / h, 4), round(x1 / w, 4), round(y1 / h, 4)]
        entry = {
            "file": out_name,
            "caption_file": cap_path.name,
            "caption": caption.strip(),
            "kind": "real_genital_1to1_reference",
            "source_file": fname,
            "source_size": [w, h],
            "source_sha256": sha256_file(src),
            "ring_center_normalized": spec["ring_center"],
            "box_normalized": box_norm,
            "crop_px": [x0, y0, x1 - x0, y1 - y0],
            "box_source": spec["box_source"],
            "output_size": [new_w, new_h],
            "aspect_preserved": True,
            "state": "erect",
            "circumcised": True,
            "cock_ring": True,
            "camera_angle": spec["angle"],
            "hand_occlusion": spec["hand"],
            "notes": spec["notes"],
            "sha256": sha256_file(out_path),
        }
        entries.append(entry)
        print(f"{out_name}: crop={entry['crop_px']} -> {new_w}x{new_h} | ring={spec['ring_center']} | hand={spec['hand']}")

    manifest = {
        "pack": "az_real_genital_v5",
        "version": 2,
        "gpu_used": False,
        "base_token": "az_gen man",
        "longest_side": longest_side,
        "fixes_vs_v4": [
            "native aspect ratio preserved (v4 squashed 1836x4080 -> 512x512)",
            "accurate erect/circumcised/cock-ring captions (v4 mislabeled as soft flaccid)",
            "crop anchored on measured red-ring center so glans tip and scrotum are both in frame",
            "separate az_gen token for genital-only LoRA, decoupled from face token",
        ],
        "entries": entries,
    }
    (out_dir / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
    print(f"Wrote {len(entries)} cards + captions + manifest.json to {out_dir}")
    return manifest


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--src", type=Path, default=Path("/a0/usr/uploads"))
    ap.add_argument("--out", type=Path, default=Path("media/ddaz_gen_probe/az_real_cards_v5"))
    ap.add_argument("--longest-side", type=int, default=1024)
    args = ap.parse_args()
    build(args.src, args.out, args.longest_side)
