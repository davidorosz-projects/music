#!/usr/bin/env python3
"""
Audio remix processor:
- Separates vocals from instruments using demucs
- Applies subtle pitch/EQ changes to instruments
- Trims output to 30 seconds
"""

import subprocess
import sys
import os


def run(cmd):
    result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
    if result.returncode != 0:
        print(result.stderr)
        sys.exit(1)
    return result.stdout


def process(input_file: str, output_file: str = "output_30s.mp3", trim_start: float = 0.0):
    if not os.path.exists(input_file):
        print(f"File not found: {input_file}")
        sys.exit(1)

    print("Step 1: Separating vocals and instruments with demucs...")
    run(f'python3 -m demucs --two-stems=vocals "{input_file}" -o demucs_out')

    base = os.path.splitext(os.path.basename(input_file))[0]
    no_vocals = f"demucs_out/htdemucs/{base}/no_vocals.wav"

    if not os.path.exists(no_vocals):
        print(f"Expected separated file not found: {no_vocals}")
        sys.exit(1)

    print("Step 2: Applying subtle pitch shift (+15 cents) and EQ...")
    run(
        f'ffmpeg -y -i "{no_vocals}" '
        f'-af "asetrate=44100*1.009,aresample=44100,equalizer=f=200:width_type=o:width=2:g=1.5" '
        f'-t 30 -ss {trim_start} '
        f'-codec:a libmp3lame -q:a 2 "{output_file}"'
    )

    print(f"Done: {output_file}")


if __name__ == "__main__":
    inp = sys.argv[1] if len(sys.argv) > 1 else "original.mp3"
    start = float(sys.argv[2]) if len(sys.argv) > 2 else 0.0
    process(inp, trim_start=start)
