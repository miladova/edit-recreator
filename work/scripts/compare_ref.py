#!/usr/bin/env python3
"""Side-by-side comparison sheet: reference frames next to ours, same frames.

  python scripts/compare_ref.py ref.mp4 out/edit.mp4 --frames 0,60,120,240,480,720,840
"""
from __future__ import annotations

import argparse
import io
import subprocess
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

FFMPEG = '/home/user/edit-recreator/.venv/bin/ffmpeg'
FB = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
FR = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'


def grab(mp4: str, frame: int, h: int = 648) -> Image.Image:
    """Exact frame by index (accurate seek + decode)."""
    out = subprocess.run([FFMPEG, '-v', 'error', '-i', mp4, '-vf', f'select=eq(n\\,{frame})',
                          '-vsync', '0', '-frames:v', '1', '-f', 'image2pipe', '-vcodec', 'png', '-'],
                         capture_output=True).stdout
    if not out:
        raise SystemExit(f'cannot read frame {frame} from {mp4} (file missing or shorter than the frame)')
    im = Image.open(io.BytesIO(out)).convert('RGB')
    w = int(round(h * im.width / im.height))
    return im.resize((w, h), Image.LANCZOS)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument('reference')
    ap.add_argument('ours')
    ap.add_argument('--frames', required=True)
    ap.add_argument('--out', default='out/compare.jpg')
    ap.add_argument('--height', type=int, default=648)
    args = ap.parse_args()

    frames = [int(x) for x in args.frames.split(',')]
    pairs = []
    for f in frames:
        a = grab(args.reference, f, args.height)
        b = grab(args.ours, f, args.height)
        pairs.append((f, a, b))
    pad, label = 16, 46
    W = pad + sum(p[1].width + p[2].width + 3 * pad for p in pairs) + pad
    H = pad + args.height + label + pad
    sheet = Image.new('RGB', (W, H), (12, 14, 18))
    d = ImageDraw.Draw(sheet)
    fb = ImageFont.truetype(FB, 20)
    fr = ImageFont.truetype(FR, 17)
    x = pad
    for f, a, b in pairs:
        sheet.paste(a, (x, pad))
        sheet.paste(b, (x + a.width + pad, pad))
        d.text((x + 4, pad + a.height + 8), f'frame {f}', font=fb, fill=(226, 190, 138))
        d.text((x + a.width + pad + 4, pad + b.height + 8), f'ours {f}', font=fr, fill=(150, 162, 178))
        x += a.width + b.width + 3 * pad
    Path(args.out).parent.mkdir(parents=True, exist_ok=True)
    sheet.save(args.out, quality=92)
    print('wrote', args.out, sheet.size)


if __name__ == '__main__':
    main()
