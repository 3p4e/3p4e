#!/usr/bin/env python3
"""Strict release QC for the nineteen delivered Belgian H.264/AAC films."""
import concurrent.futures
import datetime
import hashlib
import json
import re
import struct
import subprocess
from pathlib import Path

ROOT = Path('/mnt/agents/output/belgium-batch')
FILMS = ROOT / 'final-films'
TMP = ROOT / 'editing/tmp'
EDL = json.loads((ROOT / 'editing/edit-decision-list.json').read_text())
MARKER = ROOT / 'editing/FINAL_FILMS_COMPLETE'


def command(args):
    return subprocess.run(args, capture_output=True, text=True)


def atom_order(path):
    atoms = []
    with path.open('rb') as handle:
        size = path.stat().st_size
        offset = 0
        while offset + 8 <= size:
            handle.seek(offset)
            header = handle.read(16)
            if len(header) < 8:
                break
            atom_size, kind = struct.unpack('>I4s', header[:8])
            header_size = 8
            if atom_size == 1:
                atom_size = struct.unpack('>Q', header[8:16])[0]
                header_size = 16
            elif atom_size == 0:
                atom_size = size - offset
            if atom_size < header_size:
                raise ValueError(f'Invalid MP4 atom in {path.name}')
            atoms.append(kind.decode('ascii', errors='replace'))
            offset += atom_size
    return atoms


def inspect(film):
    fid = film['film']
    name = f'con_{fid}.mp4'
    path = FILMS / name
    lock = TMP / f'{fid}_silent.mp4'
    result = {
        'file': name,
        'owner_video_acceptance': False,
        'technical_qc_passed': False,
    }
    if not path.is_file() or not lock.is_file():
        result['error'] = 'Missing final film or corrected picture lock'
        return result
    result['bytes'] = path.stat().st_size
    result['sha256'] = hashlib.sha256(path.read_bytes()).hexdigest()
    probe = command([
        'ffprobe', '-v', 'error', '-show_streams', '-show_format', '-of', 'json', str(path)
    ])
    if probe.returncode:
        result['error'] = probe.stderr[-2000:]
        return result
    data = json.loads(probe.stdout)
    video = next((s for s in data['streams'] if s['codec_type'] == 'video'), {})
    audio = next((s for s in data['streams'] if s['codec_type'] == 'audio'), {})
    result.update({
        'video_codec': video.get('codec_name'),
        'width': video.get('width'),
        'height': video.get('height'),
        'fps': video.get('r_frame_rate'),
        'video_frames': int(video['nb_frames']) if video.get('nb_frames', '').isdigit() else None,
        'pixel_format': video.get('pix_fmt'),
        'audio_codec': audio.get('codec_name'),
        'audio_sample_rate': int(audio['sample_rate']) if audio.get('sample_rate') else None,
        'audio_channels': audio.get('channels'),
        'audio_channel_layout': audio.get('channel_layout'),
        'audio_bit_rate': int(audio['bit_rate']) if audio.get('bit_rate') else None,
        'duration_seconds': round(float(data['format']['duration']), 3),
    })
    lock_probe = command([
        'ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', str(lock)
    ])
    result['picture_lock_duration_seconds'] = round(float(lock_probe.stdout.strip()), 3)
    result['duration_delta_seconds'] = round(abs(result['duration_seconds'] - result['picture_lock_duration_seconds']), 3)
    atoms = atom_order(path)
    result['mp4_atoms'] = atoms
    result['faststart'] = 'moov' in atoms and 'mdat' in atoms and atoms.index('moov') < atoms.index('mdat')

    measured = command([
        'ffmpeg', '-nostats', '-v', 'info', '-i', str(path),
        '-map', '0:v:0', '-map', '0:a:0', '-af', 'ebur128=peak=true', '-f', 'null', '-'
    ])
    result['decode_ok'] = measured.returncode == 0
    if measured.returncode:
        result['decode_error'] = measured.stderr[-2000:]
    loudness = re.findall(r'I:\s*(-?(?:\d+(?:\.\d+)?|inf))\s*LUFS', measured.stderr)
    peaks = re.findall(r'Peak:\s*(-?(?:\d+(?:\.\d+)?|inf))\s*dBFS', measured.stderr)
    result['integrated_lufs'] = float(loudness[-1]) if loudness else None
    result['true_peak_dbtp'] = float(peaks[-1]) if peaks else None

    checks = {
        'video_h264': result['video_codec'] == 'h264',
        'picture_1920x1080': (result['width'], result['height']) == (1920, 1080),
        'fps_24': result['fps'] == '24/1',
        'pixel_yuv420p': result['pixel_format'] == 'yuv420p',
        'audio_aac': result['audio_codec'] == 'aac',
        'audio_48khz_stereo': result['audio_sample_rate'] == 48000 and result['audio_channels'] == 2 and result['audio_channel_layout'] == 'stereo',
        'duration_matches_lock': result['duration_delta_seconds'] <= 0.08,
        'full_decode': result['decode_ok'],
        'faststart': result['faststart'],
        'integrated_loudness': result['integrated_lufs'] is not None and abs(result['integrated_lufs'] + 14.0) <= 0.5,
        'true_peak': result['true_peak_dbtp'] is not None and result['true_peak_dbtp'] <= -1.5,
    }
    result['checks'] = checks
    result['technical_qc_passed'] = all(checks.values())
    return result


def main():
    if not MARKER.exists():
        raise SystemExit('Mastering completion marker is absent; refusing release QC')
    with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
        results = list(pool.map(inspect, EDL['films']))
    report = {
        'updated': datetime.date.today().isoformat(),
        'films': len(results),
        'technical_qc_passed': sum(r['technical_qc_passed'] for r in results),
        'target_loudness': '-14 LUFS integrated +/- 0.5 LU; true peak <= -1.5 dBTP; 48 kHz stereo AAC',
        'picture_spec': 'H.264, 1920x1080, 24 fps, yuv420p; duration matches corrected picture lock',
        'owner_video_acceptance': False,
        'results': results,
    }
    (FILMS / 'final-qc.json').write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n')
    (FILMS / 'FINAL_FILMS.sha256').write_text(''.join(
        f"{r['sha256']}  {r['file']}\n" for r in results if r.get('sha256')
    ))
    for result in results:
        print(
            result['file'],
            'PASS' if result['technical_qc_passed'] else 'FAIL',
            f"{result.get('integrated_lufs')} LUFS",
            f"{result.get('true_peak_dbtp')} dBTP",
            ','.join(k for k, v in result.get('checks', {}).items() if not v),
            flush=True,
        )
    print(f"RELEASE_QC {report['technical_qc_passed']}/{report['films']}")
    if report['technical_qc_passed'] != report['films']:
        raise SystemExit(1)


if __name__ == '__main__':
    main()
