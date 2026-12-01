#!/usr/bin/env python3
"""Draft 6 light pass (owner 1 Dec, after draft 5 failed on blades): draw the energy blades ourselves, from the hilt held in the
RENDER, instead of moving blades detected in the reference onto the render (they never lined up with AZ's hands).
  blade_draw.py <ref.mp4> <render.mp4> <out.mp4> [--map crop_map.json] [--debug dbg.jpg]
- When: the reference says when the staff is lit (any blade detected near that frame); once lit it stays lit unless the reference
  shows no blade for 15+ frames. Short flickers are bridged.
- Where: the hilt is found in the render around the wrists (ViTPose): the dark straight segment (Hough) closest to the wrists; else
  the wrist-to-wrist line (two-handed grip); else perpendicular to the forearm. Angle smoothed over time (double-angle, the staff is
  symmetric), centre smoothed; a lost hilt is held for 6 frames, then the blades go dark.
- Look: two red blades out of both hilt ends (double staff), length ~1.1x the torso, white core + red glow (light_pass.render), and a
  short trail from the two previous frames' blades so fast swings read as motion, always attached to the hands."""
import sys, json, subprocess
import cv2, numpy as np, torch
from PIL import Image
sys.path.insert(0, "/workspace/clay"); sys.path.insert(0, "/workspace")
import head_kp
from light_pass_v4 import blade_mask, render, frames

@torch.no_grad()
def keypoints(F, every=2):
    dp, dm, pp, pm = head_kp._load(); out = []
    for n, f in enumerate(F):
        if n % every: out.append(None); continue
        im = Image.fromarray(f[:, :, ::-1].copy()); W, H = im.size
        r = dp.post_process_object_detection(dm(**dp(images=im, return_tensors="pt").to("cuda")), target_sizes=torch.tensor([(H, W)]), threshold=0.4)[0]
        boxes = [b.tolist() for b, l in zip(r["boxes"], r["labels"]) if int(l) == 0]
        if not boxes: out.append(None); continue
        b = max(boxes, key=lambda b: (b[2] - b[0]) * (b[3] - b[1])); bb = [[b[0], b[1], b[2] - b[0], b[3] - b[1]]]
        kp = pp.post_process_pose_estimation(pm(**pp(im, boxes=[bb], return_tensors="pt").to("cuda")), boxes=[bb])[0][0]
        out.append((kp["keypoints"].cpu().numpy(), kp["scores"].cpu().numpy(), b))
    for i in range(len(out)):                                   # odd frames: nearest sampled frame
        if out[i] is None and i % every:
            out[i] = out[i - i % every]
    return out

def lit_timeline(R, n_out, cut):
    pres = []
    for r in R:
        m, rods = blade_mask(r); pres.append(bool(rods) or int(m.sum()) > 40)
    if cut: pres = [pres[cut]] * cut + pres[cut:]
    pres = (pres + [pres[-1]] * n_out)[:n_out]
    on = [any(pres[max(0, i - 3):i + 4]) for i in range(n_out)]
    first = next((i for i, v in enumerate(on) if v), None)
    if first is None: return [False] * n_out
    lit = [False] * n_out; gap = 0
    for i in range(first, n_out):
        gap = 0 if on[i] else gap + 1
        lit[i] = gap < 15
    # a blade that switches off then on within 15 frames stays on (handled above); drop a final off-run shorter than 4
    return lit

def find_hilt(f, P, S, H):
    """centre (x, y), unit axis, half-length of the hilt in frame f, or None"""
    wr = [P[i] for i in (9, 10) if S[i] > 0.3]
    if not wr: return None
    c = np.mean(wr, 0); rad = 0.10 * H
    x0, y0 = int(max(0, c[0] - 2 * rad)), int(max(0, c[1] - 2 * rad)); x1, y1 = int(min(f.shape[1], c[0] + 2 * rad)), int(min(f.shape[0], c[1] + 2 * rad))
    sub = f[y0:y1, x0:x1]
    best = None
    if sub.size:
        g = cv2.cvtColor(sub, cv2.COLOR_BGR2GRAY); e = cv2.Canny(g, 50, 140)
        ls = cv2.HoughLinesP(e, 1, np.pi / 180, 16, minLineLength=max(10, int(0.05 * H)), maxLineGap=6)
        if ls is not None:
            for x_1, y_1, x_2, y_2 in np.asarray(ls).reshape(-1, 4):
                p, q = np.array([x_1 + x0, y_1 + y0], float), np.array([x_2 + x0, y_2 + y0], float)
                d = q - p; L = np.hypot(*d)
                if L < 1: continue
                u = d / L; mid = (p + q) / 2
                # distance from each wrist to the segment's line: the hilt runs through the hands
                dist = min(abs(np.cross(u, w - p)) for w in wr)
                if dist > 0.05 * H or np.hypot(*(mid - c)) > 1.6 * rad: continue
                # dark object: sample along a line offset to both sides, take the darker side
                pts = [p + u * t for t in np.linspace(0, L, 12)]
                dark = min(np.mean([g[int(np.clip(z[1] + o * u[0] - y0, 0, g.shape[0] - 1)), int(np.clip(z[0] - o * u[1] - x0, 0, g.shape[1] - 1))] for z in pts])
                           for o in (-3, 3))
                if dark > 95: continue
                sc = L - 3 * dist - 0.3 * dark
                if best is None or sc > best[0]: best = (sc, mid, u, L / 2)
    if best is not None:
        _, mid, u, hl = best
        return mid, u, float(np.clip(hl, 0.04 * H, 0.09 * H))
    if len(wr) == 2 and np.hypot(*(wr[0] - wr[1])) < 0.22 * H and np.hypot(*(wr[0] - wr[1])) > 0.02 * H:
        u = (wr[1] - wr[0]) / np.hypot(*(wr[1] - wr[0])); return c, u, 0.06 * H
    for w_i, e_i in ((9, 7), (10, 8)):                         # one hand: hilt across the fist, perpendicular to the forearm
        if S[w_i] > 0.3 and S[e_i] > 0.3:
            fa = P[w_i] - P[e_i]; n = np.hypot(*fa)
            if n > 1: return P[w_i] + fa / n * 0.02 * H, np.array([-fa[1], fa[0]]) / n, 0.06 * H
    return None

def torso(P, S, H):
    t = [np.hypot(*(P[a] - P[b])) for a, b in ((5, 11), (6, 12)) if S[a] > 0.3 and S[b] > 0.3]
    return float(np.clip(np.mean(t) if t else 0.3 * H, 0.15 * H, 0.6 * H))

def main():
    ref, ren, out = sys.argv[1:4]; dbg = sys.argv[sys.argv.index("--debug") + 1] if "--debug" in sys.argv else None
    mp = json.load(open(sys.argv[sys.argv.index("--map") + 1])) if "--map" in sys.argv else {}
    R, _ = frames(ref); A, fps = frames(ren); H, W = A[0].shape[:2]
    lit = lit_timeline(R, len(A), mp.get("cut"))
    K = keypoints(A)
    raw = []
    for i, a in enumerate(A):
        if not lit[i] or K[i] is None: raw.append(None); continue
        P, S, _ = K[i]; h = find_hilt(a, P, S, H)
        raw.append(None if h is None else (h[0], h[1], h[2], 1.1 * torso(P, S, H)))
    def ang(u): return np.degrees(np.arctan2(u[1], u[0])) % 180
    def dang(a, b): d = abs(a - b) % 180; return min(d, 180 - d)
    ref_a = None; pend = 0
    for i, r in enumerate(raw):
        if r is None: continue
        a_ = ang(r[1])
        if ref_a is None or dang(a_, ref_a) <= 35: ref_a = a_; pend = 0; continue
        nxt = [raw[k] for k in (i + 1, i + 2) if k < len(raw) and raw[k] is not None]
        if len(nxt) == 2 and all(dang(ang(q[1]), a_) <= 20 for q in nxt): ref_a = a_; continue   # a real turn: it persists
        raw[i] = None                                                                            # a one-off flip: drop it
    # smooth: centre (median of 3), angle as a double-angle vector (median of 5), hold a lost hilt for 6 frames
    hold = []; last = None; age = 99
    for i, r in enumerate(raw):
        if r is not None: last, age = r, 0
        else: age += 1
        hold.append(last if (last is not None and age <= 6 and lit[i]) else None)
    sm = []
    for i, r in enumerate(hold):
        if r is None: sm.append(None); continue
        nb = [hold[k] for k in range(max(0, i - 3), min(len(hold), i + 4)) if hold[k] is not None]
        c = np.median([q[0] for q in nb[max(0, len(nb) // 2 - 1):len(nb) // 2 + 2]], axis=0)
        v = np.median([[np.cos(2 * np.arctan2(q[1][1], q[1][0])), np.sin(2 * np.arctan2(q[1][1], q[1][0]))] for q in nb], axis=0)
        th = 0.5 * np.arctan2(v[1], v[0]); u = np.array([np.cos(th), np.sin(th)])
        sm.append((c, u, float(np.median([q[2] for q in nb])), float(np.median([q[3] for q in nb]))))
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(fps), "-i", "-",
                          "-c:v", "libx264", "-crf", "16", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
    wcore = max(5, int(round(0.011 * min(H, W))))
    def segs(s):
        c, u, hl, L = s; return [(c + u * hl, c + u * (hl + L)), (c - u * hl, c - u * (hl + L))]
    def draw(M, s, val, w):
        for a_, b_ in segs(s):
            cv2.line(M, tuple(int(round(q * 4)) for q in a_), tuple(int(round(q * 4)) for q in b_), val, w, cv2.LINE_AA, shift=2)
    shots = []
    for i, a in enumerate(A):
        M = np.zeros((H, W), np.float32); G = np.zeros((H, W), np.float32)
        if sm[i] is not None:
            draw(M, sm[i], 1.0, wcore)
            for k, al in ((1, 0.55), (2, 0.3)):                   # trail: previous blades, glow only
                if i - k >= 0 and sm[i - k] is not None: draw(G, sm[i - k], al, wcore * 3)
        o = render(a, M, H, G); p.stdin.write(o.tobytes())
        if dbg and i % max(1, len(A) // 6) == 0 and len(shots) < 6: shots.append(cv2.resize(o, (W // 3, H // 3)))
    p.stdin.close(); p.wait()
    if dbg and shots: cv2.imwrite(dbg, np.hstack(shots), [cv2.IMWRITE_JPEG_QUALITY, 85])
    print("DRAWN", out, "lit", sum(lit), "/", len(A), "hilt", sum(r is not None for r in raw), "drawn", sum(s is not None for s in sm))

if __name__ == "__main__":
    main()
