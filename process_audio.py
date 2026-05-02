#!/usr/bin/env python3
"""
Audio remix processor:
- Removes vocals via mid-side stereo cancellation (works on center-panned vocals)
- Applies subtle pitch shift and EQ to instruments
- Trims output to 30 seconds
"""

import subprocess
import sys
import os


def run(cmd, check=True):
    result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
    if check and result.returncode != 0:
        print("STDERR:", result.stderr)
        sys.exit(1)
    return result.stdout, result.stderr


def process(input_file: str, output_file: str = "output_30s.mp3", trim_start: float = 0.0):
    if not os.path.exists(input_file):
        print(f"File not found: {input_file}")
        sys.exit(1)

    print("Processing:", input_file)

    # Step 1: Probe duration
    out, _ = run(
        f'ffprobe -v error -show_entries format=duration '
        f'-of default=noprint_wrappers=1:nokey=1 "{input_file}"'
    )
    duration = float(out.strip())
    print(f"Source duration: {duration:.1f}s")

    if trim_start + 30 > duration:
        trim_start = max(0.0, duration - 30)
        print(f"Adjusted start to {trim_start:.1f}s to fit 30s window")

    # Step 2: Vocal removal (center-channel cancellation) + pitch shift + EQ + trim
    # - pan=stereo|c0=FL-FR|c1=FR-FL  → subtracts center (vocals) from both channels
    # - asetrate trick shifts pitch by ~0.9% (~+15 cents) without duration change
    # - equalizer boosts 200Hz slightly for warmth after vocal removal
    filter_chain = (
        "pan=stereo|c0=FL-FR|c1=FR-FL,"          # remove center-panned vocals
        "asetrate=44100*1.009,aresample=44100,"   # pitch shift +~15 cents
        "equalizer=f=200:width_type=o:width=2:g=1.5,"  # subtle EQ warmth
        "equalizer=f=8000:width_type=o:width=2:g=1.0"  # slight high-end air
    )

    cmd = (
        f'ffmpeg -y -i "{input_file}" '
        f'-ss {trim_start} -t 30 '
        f'-af "{filter_chain}" '
        f'-codec:a libmp3lame -q:a 2 "{output_file}"'
    )

    print("Removing vocals, adjusting pitch/EQ, trimming to 30s...")
    run(cmd)
    print(f"\nDone! Output: {output_file}")


if __name__ == "__main__":
    inp = sys.argv[1] if len(sys.argv) > 1 else "original.mp3"
    start = float(sys.argv[2]) if len(sys.argv) > 2 else 0.0
    process(inp, trim_start=start)
