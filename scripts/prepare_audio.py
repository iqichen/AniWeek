"""Prepare the local WeeklyVideo soundtrack and 30 fps envelopes."""
import argparse
import hashlib
import json
import math
import statistics
import struct
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[1]
TRACK = ROOT / 'renderer/public/audio/killkiss_50s.mp3'
ENV = ROOT / 'renderer/src/video/killkiss_env.json'
FPS, RATE = 30, 24000
FFMPEG = ['ffmpeg', '-nostdin', '-loglevel', 'error']


def rms_frames(track, frames, filters):
    pcm = subprocess.check_output([
        *FFMPEG, '-i', str(track), '-af', filters, '-ac', '1', '-ar', str(RATE),
        '-f', 's16le', 'pipe:1',
    ])
    block = struct.Struct(f'<{RATE // FPS}h')
    pcm = pcm[:frames * block.size].ljust(frames * block.size, b'\0')
    return [math.sqrt(sum(x*x for x in samples) / len(samples))
            for samples in block.iter_unpack(pcm)]


def normalize(values):
    peak = sorted(values)[int(len(values) * 0.98)] or max(values) or 1
    return [round(min(1, x / peak), 3) for x in values]


def envelopes(track, frames):
    energy = rms_frames(track, frames, 'anull')
    bass = rms_frames(track, frames, 'lowpass=f=160')
    high = rms_frames(track, frames, 'highpass=f=4000')
    hit = [0] + [max(0, bass[i] - statistics.mean(bass[max(0, i-4):i]))
                 for i in range(1, frames)]
    return dict(fps=FPS, durationInFrames=frames, energy=normalize(energy),
                bass=normalize(bass), high=normalize(high), hit=normalize(hit))


def prepare(source, duration, lufs):
    TRACK.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=ROOT) as tmp:
        track = Path(tmp) / TRACK.name
        subprocess.run([
            *FFMPEG, '-i', str(source), '-t', str(duration), '-vn',
            '-af', f'loudnorm=I={lufs}:TP=-1.5:LRA=11', '-ar', '44100',
            '-b:a', '192k', '-map_metadata', '-1', str(track),
        ], check=True)
        # Keep the hand-tuned release animation for the exact mastered MP3.
        release = hashlib.sha256(track.read_bytes()).hexdigest() == (
            '4fc8f836d44c800648750a2cc671ef4edc82235e695ec259aed8eca4f5139c8e')
        if not (release and ENV.exists() and hashlib.sha256(ENV.read_bytes()).hexdigest()
                == '7385797ba93da29fdd64ba4e12554c4aa662ee82c7b9098d91e1da7dc58b53f4'):
            data = envelopes(track, math.ceil(duration * FPS))
            manifest = Path(tmp) / ENV.name
            manifest.write_text(json.dumps(data, separators=(',', ':')), encoding='utf-8')
            manifest.replace(ENV)
        track.replace(TRACK)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--input', type=Path, default=ROOT / 'music/去无聊前奏版.mp3')
    parser.add_argument('--duration', type=float, default=50)
    parser.add_argument('--lufs', type=float, default=-21)
    args = parser.parse_args()
    if not args.input.is_file():
        parser.error(f'Input file not found: {args.input}')
    if not math.isfinite(args.duration) or args.duration <= 0 or not -70 <= args.lufs <= -5:
        parser.error('Use a positive duration and LUFS between -70 and -5.')
    try:
        prepare(args.input, args.duration, args.lufs)
    except FileNotFoundError as exc:
        parser.exit(1, f'Check ffmpeg installation and file paths: {exc}\n')
    except subprocess.CalledProcessError:
        parser.exit(1, 'Audio preparation failed.\n')
    print(f'Prepared {TRACK.name} and {ENV.name}.')
