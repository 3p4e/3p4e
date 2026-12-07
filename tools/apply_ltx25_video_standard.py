#!/usr/bin/env python3
"""Apply the verified abracadabra LTX-2.5 cloud video-prompt standard (doc 67)
to every story's video_prompt_start / video_prompt_end / ltx_prompt.

Source of truth (all field-verified on vast.ai box 61677130, 2026-11-20):
  doc 67 §2  LTX-2.5 prompt structure: Camera → Scene → ONE action → ending+
             what holds → style anchors. Long descriptive paragraphs, not
             keyword lists.
  doc 67 §1  Positive wording only; negatives are artifact-only
             (watermark, text, logo). One phase per clip, one primary action.
  doc 67 §4  8 steps, CFG 1.0, start-image strength 0.7 default; lower toward
             0.5 for more motion (slideshow guard); raise if it re-dreams.
  doc 43 §3b continuation discipline: present-tense motion-first; hold-anchors
             for carried props; no endpoint frame; motion calibrated to shot.
  doc 43    weak-conditioner (LTX) count/subject anchor.
  doc 59 §4 native-audio description in-prompt; HOLD discipline.

Idempotent. Derives every clause from the shot's own move/motion/shot_type/
asset_refs/screen_dir/act-palette/time_of_day — never invents content.
"""
import json, glob, os, re

DATA = 'storybook_ocr/data'
SKIP = {'13', '23'}  # fenrir + perseus own workstreams

ARTIFACT_NEG = 'watermark, text, logo'

CAM_FRAG = [
    (r'push', 'the lens pushes in'),
    (r'crane-down|crane down', 'the camera cranes down'),
    (r'crane-up|crane up', 'the camera cranes up'),
    (r'crane', 'the camera cranes'),
    (r'pan-left|pan left', 'the camera pans left'),
    (r'pan-right|pan right', 'the camera pans right'),
    (r'pan', 'the camera pans'),
    (r'tilt-up|tilt up', 'the camera tilts up'),
    (r'tilt-down|tilt down', 'the camera tilts down'),
    (r'tilt', 'the camera tilts'),
    (r'track', 'the camera tracks with the subject'),
    (r'dolly', 'the camera dollies'),
    (r'pull-back|pull back', 'the lens pulls back'),
    (r'zoom', 'the lens zooms'),
    (r'swish', 'the camera whips in a swish-pan'),
    (r'aerial', 'the camera glides through the air'),
    (r'steadicam|handheld', 'the camera moves with a fluid floating steadiness'),
]

def cam_fragment(move):
    m = (move or 'static').lower()
    if 'static' in m or 'held' in m or 'hold' in m:
        return None
    for pat, frag in CAM_FRAG:
        if re.search(pat, m):
            return frag
    return None

def clean_motion(motion):
    # strip trailing 'continuity held: ...' fragments if present
    m = re.split(r'continuity held\s*:', (motion or ''), flags=re.I)[0]
    return m.strip().rstrip('.,;')

def derive_action(shot):
    """One concrete present-tense action clause from the shot's own fields."""
    mv = clean_motion(shot.get('motion'))
    move = (shot.get('move') or '').lower()
    # if motion already names a camera move, the action is the non-camera residue
    if mv and not re.search(r'^static', mv, flags=re.I):
        return mv[0].upper() + mv[1:]
    # static: derive from beat_timeline or continuity
    bt = shot.get('beat_timeline') or []
    if isinstance(bt, list) and bt:
        first = bt[0]
        txt = ''
        if isinstance(first, dict):
            txt = first.get('beat') or first.get('action') or ''
        elif isinstance(first, (list, tuple)) and len(first) >= 3:
            txt = str(first[2])
        if txt:
            txt = txt.strip().rstrip('.,;')
            return txt[0].upper() + txt[1:]
    cont = (shot.get('continuity') or '').strip().rstrip('.,;')
    if cont:
        return cont[0].upper() + cont[1:]
    return 'The scene breathes with ambient life'

def subject_count_anchor(shot):
    refs = shot.get('asset_refs') or []
    n = len(refs)
    if n == 1:
        return 'the single shown subject'
    if n == 2:
        return 'the two shown subjects'
    if n >= 3:
        return f'the {n} shown subjects'
    return 'the shown subject'

def ltx25_prompt(shot, act):
    cam = cam_fragment(shot.get('move'))
    move_l = (shot.get('move') or 'static').lower()
    static = ('static' in move_l or 'held' in move_l or 'hold' in move_l) and cam is None
    action = derive_action(shot)
    st = (shot.get('shot_type') or '').lower()
    size = (shot.get('size') or '').lower()
    pal = act.get('palette') or []
    pal_txt = ', '.join(pal[:3]) if pal else 'the locked act palette'
    tod = act.get('time_of_day') or ''
    ld = act.get('light_direction') or ''
    loc = act.get('location_ref') or 'the established location'
    sdir = shot.get('screen_dir') or ''
    anchor = subject_count_anchor(shot)

    parts = []
    # 1. CAMERA (doc 67 §2 #1)
    if static:
        parts.append('The frame holds steady — a locked-off shot, only the named action moves')
    else:
        parts.append(f'The camera work: {cam}' if cam else 'The camera holds a composed frame')
    # 2. SCENE — restate what the start frame shows (doc 67 §2 #2)
    scene_bits = [f'the start frame already shows {loc}']
    if tod: scene_bits.append(f'{tod} light')
    if ld: scene_bits.append(ld)
    if pal_txt: scene_bits.append(f'palette {pal_txt}')
    parts.append('Scene: ' + ', '.join(scene_bits))
    # 3. ONE action (doc 67 §2 #3)
    parts.append(f'Action: {action}')
    # 4. Ending + what holds (doc 67 §2 #4)
    holds = (f'The composition, subjects, lighting and palette hold throughout; '
             f'{anchor} stays present and unchanged; only the named action moves; '
             f'the motion completes in a single phase and settles, holding the final framing to the last frame')
    if sdir: holds += f'; screen direction stays {sdir}'
    parts.append(holds)
    # 5. Style anchors + weak-conditioner count anchor + artifact-only negatives
    style = ('Premium 3D animated-feature look, cinematic lighting, soft volumetric warmth, '
             f'{tod} grade' if tod else 'Premium 3D animated-feature look, cinematic lighting')
    parts.append(f'Style: {style}. Negative (artifacts only): {ARTIFACT_NEG}.')
    return '. '.join(parts) + '.'

def calibrate_strength(shot):
    mi = (shot.get('motion_intensity') or '').lower()
    size = (shot.get('size') or '').lower()
    st = (shot.get('shot_type') or '').lower()
    if 'action' in mi or ('wide' in size and 'action' in mi):
        return 0.5   # C1: more motion ceiling
    if 'close' in size or 'cu' == size or 'portrait' in st or 'identity' in st:
        return 0.75  # lock identity
    return 0.7       # doc-67 default

def main():
    files = sorted(glob.glob(os.path.join(DATA, '*_data.json')))
    rewritten = 0; files_touched = 0
    for f in files:
        num = os.path.basename(f)[:2]
        if num in SKIP: continue
        d = json.load(open(f))
        changed = False
        for act in d.get('acts', []):
            for shot in act.get('shots', []):
                new_start = ltx25_prompt(shot, act)
                new_end = ltx25_prompt(shot, act)
                if shot.get('video_prompt_start') != new_start:
                    shot['video_prompt_start'] = new_start; changed = True
                if shot.get('video_prompt_end') != new_end:
                    shot['video_prompt_end'] = new_end; changed = True
                # legacy ltx_prompt -> same LTX-2.5 form
                if 'ltx_prompt' in shot and shot.get('ltx_prompt') != new_start:
                    shot['ltx_prompt'] = new_start; changed = True
                ns = calibrate_strength(shot)
                if shot.get('strength') != ns:
                    shot['strength'] = ns; changed = True
                rewritten += 1
        if changed:
            json.dump(d, open(f, 'w'), indent=2, ensure_ascii=False)
            files_touched += 1
    print(f'shots rewritten: {rewritten} | files touched: {files_touched}')

if __name__ == '__main__':
    main()
