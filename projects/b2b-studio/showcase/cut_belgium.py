#!/usr/bin/env python3
"""Cut the reviewed Belgian exact-reference shots into public concept films.
Full accepted motion, conservative clean opening trims, or static owner-approved keyframes only.
Hard cuts between shots; 0.4 s fade only into the studio end card; AI disclosure from frame one.
"""
import json, os, re, subprocess, sys
from pathlib import Path

ROOT = Path('/mnt/agents/output/belgium-batch')
EDL = json.load(open(ROOT / 'editing/edit-decision-list.json'))
OUT = ROOT / 'final-films'
TMP = ROOT / 'editing/tmp'
OUT.mkdir(parents=True, exist_ok=True)
TMP.mkdir(parents=True, exist_ok=True)
MUSIC = ROOT / 'audio/takes'
FONT = '/mnt/agents/work/3p4e/projects/b2b-studio/brand/fonts/Oswald-400.ttf'
LOCKUP = '/mnt/agents/work/3p4e/projects/b2b-studio/brand/lockup_card_h.png'
ONLY = set(sys.argv[1:])
ENC = ['-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-pix_fmt', 'yuv420p', '-r', '24']

def run(args):
    subprocess.run(args, check=True)

def duration(path):
    return float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', str(path)], capture_output=True, text=True, check=True).stdout.strip())

def esc(text):
    return text.replace('\\', '\\\\').replace(':', '\\:').replace("'", '’').replace('%', '\\%').replace(',', '\\,')

def integrated(path):
    result = subprocess.run(['ffmpeg', '-nostats', '-v', 'info', '-i', str(path), '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True)
    if result.returncode:
        raise RuntimeError(result.stderr[-3000:])
    values = re.findall(r'I:\s*(-?(?:\d+(?:\.\d+)?|inf))\s*LUFS', result.stderr)
    if not values:
        raise RuntimeError(f'No integrated loudness measurement: {path}')
    return float(values[-1])

def end_card(film, path):
    d = film['end_card_seconds']
    disclosure = film['disclosure']
    draw = [
        (disclosure, 30, '0xd0d0d0', 799, 0.6),
        ('AI-generated video', 24, '0x9a9a9a', 990, 0.4),
    ]
    vf = ','.join(
        f"drawtext=fontfile={FONT}:text='{esc(text)}':fontsize={size}:fontcolor={colour}:x=(w-tw)/2:y={y}:alpha='min(1,max(0,(t-{start})/0.35))'"
        for text, size, colour, y, start in draw
    )
    run(['ffmpeg', '-v', 'error', '-y', '-f', 'lavfi', '-i', f'color=c=0x0b0b0d:s=1920x1080:r=24:d={d}',
         '-loop', '1', '-t', str(d), '-i', LOCKUP, '-filter_complex',
         f'[1:v]scale=1000:-1:flags=lanczos,format=rgba,fade=t=in:st=0.15:d=0.6:alpha=1[lk];[0:v][lk]overlay=(W-w)/2:324:shortest=1,{vf},fade=t=in:st=0:d=0.3',
         '-an', '-t', str(d)] + ENC + [str(path)])

for film in EDL['films']:
    fid = film['film']
    if ONLY and fid not in ONLY:
        continue
    silent = TMP / f'{fid}_silent.mp4'
    poster = OUT / f'con_{fid}.jpg'
    final = OUT / f'con_{fid}.mp4'
    if not silent.exists():
        parts, lens = [], []
        for index, shot in enumerate(film['shots']):
            d = shot['duration_seconds']
            part = TMP / f"{fid}_{index:02d}_{shot['method']}.mp4"
            geo = 'scale=1920:1080:force_original_aspect_ratio=decrease:flags=lanczos,pad=1920:1080:(ow-iw)/2:(oh-ih)/2:black,setsar=1'
            if not part.exists():
                if shot['method'] == 'approved_keyframe_static_hold':
                    run(['ffmpeg', '-v', 'error', '-y', '-loop', '1', '-t', str(d), '-i', shot['approved_keyframe'],
                         '-vf', geo, '-an', '-t', str(d)] + ENC + [str(part)])
                else:
                    run(['ffmpeg', '-v', 'error', '-y', '-ss', '0', '-t', str(d), '-i', shot['video_path'],
                         '-vf', geo, '-an'] + ENC + [str(part)])
            parts.append(part)
            lens.append(duration(part))
        card = TMP / f'{fid}_card.mp4'
        if not card.exists():
            end_card(film, card)
        parts.append(card)
        lens.append(duration(card))
        inputs = sum([['-i', str(p)] for p in parts], [])
        n = len(parts) - 1
        off = sum(lens[:-1]) - 0.4
        fc = ''.join(f'[{k}:v]' for k in range(n)) + f'concat=n={n}:v=1:a=0,fps=24,settb=1/24[body];[{n}:v]fps=24,settb=1/24[card];[body][card]xfade=transition=fade:duration=0.4:offset={off:.3f}[xc];'
        label = f"drawbox=x=18:y=14:w=160:h=40:color=black@0.55:t=fill:enable='lt(t,{off:.2f})',drawtext=fontfile={FONT}:text='AI-generated':fontsize=22:fontcolor=white@0.90:x=28:y=24:enable='lt(t,{off:.2f})'"
        run(['ffmpeg', '-v', 'error', '-y'] + inputs + ['-filter_complex', fc + f'[xc]{label}[o]', '-map', '[o]', '-an'] + ENC + [str(silent)])
    if not poster.exists():
        first = film['shots'][0]['approved_keyframe']
        run(['ffmpeg', '-v', 'error', '-y', '-i', first, '-vf', 'scale=960:540:force_original_aspect_ratio=decrease:flags=lanczos,pad=960:540:(ow-iw)/2:(oh-ih)/2:black', '-frames:v', '1', '-q:v', '2', str(poster)])
    if os.environ.get('VIDEO_ONLY'):
        print('PICTURE', fid, f'{duration(silent):.2f}s', flush=True)
        continue
    music = MUSIC / f"{fid}_t{film['audio_take']}.wav"
    if not music.exists():
        raise FileNotFoundError(music)
    total = duration(silent)
    pre = f'atrim=0:{total:.3f},afade=t=in:st=0:d=0.6,afade=t=out:st={total-2.2:.3f}:d=2.2'
    base = TMP / f'{fid}_audio_base.wav'
    run(['ffmpeg', '-v', 'error', '-y', '-i', str(music), '-af',
         pre + ',aformat=sample_fmts=fltp:sample_rates=192000:channel_layouts=stereo',
         '-c:a', 'pcm_s24le', str(base)])
    current = base
    for pass_number in range(6):
        gain = -14.0 - integrated(current)
        if abs(gain) <= 0.25 and (pass_number > 0 or os.environ.get('BE_FORCE_LIMIT') != '1'):
            break
        next_master = TMP / f'{fid}_audio_master_{pass_number}.wav'
        run(['ffmpeg', '-v', 'error', '-y', '-i', str(current), '-af',
             f"volume={gain:.3f}dB,alimiter=limit={os.environ.get('BE_LIMIT', '0.70')}:level=false",
             '-c:a', 'pcm_s24le', str(next_master)])
        current = next_master
    else:
        final_loudness = integrated(current)
        if abs(final_loudness + 14.0) > 0.35:
            raise RuntimeError(f'Loudness did not converge for {fid}: {final_loudness:.2f} LUFS')
    run(['ffmpeg', '-v', 'error', '-y', '-i', str(silent), '-i', str(current), '-filter_complex',
         '[1:a]aresample=48000,aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo[a]',
         '-map', '0:v', '-map', '[a]', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', str(final)])
    print('OK', final, f'{total:.2f}s', f'{integrated(current):.2f} LUFS PCM', flush=True)
