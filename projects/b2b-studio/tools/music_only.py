#!/usr/bin/env python3
"""Music-only replacement audio for a voiced film (OLD METHOD: the kept music still dips where the voice was. For a finished film use a new steady music bed, see VIDEO_STANDARD_PRACTICE.md section 0b).
Same method as the 3-4 Dec run (see remove_speech.py): Demucs htdemucs two-stem split (vocals dropped, everything else kept), loudness -16 LUFS / TP -1.5,
AAC 160k 48 kHz, same length as the source. Runs where Demucs is installed (not the Mumbai host: 1 CPU, no torch).
  music_only.py <in audio or video> <out.m4a>
The result is then fitted to the films with remove_speech.py on the server (it re-points every copy; picture streams are copied, backups are kept)."""
import sys, os, subprocess, tempfile, glob
src, out = sys.argv[1], sys.argv[2]; w = tempfile.mkdtemp()
dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", src], capture_output=True, text=True).stdout)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-vn", "-ac", "2", "-ar", "44100", f"{w}/in.wav"], check=True)
subprocess.run([sys.executable, "-m", "demucs", "--two-stems=vocals", "-n", "htdemucs", "-d", "cpu", "-o", f"{w}/o", f"{w}/in.wav"], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
nv = glob.glob(f"{w}/o/htdemucs/in/no_vocals.wav")[0]
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", nv, "-af", "loudnorm=I=-16:TP=-1.5:LRA=11,apad", "-t", f"{dur:.3f}", "-ar", "48000", "-c:a", "aac", "-b:a", "160k", out], check=True)
print("ok", out, round(dur, 2), "s")
